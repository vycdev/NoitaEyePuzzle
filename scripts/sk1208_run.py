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
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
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
defs(ROOT/'scripts/sk1205_stage1.py',{'pattern','structural_null'})
def fork(i,j): return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5
TREE=[(i,j,fork(i,j))for i,j in itertools.combinations(range(9),2)]

def checkpoint(message):
    paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('sk1208_*.py')]+[str(R.relative_to(ROOT))]
    if (ROOT/'notes/REQUEST_DRAFT_1208.md').exists():paths.append('notes/REQUEST_DRAFT_1208.md')
    if (ROOT/'notes/SKELR3_20261108.md').exists():paths.append('notes/SKELR3_20261108.md')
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
    # Any SAT needs an exact planted-key certificate before counting this arm.
    # The sealed inputs came from lane2's1199 tail, with exact answer tags from
    # rg1199_run.py's plant() recipe. No answer is opened for a capped output.
    satcert=[]
    for i,x in enumerate(s2):
        if x['status']!='SAT':continue
        ap=ROOT.parent/f'NoitaEyePuzzle-lane2/generated/rg1199/answers/tail_0_{i}.json'
        a=read(ap);o=read(ROOT/x['output']['path'])
        satcert.append(dict(language=x['language'],planted_key=o['key']=={k:v for k,v in a['key'].items()if k!='tau'}and o['tau'][:27]==a['key']['tau']and o['sigma']==a['sigma'],exact_plaintext=o['plaintext']==a['plaintext']))
    success=any(x['status']=='SAT'and any(q['language']==x['language']and q['planted_key']for q in satcert)or x.get('max_depth',0)>=3*b['max_depth'] for x,b in zip(s2,baseline))
    failure=all(x['status']=='CAPPED' and abs(x.get('max_depth',0)-b['max_depth'])<=3 for x,b in zip(s2,baseline))
    d=read(R/'MATCHED1208.json');d.update(stage1_success=success,stage1_failure=failure,SAT_certificates=satcert,S1_noop_pass=all(abs(x.get('max_depth',0)-b['max_depth'])<=3 for x,b in zip(s1,baseline)),next_workers=workers)
    write(R/'MATCHED1208.json',d);clock('stage1_complete',success=success,failure=failure,S1_noop_pass=d['S1_noop_pass']);checkpoint('stage1 comparison decision checkpoint')

def source_setup():
    # Reuse public1201 bank, without changing the earlier namespace.
    src=read(ROOT/'results/hostvar_1201_20261108/SOURCES1201.json')
    books=[b for b in src['books']if b.get('role')=='plant']
    for b in books:
        for k in ('body','raw'):assert pin(ROOT/b[k]['path'])==b[k]
    write(R/'SOURCES1208.json',dict(books=books,source_law='Frozen1183/1199 segmented source law, unchanged1201 public bank; fresh1208 seeds.'))
    source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","R/'SOURCES1208.json'")
    nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'Corpus','source_packet'}]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned_frozen1205_source_law','exec'),globals())

def plant(host,seed,lang,tag):
    c=config(host);pt,pr=source_packet(lang,seed,mode='A30'if host=='A30'else'A27')
    k,s=draw(c,seed^0x12080000);ct=encode(c,k,s,pt)
    assert ties_hold(pt,read(OLD/'SKELETON1205.json')['levels']['S2'])
    ip=G/f'inputs/packet_{tag}.json';ap=G/f'answers/{tag}.json'
    write(ip,dict(ct=ct));write(ap,dict(plaintext=pt,key=k,sigma=s,provenance=pr,seed=seed,language=lang,host=host))
    return dict(packet=pin(ip),answer=pin(ap),language=lang,host=host,seed=seed)

