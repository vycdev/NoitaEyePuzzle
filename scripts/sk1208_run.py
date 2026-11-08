"""Resume frozen letter-free puzzle searches with owned bounded children.

The frozen 1205 model and native binaries are read-only. No Eye packet is
opened here. All search inputs, output seals and child scratch are owned1208.
"""
import os
import sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/sk1208'
R = ROOT/'results/skelr3_1208_20261108'
OLD = ROOT/'results/skelr_1205_20261108'
for p in [G,R,*[G/v for v in ('tmp','cache','inputs','answers','outputs','logs')]]:
    p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, ctypes, datetime as dt, functools, hashlib, itertools, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-08T20:16:48+00:00')
DEADLINE=START+dt.timedelta(hours=3.5)
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
ALIGN=[54,57,60,50,52,54,56,58,60]
COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]

def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def remaining(): return (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def clock(stage,**kw):
    row=dict(stage=stage,utc=utc(),charged_seconds=12600-remaining(),**kw)
    with (R/'CLOCK1208.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert remaining()>0
    return row
def defs(path,names,ns=None):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals() if ns is None else ns)
defs(ROOT/'scripts/sk1205_model.py',{'config','rankmap','site','legal','encode','draw','ties_hold','check'})
defs(ROOT/'scripts/sk1205_common.py',{'compact'})
defs(ROOT/'scripts/sk1205_stage1.py',{'fork','pattern','structural_null'} if False else {'pattern','structural_null'})
def fork(i,j): return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5

def checkpoint(message):
    paths=['scripts/sk1208_run.py','scripts/sk1208_disk.py',str(R.relative_to(ROOT))]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','SKELR3 step1208: '+message],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Push retries exhausted')

def verify():
    clock('checkpoint_verification')
    old=read(ROOT/'results/skelr2_1207_20261108/CHECKPOINT1207.json')
    for row in old['verified_files']:assert pin(ROOT/row['path'])==row,row['path']
    write(R/'CHECKPOINT1208.json',dict(status='PASS',verified_files=old['verified_files'],Eye_read_or_hashed=False,R_rerun=False))

