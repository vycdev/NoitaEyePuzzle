"""CONFLICTREPAIR1327: synthetic card-puzzle experiments and bounded children."""
import os,sys
sys.dont_write_bytecode=True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import ast,ctypes,datetime as dt,hashlib,itertools,json,random,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/cr1327';R=ROOT/'results/conflictrepair_1327_20261116'
START=dt.datetime.fromisoformat('2026-11-16T16:31:23+00:00');LIMIT=12600
PY=sys.executable
for _d in ('tmp','cache','inputs','answers','outputs'):(G/_d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'})
defs(ROOT/'scripts/mf1322_run.py',{'keyfile','beam_input','beam_parse'})
defs(ROOT/'scripts/tq1283_replay.py',{'physical'})
def pin(path):
    p=Path(path);v=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
def clock(stage,launch=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<LIMIT,'3.5_HOUR_CAP'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw):
    elapsed=clock('checkpoint_'+stage);event('STAGES',dict(stage=stage,elapsed=elapsed,**kw));print(json.dumps(dict(stage=stage,elapsed=elapsed,**kw)),flush=True)
def background():
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
def call(args,tag,cap=300):
    elapsed=clock('launch_'+tag,True);assert LIMIT-elapsed>cap+90,'CLOSEOUT_RESERVE'
    t=time.monotonic()
    with (G/'tmp'/(tag+'.log')).open('w')as log:
        child=subprocess.Popen(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
        try:child.wait(timeout=cap)
        finally:
            if child.poll()is None:child.kill();child.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-t))
    assert child.returncode==0,(tag,child.returncode,(G/'tmp'/(tag+'.log')).read_text()[-2000:])
    return time.monotonic()-t
def seal(path,tag):dump('SEAL_'+tag,dict(output=pin(path),utc=utc()))
def callpair(jobs):
    """One idle controller, at most two single-thread native workers, all reaped."""
    assert 1<=len(jobs)<=2
    active=[];times={}
    try:
        for args,tag,cap in jobs:
            elapsed=clock('launch_'+tag,True);assert LIMIT-elapsed>cap+90,'CLOSEOUT_RESERVE'
            log=(G/'tmp'/(tag+'.log')).open('w');t=time.monotonic()
            child=subprocess.Popen(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT)
            active.append((child,log,t,tag,cap));event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
        for child,log,t,tag,cap in active:
            child.wait(timeout=max(1,cap-(time.monotonic()-t)))
            times[tag]=time.monotonic()-t
            assert child.returncode==0,(tag,child.returncode)
    finally:
        for child,log,t,tag,cap in active:
            if child.poll()is None:child.kill();child.wait()
            times.setdefault(tag,time.monotonic()-t);log.close();event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=times[tag]))
    return times
def check(p,key,tag,mode='check',cap=180):
    stem=G/'outputs'/tag;beam_input(p,str(stem)+'.in');keyfile(str(stem)+'.warm',key)
    took=call([G/'repair',mode,str(stem)+'.in',str(stem)+'.warm',str(stem)+'.json'],tag,cap)
    seal(str(stem)+'.json',tag);return read(str(stem)+'.json')
def independent(p,key):
    n=p['n'];decks=[list(range(n))for _ in p['crib']];masks=[set()for _ in p['crib']];obs=[];first=None;conflicts=0
    for t in range(max(map(len,p['crib']))):
        for b,row in enumerate(p['crib']):
            if t>=len(row)or row[t]is None:continue
            x=row[t];y=p['ciphertext'][b][t];c=decks[b][p['readers'][x]]
            now=dict(body=b,clock=t,letter=x,glyph=y,origin_card=c,prefix_mask=sum(1<<j for j in masks[b]))
            incompatible=[]
            for old in obs:
                if (old['origin_card']==c and old['glyph']!=y)or(old['glyph']==y and old['origin_card']!=c):
                    conflicts+=1
                    incompatible.append(old)
            if incompatible and first is None:
                old=incompatible[-1];first=dict(depth=len(obs),earlier=old,event=now,culprits=sorted(masks[b]|{j for j in range(p['a'])if old['prefix_mask']&(1<<j)}))
            obs.append(now);masks[b].add(x);decks[b]=[decks[b][(v+1)%n]for v in key['T'][x]]
    if first is None:first=dict(depth=len(obs),culprits=[])
    return dict(conflicts=conflicts,**first)
def beam(p,key,tag):
    stem=G/'outputs'/tag;beam_input(p,str(stem)+'.in');keyfile(str(stem)+'.warm',dict(q=list(range(p['n'])),T=key['T']))
    took=call([G/'beam',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out',0,256,1327001,str(stem)+'.warm',8],tag,300)
    seal(str(stem)+'.out',tag);out=beam_parse(str(stem)+'.out');out['wall_seconds']=took;return out
def grade(p,ans,out):
    text=out['plaintext'];key=out['key'];assert legal(key,p['n'],p['a'])
    correct=sum(x==y for rr,tt in zip(ans['plaintext'],text)for x,y in zip(rr,tt));cert=certificate(p,key,text)
    if cert:assert physical(text,key,p['n'])==p['ciphertext']
    return dict(correct=correct,certificate=cert,success=correct>=1007 and cert,residual_equivalence=cert,exact_moves=sum(x==y for x,y in zip(key['T'],ans['key']['T'])))