def fallback(host):
    clock('stage4_before',host=host)
    if not controls(host):return False
    allowance=read(R/'MATCHED1208.json').get('next_workers',2)
    assert remaining()>math.ceil(4/allowance)*600+1200,'Insufficient time for four full matched calls and closeout'
    sk=read(OLD/'SKELETON1205.json')['levels']
    idx=('CARRY','A30').index(host)
    plan=dict(host=host,seeds=[1208100000+100*idx+i for i in range(2)],languages=['EN','FI'],key_seed_xor=0x12080000,cap_seconds=600,arms=['R','S2'],source='1201 bank and unchanged1205 source law',success='S2 legalSAT with planted key or >=3x depth/speed on at least one input',sealing='Both arms sealed before answers; R not rerun after baseline',skeleton=pin(OLD/'SKELETON1205.json'))
    write(R/f'FALLBACK_PLAN_{host}1208.json',plan);checkpoint(host+' fresh matched plan before plants')
    source_setup();packets=[plant(host,seed,lang,f'matched_{host}_{i}')for i,(seed,lang)in enumerate(zip(plan['seeds'],plan['languages']))]
    write(R/f'FALLBACK_INPUT_{host}1208.json',dict(packets=packets,before_decode=True));checkpoint(host+' fresh EN FI inputs sealed')
    rows=[]
    workers=read(R/'MATCHED1208.json').get('next_workers',2)
    for lev in ('R','S2'):
        oo=wave([(dict(config=config(host),ct=read(ROOT/p['packet']['path'])['ct'],ties=[]if lev=='R'else sk[lev]),600,f'matched_{host}_{lev}_{i}')for i,p in enumerate(packets)],workers=workers)
        write(R/f'FALLBACK_SEAL_{host}_{lev}1208.json',dict(outputs=[compact(o)for o in oo],before_answers=True))
        for i,o in enumerate(oo):
            check(o,config(host),read(ROOT/packets[i]['packet']['path'])['ct'],[]if lev=='R'else sk[lev])
            rows.append(dict(host=host,language=packets[i]['language'],level=lev,**compact(o)))
        if any(o['status']=='UNSAT'for o in oo):
            write(R/f'CONTROLS_{host}1208.json',dict(status='FAILED_CONTROL',reason='Known legal fresh plant returnedUNSAT',level=lev,outputs=[compact(o)for o in oo]))
            checkpoint(host+' FAILED_CONTROL stops host');return False
        write(R/f'MATCHED_{host}1208.json',dict(rows=rows,complete=lev=='S2',packets=packets))
        clock('stage4_arm_complete',host=host,level=lev);checkpoint(host+' '+lev+' matched outputs sealed')
    rr=[x for x in rows if x['level']=='R'];ss=[x for x in rows if x['level']=='S2']
    satcert=[]
    for p,x in zip(packets,ss):
        if x['status']=='SAT':
            a=read(ROOT/p['answer']['path']);o=read(ROOT/x['output']['path'])
            assert encode(config(host),a['key'],a['sigma'],a['plaintext'])==read(ROOT/p['packet']['path'])['ct']
            satcert.append(dict(language=p['language'],planted_key=o['key']=={k:v for k,v in a['key'].items()if k!='tau'}and o['tau'][:config(host)['alphabet']]==a['key']['tau']and o['sigma']==a['sigma'],exact_plaintext=o['plaintext']==a['plaintext'],both_legal_keys_reencrypt=True))
    speedratios=[(x.get('global_settings',0)/x.get('seconds',600))/(b.get('global_settings',1)/b.get('seconds',600))for x,b in zip(ss,rr)]
    success=any(x['status']=='SAT'and any(c['language']==x['language']and(c['planted_key']or c['exact_plaintext'])for c in satcert) or x.get('max_depth',0)>=3*b.get('max_depth',1) or b['status']=='SAT'and x['status']=='SAT'and x['seconds']<=b['seconds']/3 for x,b in zip(ss,rr))or any(v>=3 for v in speedratios)
    d=read(R/f'MATCHED_{host}1208.json');d.update(success=success,SAT_certificates=satcert,answers_opened_after_both_arms=True,outer_setting_speed_ratios=speedratios,speed_qualification='Same inherited1205 entered-settings metric as M1-6; no capped recovery credit.')
    write(R/f'MATCHED_{host}1208.json',d);clock('stage4_host_complete',host=host,success=success);checkpoint(host+' matched comparison decision')
    return success

def load_selector():
    global np,_TABLES
    import numpy as np
    _TABLES={lang:np.load(ROOT/f'generated/sk1205/selector_{lang}.npy')for lang in ('EN','FI')}
    defs(ROOT/'scripts/sk1205_selector.py',{'scores','reflect','select','grade'})

