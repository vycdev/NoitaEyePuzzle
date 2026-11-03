"""Reproducible static Noita placement-counter inspection; never executes game code."""
from __future__ import annotations
import argparse,datetime,hashlib,json,os,pathlib,platform,subprocess,sys,time,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/'results/eye_counter_trace_20261103'
GEN=OUT/'generated'
START=datetime.datetime.fromisoformat('2026-11-03T19:03:50+00:00')
FIRST=json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0])
MONO_START=FIRST['monotonic']-(datetime.datetime.fromisoformat(FIRST['utc'])-START).total_seconds()
def awake_elapsed():return time.monotonic()-MONO_START
def dump(path,obj): path.write_text(json.dumps(obj,indent=2)+'\n')
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc); elapsed=awake_elapsed()
    row=dict(stage=stage,utc=now.isoformat(),elapsed_awake_seconds=elapsed,monotonic=time.monotonic(),elapsed_utc_seconds=(now-START).total_seconds(),**kw)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>=14400:raise RuntimeError('Four-hour task cap reached')
def require_pilot():
    p=OUT/'PILOT_ANCHORS.json'
    if not p.exists() or not json.loads(p.read_text()).get('final_pass'):
        raise RuntimeError('Owner gate: full trace requires the reviewed six-anchor pilot PASS')
def versions():
    import pefile,capstone,lief,importlib.metadata
    f=OUT/'TOOLCHAIN.json';o=json.loads(f.read_text());o['python']=sys.version;o['python_path']=sys.executable;o['platform']=platform.platform();o['packages']={m:importlib.metadata.version(m) for m in ['pefile','capstone','lief']};dump(f,o)