def native_text(x):
    # Byte-for-byte serializer convention of sk1205_driver.py.
    def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
    def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
    c=x['config'];k=x.get('supplied');tau=x.get('tau');m=c['host']=='M1-6';N=27 if m else 30
    txt=f"{x['seconds']} 0 {c['r']}"+(''if m else f" {c['alphabet']} {int(c['carry'])}")+'\n'+''.join(vec(c[k])for k in('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in c['body_offsets'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(k is not None))+'\n'
    if k:txt+=' '.join(map(str,[k['period'],k['rank'],k['multiplier'],k['power'],k['shift'],*k['offsets']]))+'\n'
    txt+=str(int(tau is not None))+'\n'
    if tau is not None:txt+=' '.join(map(str,tau+[0]*(N-len(tau))))+'\n'
    ties=x.get('ties',[]);txt+=str(len(ties))+'\n'
    for cl in ties:txt+=str(len(cl))+' '+' '.join(str(v)for cell in cl for v in cell)+'\n'
    return txt

def disk(stage):
    free=shutil.disk_usage(ROOT).free
    clock('disk_guard',where=stage,free_bytes=free)
    return free

def wave(jobs,workers=2):
    """One sleeping controller, up to two native single-thread children."""
    clock('wave_before',tags=[j[2] for j in jobs],workers=workers)
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int]
    lib.proc_pidinfo.restype=ctypes.c_int
    pending=list(enumerate(jobs));active={};out=[None]*len(jobs);lastdisk=time.monotonic()
    stopped=False
    try:
        while pending or active:
            while pending and len(active)<workers and not stopped:
                idx,(spec,cap,tag)=pending[0]
                if remaining()<cap+1200 or disk('before_'+tag)<5*1024**3:
                    stopped=True;break
                pending.pop(0)
                ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';np=G/f'tmp/{tag}.native.txt'
                assert not op.exists() and not (R/f'SEAL_{tag}.json').exists(),tag
                write(ip,spec|dict(seconds=max(.01,cap-5)))
                np.write_text(native_text(read(ip)))
                binary=ROOT/'generated/sk1205'/('solver_m16'if spec['config']['host']=='M1-6'else'solver_host')
                log=(G/f'logs/{tag}.log').open('w')
                p=subprocess.Popen([str(binary),str(np),str(op)],stdout=log,stderr=subprocess.STDOUT)
                active[p.pid]=dict(p=p,idx=idx,tag=tag,cap=cap,start=time.monotonic(),peak=0,samples=0,faults=0,reason=None,ip=ip,op=op,np=np,log=log,free_before=shutil.disk_usage(ROOT).free,bytes_before=sum(f.stat().st_size for f in G.rglob('*')if f.is_file()))
                clock('child_started',tag=tag,pid=p.pid,cap=cap)
            if stopped:
                for idx,(spec,cap,tag) in pending:out[idx]=dict(status='NOT_RUN_RESOURCE_OR_TIME',tag=tag)
                pending=[]
            for pid,a in list(active.items()):
                got,status,ru=os.wait4(pid,os.WNOHANG)
                if not got:
                    buf=ctypes.create_string_buffer(96)
                    n=lib.proc_pidinfo(pid,4,0,buf,96)
                    if n==96:
                        a['samples']+=1;a['faults']=0;a['peak']=max(a['peak'],(ctypes.c_uint64*2).from_buffer(buf)[1])
                        if a['peak']>6*1024**3:a['reason']='MEMORY'
                    else:
                        a['faults']+=1
                        if a['faults']>=3:a['reason']='MONITOR_FAULT'
                    if time.monotonic()-a['start']>a['cap']:a['reason']=a['reason']or'TIME'
                    if not a['reason']:continue
                    try:os.kill(pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    _,status,ru=os.wait4(pid,0)
                a['p'].returncode=os.waitstatus_to_exitcode(status);a['log'].close()
                seconds=time.monotonic()-a['start']
                m=dict(tag=a['tag'],reason=a['reason']or('EXIT'if a['p'].returncode==0 else'CHILD_ERROR'),returncode=a['p'].returncode,seconds=seconds,cap_seconds=a['cap'],peak_rss_bytes=max(a['peak'],int(ru.ru_maxrss)),memory_cap_bytes=6*1024**3,cpu_seconds=ru.ru_utime+ru.ru_stime,cpu_fraction=(ru.ru_utime+ru.ru_stime)/seconds,reaped=True,samples=a['samples'],free_before_bytes=a['free_before'],free_after_bytes=shutil.disk_usage(ROOT).free)
                m['owned_bulk_growth_bytes']=sum(f.stat().st_size for f in G.rglob('*')if f.is_file())-a['bytes_before']
                mp=G/f'logs/{a["tag"]}.monitor.json';write(mp,m)
                seal=dict(input=pin(a['ip']),output=pin(a['op'])if a['op'].exists()else None,monitor=pin(mp),all_before_grading=True)
                write(R/f'SEAL_{a["tag"]}.json',seal)
                o=read(a['op'])if a['op'].exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason'])
                o.setdefault('seconds',seconds);out[a['idx']]=o|dict(tag=a['tag'],output=seal['output'],monitor=seal['monitor'])
                a['np'].unlink(missing_ok=True)
                with (R/'CHILDREN1208.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
                clock('child_sealed',**compact(out[a['idx']]),cpu_fraction=m['cpu_fraction'])
                del active[pid]
                if m['reason']in('MEMORY','MONITOR_FAULT','CHILD_ERROR'):stopped=True
            if time.monotonic()-lastdisk>=600:
                if disk('periodic')<5*1024**3:stopped=True
                lastdisk=time.monotonic()
            if active:time.sleep(1)
    finally:
        for pid,a in active.items():
            try:os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:pass
            os.wait4(pid,0);a['log'].close()
    return out

def controls(host):
    clock('controls_before',host=host)
    sk=read(OLD/'SKELETON1205.json')['levels']
    spec=read(ROOT/f'generated/sk1205/inputs/supplied_{host}.json')
    oo=wave([(spec,30,'control_'+host),(spec|dict(ties=sk['WRONG_SHIFT_COPY']),30,'fault_'+host)],workers=1)
    write(R/f'CONTROLS_SEAL_{host}1208.json',dict(outputs=[compact(o)for o in oo],before_grading=True))
    check(oo[0],spec['config'],spec['ct'],sk['S2'])
    passed=oo[0]['status']=='SAT' and oo[1]['status']=='UNSAT'
    write(R/f'CONTROLS_{host}1208.json',dict(status='PASS'if passed else'FAILED_CONTROL',supplied_key=compact(oo[0]),wrong_skeleton=compact(oo[1]),physical_reencryption=oo[0]['status']=='SAT'))
    checkpoint(host+' supplied-key and wrong-skeleton controls '+('PASS'if passed else'FAILED_CONTROL'))
    return passed

def matched():
    verify()
    if not controls('M1-6'):return
    clock('stage1_before')
    sk=read(OLD/'SKELETON1205.json')['levels']
    packets=read(OLD/'MATCHED_INPUTS1205.json')['packets']
    baseline=read(OLD/'MATCHED1205.json')['rows']
    plan=dict(host='M1-6',cap_seconds=600,levels=['S2','S1'],packets=packets,baseline=baseline,R_rerun=False,success='S2 legalSAT with planted key or >=3x R depth or speed on at least one input',failure='Both S2 CAPPED within3 depth of R',S1='No-op control must track R within3 depth',workers=2,selection='Frozen1205 settings, native engine and source labels unchanged; all outputs sealed before grading.')
    write(R/'MATCHED_PLAN1208.json',plan);checkpoint('verify13 frozen pins and commit unchanged matched S2 S1 plan')
    rows=[]
    workers=2
    for level in ('S2','S1'):
        oo=wave([(dict(config=config(),ct=read(ROOT/p['owned']['path'])['ct'],ties=sk[level]),600,f'matched_{level}_{i}')for i,p in enumerate(packets)],workers=workers)
        write(R/f'MATCHED_OUTPUT_SEAL_{level}1208.json',dict(outputs=[compact(o)for o in oo],both_sealed_before_grading=True,old_answers_opened=False))
        for i,o in enumerate(oo):
            check(o,config(),read(ROOT/packets[i]['owned']['path'])['ct'],sk[level])
            rows.append(dict(host='M1-6',level=level,language=packets[i]['language'],**compact(o)))
        write(R/'MATCHED1208.json',dict(rows=rows,R=baseline,R_rerun=False,stage1_complete=level=='S1'))
        # Own-child CPU accounting measures contention without observing others.
        ratios=[read(ROOT/o['monitor']['path'])['cpu_fraction']for o in oo if o.get('monitor')]
        if ratios and min(ratios)<.65:workers=1
        clock('stage1_level_complete',level=level,next_wave_workers=workers)
        checkpoint('seal matched '+level+' EN FI results before next arm')
    s2=[x for x in rows if x['level']=='S2'];s1=[x for x in rows if x['level']=='S1']
    success=any(x['status']=='SAT' or x.get('max_depth',0)>=3*b['max_depth'] for x,b in zip(s2,baseline))
    failure=all(x['status']=='CAPPED' and abs(x.get('max_depth',0)-b['max_depth'])<=3 for x,b in zip(s2,baseline))
    d=read(R/'MATCHED1208.json');d.update(stage1_success=success,stage1_failure=failure,S1_noop_pass=all(abs(x.get('max_depth',0)-b['max_depth'])<=3 for x,b in zip(s1,baseline)),next_workers=workers)
    write(R/'MATCHED1208.json',d);clock('stage1_complete',success=success,failure=failure,S1_noop_pass=d['S1_noop_pass']);checkpoint('stage1 comparison decision checkpoint')

if __name__=='__main__':
    {'matched':matched,'verify':verify}[sys.argv[1]]()