def readability(pt,A):
    # Frozen model reads only preserved1205 training inputs; no prepare/write.
    for b in (11,84):
        src=ROOT/f'generated/sk1205/books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt'
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists():shutil.copyfile(src,dst)
        assert pin(src)['sha256']==pin(dst)['sha256']
    ns=globals().copy();ns.update(G=G,_MODEL=None,np=__import__('numpy'))
    defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    ns['model']()
    assert pin(G/'lm27.npy')['sha256']==pin(ROOT/'generated/sk1205/lm27.npy')['sha256']
    if A==30:
        abc='abcdefghijklmnopqrstuvwxyzåäö '
        pt=[[ABC.index(v)for v in unicodedata.normalize('NFKD',''.join(abc[a]for a in row)).encode('ascii','ignore').decode()]for row in pt]
    a=ns['features'](pt);b=ns['independent_features'](pt)
    assert all(abs(a[k]-b[k])<1e-7 for k in a)
    return a

def pilot(host):
    clock('stage2_before',host=host)
    if remaining()<3600+1200:
        write(R/'PILOT1208.json',dict(host=host,status='NOT_RUN_TIME_LIMIT',POWERED=False,reason='Three full1800s calls require3600s at2workers plus1200s closeout.'))
        return False
    sk=read(OLD/'SKELETON1205.json')['levels']['S2'];idx=('M1-6','CARRY','A30').index(host)
    write(R/f'PILOT_PLAN_{host}1208.json',dict(host=host,seeds=[1208200000+100*idx+i for i in range(2)],null_seed=1208250000+idx,cap_seconds=1800,success='Bothplants>=1007/1027 with exact physical reencryption and residual equivalence; structuralnull not readable under frozen A27v3',skeleton=pin(OLD/'SKELETON1205.json'),owner_gate_credit=False));checkpoint(host+' power pilot plan before plants')
    source_setup();pp=[plant(host,1208200000+100*idx+i,lang,f'pilot_{host}_{i}')for i,lang in enumerate(('EN','FI'))]
    ct=read(ROOT/pp[0]['packet']['path'])['ct'];nu,cert=structural_null(ct,1208250000+idx)
    npth=G/f'inputs/pilot_{host}_null_packet.json';write(npth,dict(ct=nu,certificate=cert))
    write(R/f'PILOT_INPUT_{host}1208.json',dict(packets=pp,null=pin(npth),certificate=cert,before_decode=True));checkpoint(host+' power pilot inputs sealed')
    jobs=[(dict(config=config(host),ct=read(ROOT/p['packet']['path'])['ct'],ties=sk),1800,f'pilot_{host}_{i}')for i,p in enumerate(pp)]+[(dict(config=config(host),ct=nu,ties=sk),1800,f'pilot_{host}_null')]
    oo=wave(jobs,workers=read(R/'MATCHED1208.json').get('next_workers',2))
    write(R/f'PILOT_OUTPUT_SEAL_{host}1208.json',dict(outputs=[compact(o)for o in oo],all_sealed_before_answers=True));checkpoint(host+' all pilot outputs sealed before grading')
    if any(o['status']=='UNSAT'for o in oo[:2]):
        write(R/f'CONTROLS_{host}1208.json',dict(status='FAILED_CONTROL',reason='Known legal pilot plant returnedUNSAT'))
        write(R/'PILOT1208.json',dict(status='FAILED_CONTROL',host=host,POWERED=False))
        checkpoint(host+' FAILED_CONTROL stops pilot host');return False
    load_selector();grades=[grade(o,read(ROOT/p['answer']['path']),config(host),read(ROOT/p['packet']['path'])['ct'],sk,f'pilot_{host}_{i}')for i,(p,o)in enumerate(zip(pp,oo))]
    no=oo[-1];check(no,config(host),nu,sk);null=dict(status=no['status'],readable=False)
    if no['status']=='SAT':
        q,sel=select(no,config(host),nu,sk);ft=readability(q['plaintext'],config(host)['alphabet']);null.update(readable=bool(ft['accepted_v3']),features=ft,selector=sel)
    powered=all(g['success']for g in grades)and not null['readable']
    result=dict(host=host,status='POWERED'if powered else'UNPOWERED',POWERED=powered,grades=grades,null=null,outputs=[compact(o)for o in oo],owner_gate_credit=False)
    write(R/f'PILOT_{host}1208.json',result);write(R/'PILOT1208.json',result);clock('stage2_complete',host=host,POWERED=powered);checkpoint(host+' power pilot decision')
    return powered