def run(build,mode='import',script='CounterExport.java'):
    terminal=OUT/'PILOT_ANCHORS.json'
    if build=='october' and mode=='import' and terminal.exists() and not json.loads(terminal.read_text()).get('final_pass'):
        raise RuntimeError('The pilot window is exhausted; no automatic rerun without a fresh owner-authorized window')
    if build!='october' or script=='CounterFlow.java':require_pilot()
    clock('before_ghidra_'+build,mode=mode)
    tools=GEN/'tools';gh=next(tools.glob('ghidra_*_PUBLIC'));java=next(tools.glob('jdk-25*/Contents/Home'));(GEN/'projects').mkdir(exist_ok=True)
    with zipfile.ZipFile(next(tools.glob('ghidra_*.zip'))) as z:
        for member in z.infolist():
            modebits=member.external_attr>>16
            if modebits&0o111 and (tools/member.filename).is_file():(tools/member.filename).chmod(modebits&0o777)
    launcher=gh/'support/analyzeHeadless';launcher.chmod(0o755)
    for f in (gh/'support').glob('*.sh'):f.chmod(0o755)
    env=os.environ.copy();env.update(GHIDRA_HEADLESS_MAXMEM='8G',JAVA_HOME=str(java),JAVA_HOME_OVERRIDE=str(java),TMPDIR=str(GEN/'tmp'),XDG_CONFIG_HOME=str(GEN/'home'),XDG_CACHE_HOME=str(GEN/'cache'),JAVA_TOOL_OPTIONS=f'-Duser.home={GEN / "home"} -Djava.io.tmpdir={GEN / "tmp"} -XX:ActiveProcessorCount=1 -XX:+UseSerialGC')
    cmd=[str(launcher),str(GEN/'projects'),'counter_'+build+'_native','-max-cpu','1','-scriptPath',str(pathlib.Path(__file__).parent),'-log',str(GEN/(build+'_ghidra.log')),'-scriptlog',str(GEN/(build+'_scripts.log'))]
    if mode=='import':
        bdir='oct2020' if build in ['october','dev'] else 'current';exe='noita_dev.exe' if build=='dev' else 'noita.exe'
        cmd+=['-import',str(GEN/bdir/exe),'-preScript','CounterOptions.java','-analysisTimeoutPerFile','2400' if build=='october' else '3000']
    else:cmd+=['-process','noita.exe','-noanalysis']
    dest=GEN/(build+'_ghidra');dest.mkdir(exist_ok=True)
    if script=='CounterFlow.java':cmd+=['-preScript','CounterType.java',str(dest),build]
    cmd+=['-postScript',script,str(dest),build]
    # analyzeHeadless's own MAXMEM is edited only in the downloaded local script.
    text=launcher.read_text();text=text.replace('MAXMEM_DEFAULT=2G','MAXMEM_DEFAULT=8G').replace('-XX:ParallelGCThreads=2','-XX:ParallelGCThreads=1');launcher.write_text(text)
    dump(GEN/(build+'_command.json'),dict(cmd=cmd,env={k:env[k] for k in ['JAVA_HOME','JAVA_TOOL_OPTIONS','TMPDIR','XDG_CONFIG_HOME','XDG_CACHE_HOME']}))
    remain=14400-awake_elapsed()-180
    with (GEN/(build+'_console.log')).open('a') as f:
        p=subprocess.Popen(cmd,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        dump(GEN/(build+'_own_child.json'),{'pid':p.pid,'command':cmd,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
        try:rc=p.wait(timeout=min(2700 if mode=='import' and build=='october' else 3600,remain))
        except (subprocess.TimeoutExpired,KeyboardInterrupt):
            import signal
            os.killpg(p.pid,signal.SIGTERM)
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
            rc=124
    clock('after_ghidra_'+build,returncode=rc);print('RETURN',rc)
    return rc

def capscan(build):
    require_pilot()
    import pefile,capstone
    clock('before_capstone_'+build)
    bdir='oct2020' if build=='october' else 'current';path=GEN/bdir/'noita.exe';pe=pefile.PE(str(path),fast_load=True);base=pe.OPTIONAL_HEADER.ImageBase
    field=0xb8 if build=='october' else 0xc0
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;cs.skipdata=True
    from backward import provenance
    singleton=0xe5371c if build=='october' else 0x122374c
    getter=0x4371e0 if build=='october' else 0x439bb0
    ctor=0x5bc6d0 if build=='october' else 0x635c20
    hits=[];count=0;skips=[];history=[]
    control_globals=([0xe43994,0xe43982,0xe41138] if build=='october' else [0x120740e,0x120740d])
    controls={hex(g):[] for g in control_globals}
    for s in pe.sections:
        if not s.Characteristics&0x20000000:continue
        data=s.get_data();vbase=base+s.VirtualAddress
        for ins in cs.disasm(data,vbase):
            count+=1
            if ins.id==0:skips.append(hex(ins.address));history.clear();continue
            for idx,op in enumerate(ins.operands):
                if op.type==capstone.CS_OP_MEM and not op.mem.base and not op.mem.index and op.mem.disp in control_globals:
                    controls[hex(op.mem.disp)].append({'address':hex(ins.address),'bytes':ins.bytes.hex(),'asm':ins.mnemonic+' '+ins.op_str,'access':op.access,'size':op.size})
                if op.type==capstone.CS_OP_MEM and op.mem.disp==field:
                    hits.append({'address':hex(ins.address),'bytes':ins.bytes.hex(),'asm':ins.mnemonic+' '+ins.op_str,'operand':idx,'base':ins.reg_name(op.mem.base),'index':ins.reg_name(op.mem.index),'scale':op.mem.scale,'size':op.size,'access':op.access,'backward_provenance':provenance(history,ins.reg_name(op.mem.base),singleton,getter,ctor),'classification':'UNKNOWN','reason':'Awaiting independent reconciliation'})
            history.append(ins)
            if len(history)>256:history.pop(0)
    result={'build':build,'method':'Independent linear sweep of every executable PE section, Capstone skipdata; no Ghidra function list used','control_globals':controls,'field_displacement':hex(field),'instruction_and_skip_count':count,'skip_addresses':skips,'candidates':hits,'limits':'Linear sweep can misalign embedded data. Ghidra boundary reconciliation is separate. This is a displacement census, not a census of adjusted pointers or generic copies.'}
    dump(GEN/(build+'_capstone.json'),result);print('CANDIDATES',len(hits),'instructions',count,'skips',len(skips));clock('after_capstone_'+build,candidates=len(hits))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['clock','versions','ghidra','capscan']);p.add_argument('build',nargs='?',default='october');p.add_argument('--mode',default='import');p.add_argument('--script',default='CounterExport.java');a=p.parse_args()
    if a.command=='clock':clock(a.build)
    elif a.command=='versions':versions()
    elif a.command=='capscan':capscan(a.build)
    else:raise SystemExit(run(a.build,a.mode,a.script))