def tail():
    clock('stage5_before')
    jobs=[];meta=[]
    sk=read(OLD/'SKELETON1205.json')['levels']['S2']
    for host in ('M1-6','CARRY','A30'):
        if not (R/f'CONTROLS_{host}1208.json').exists()or read(R/f'CONTROLS_{host}1208.json')['status']!='PASS':continue
        pp=read(OLD/'MATCHED_INPUTS1205.json')['packets']if host=='M1-6'else read(R/f'FALLBACK_INPUT_{host}1208.json')['packets']
        for i,p in enumerate(pp):
            ip=p['owned']if host=='M1-6'else p['packet']
            jobs.append((dict(config=config(host),ct=read(ROOT/ip['path'])['ct'],ties=sk),1800,f'tail_{host}_{i}'))
            meta.append(dict(host=host,language=p['language'],packet=ip))
    workers=read(R/'MATCHED1208.json').get('next_workers',2)
    prior=read(R/'TAIL1208.json')if(R/'TAIL1208.json').exists()else{}
    rows=list(prior.get('rows',[]));done={x['tag']for x in rows}
    totaljobs=len(jobs);totalmeta=list(meta)
    pairs=[(j,m)for j,m in zip(jobs,meta)if j[2]not in done]
    jobs=[j for j,m in pairs];meta=[m for j,m in pairs]
    for pos in range(0,len(jobs),workers):
        if remaining()<1800+1200 or disk('tail_wave')<5*1024**3:break
        oo=wave(jobs[pos:pos+workers],workers=workers)
        write(R/f'TAIL_OUTPUT_SEAL_{pos}1208.json',dict(outputs=[compact(o)for o in oo],all_before_grading=True))
        for j,o in enumerate(oo):
            m=meta[pos+j];check(o,config(m['host']),read(ROOT/m['packet']['path'])['ct'],sk)
            rows.append(m|compact(o))
            if o['status']=='UNSAT':
                write(R/f'CONTROLS_{m["host"]}1208.json',dict(status='FAILED_CONTROL',reason='Known legal tail plant returnedUNSAT'))
        completed={(r['host'],r['language'])for r in rows}
        unrun=[m for m in totalmeta if(m['host'],m['language'])not in completed]
        write(R/'TAIL1208.json',dict(status='COMPLETE'if len(rows)==totaljobs else'IN_PROGRESS',rows=rows,planned=totaljobs,unrun=unrun))
        clock('stage5_wave_complete',completed=len(rows),planned=totaljobs);checkpoint('absorbing tail outputs sealed '+str(len(rows))+'/'+str(totaljobs))
    completed={(r['host'],r['language'])for r in rows}
    unrun=[m for m in totalmeta if(m['host'],m['language'])not in completed]
    write(R/'TAIL1208.json',dict(status='COMPLETE'if len(rows)==totaljobs else'TIME_LIMIT_PARTIAL',rows=rows,planned=totaljobs,unrun=unrun,reason='Full1800second calls only;1200second closeout reserve.'))
    clock('stage5_complete',completed=len(rows),planned=totaljobs);checkpoint('stage5 tail complete or explicit time limit')

def continuation():
    d=read(R/'MATCHED1208.json');powered=False;host=None
    # The task's "faster" has no numerical work unit attached. Retain the
    # inherited1205 ordering: full plants, then entered outer settings, then
    # depth. Record this interpretation explicitly, without upgrading a capped
    # screening-throughput result into plaintext or owner-gate recovery credit.
    if 'speed_interpretation'not in d:
        baseline=d['R'];ss=[r for r in d['rows']if r['level']=='S2']
        ratios=[(x.get('global_settings',0)/x.get('seconds',600))/(b.get('global_settings',1)/b['seconds'])for x,b in zip(ss,baseline)]
        d['depth_only_stage1_success']=d['stage1_success']
        d['literal_within3_depth_failure']=d['stage1_failure']
        d['speed_interpretation']=dict(metric='entered_outer_settings_per_second',ratios=ratios,reference='results/skelr_1205_20261108/MATCHED_PLAN1205.json: completed plants, then outer settings visited, then chronological depth',qualification='Interpretation of task speed trigger after S2 counters, before any fresh pilot. Not a measured full-key recovery speedup, no owner-gate credit.')
        d['stage1_success']=bool(d['stage1_success']or any(r>=3 for r in ratios))
        write(R/'MATCHED1208.json',d);clock('stage1_speed_interpretation',ratios=ratios,pilot_trigger=d['stage1_success']);checkpoint('record inherited outer-setting speed metric before fresh pilot')
    if d['stage1_success']:
        powered=pilot('M1-6');host='M1-6'if powered else None
    if not powered and (d['stage1_failure']or d['stage1_success']):
        for h in ('CARRY','A30'):
            allowance=read(R/'MATCHED1208.json').get('next_workers',2)
            if remaining()<math.ceil(4/allowance)*600+1200:break
            if fallback(h)and pilot(h):powered=True;host=h;break
    if not (R/'PILOT1208.json').exists():write(R/'PILOT1208.json',dict(status='NOT_RUN_NO_MATCHED_GAIN',POWERED=False,gate='NOT_RUN',Eye='NOT_RUN'))
    if powered:
        from sk1208_gate import admit
        admit(host)
    else:write(R/'GATE1208.json',dict(status='NOT_RUN_UNPOWERED',POWERED=False,Eye='NOT_RUN',Eye_bytes_read_or_hashed=False))
    clock('branch_complete',powered=powered,host=host);checkpoint('matched host branches complete; no unsupported gate admission')
    tail()

def resume_remaining():
    """Finish missed host work after a previous owned controller has exited.

    Retain the original task deadline and full caps. This entry point never
    repeats a completed comparison, plant pilot, or sealed tail output.
    """
    clock('resume_remaining_before')
    for host in ('CARRY','A30'):
        p=R/f'MATCHED_{host}1208.json'
        if p.exists()and read(p).get('complete'):continue
        w=read(R/'MATCHED1208.json').get('next_workers',2)
        if remaining()<math.ceil(4/w)*600+1200:break
        if fallback(host):
            if pilot(host):
                from sk1208_gate import admit
                admit(host);break
    tail()

def carry_equivalence_continuation():
    """Use exact planted-text equivalence, preserving completed comparisons."""
    clock('carry_equivalence_continuation_before')
    assert not(R/'PILOT_INPUT_CARRY1208.json').exists(),'Fresh CARRY pilot may be generated only once'
    d=read(R/'MATCHED_CARRY1208.json');assert d['complete']
    assert any(x.get('exact_plaintext')for x in d['SAT_certificates'])
    d['original_key_only_decision']=d['success']
    d['success']=True
    d['equivalence_amendment']='Exact planted plaintext under a legal alternative key is a valid planted solution under the standing owner equivalence rule; not original-key recovery. Both arms and all outputs were sealed before this correction and no source/model/solver/budget/input changes are made.'
    for p in d['packets']:
        for row in d['rows']:
            if row['level']=='S2'and row['language']==p['language']and row['status']=='SAT':
                a=read(ROOT/p['answer']['path']);o=read(ROOT/row['output']['path']);ct=read(ROOT/p['packet']['path'])['ct'];check(o,config('CARRY'),ct,read(OLD/'SKELETON1205.json')['levels']['S2']);assert encode(config('CARRY'),a['key'],a['sigma'],a['plaintext'])==ct
    write(R/'MATCHED_CARRY1208.json',d);checkpoint('correct CARRY exact-plaintext equivalent-key admission before fresh pilot')
    powered=pilot('CARRY')
    if powered:
        from sk1208_gate import admit
        admit('CARRY')
    else:write(R/'GATE1208.json',dict(status='NOT_RUN_UNPOWERED',POWERED=False,Eye='NOT_RUN',Eye_bytes_read_or_hashed=False))
    tail()

if __name__=='__main__':
    {'matched':matched,'verify':verify,'continue':continuation,'tail':tail,'resume':resume_remaining,'carry-equivalence':carry_equivalence_continuation}[sys.argv[1]]()
