"""DECK83 synthetic Noita practice puzzles; task-local bounded children."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/d83_1366'; R=ROOT/'results/deck83_1366_20261117'
START=dt.datetime.fromisoformat('2026-11-17T10:56:19+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','answers','outputs','inherited'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns=None):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals() if ns is None else ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate','pin'})
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'})
defs(ROOT/'scripts/mf1322_run.py',{'keyfile','beam_parse'})
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def background():
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
def call(args,tag,cap):
    clock('launch_'+tag,True);beg=time.monotonic()
    with (G/'tmp'/(tag+'.log')).open('w') as log:
        child=subprocess.Popen(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
        try:child.wait(timeout=cap)
        finally:
            if child.poll() is None:child.kill();child.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-beg))
    assert child.returncode==0,(tag,(G/'tmp'/(tag+'.log')).read_text()[-2500:])
    return time.monotonic()-beg
def native(p,key,tag,seconds=0,seed=1366000):
    stem=G/'outputs'/tag;native_input(p,str(stem)+'.in');keyfile(str(stem)+'.warm',key)
    took=call([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out',seconds,seed,str(stem)+'.warm'],tag,max(30,seconds+10))
    out=parse(str(stem)+'.out');out['wall_seconds']=took;write(str(stem)+'.json',out);return out
def beam(p,key,tag):
    stem=G/'outputs'/tag;native_input(p,str(stem)+'.in');keyfile(str(stem)+'.warm',dict(q=list(range(p['n'])),T=key['T']))
    took=call([G/'beam',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out',0,256,1366000,str(stem)+'.warm',8],tag,300)
    out=beam_parse(str(stem)+'.out');out['wall_seconds']=took;write(str(stem)+'.json',out);return out
TABLES={}
def suffix_score(p,text):
    import numpy as np
    la=p['language']
    if la not in TABLES:TABLES[la]=np.fromfile(G/f'lm_{la}.bin',dtype='<f8')
    vals=[]
    for row,cr in zip(text,p['crib']):
        for t,x in enumerate(row):
            if cr[t] is not None:continue
            order=min(4,t+1);ix=0;off=sum(27**k for k in range(1,order))
            for v in row[t-order+1:t]:ix=ix*27+v
            vals.append(float(TABLES[la][off+ix*27+x]))
    return sum(vals)/len(vals)
def decision(p,o):
    cert=certificate(p,o['key'],o['plaintext']);score=suffix_score(p,o['plaintext'])
    return dict(legal=legal(o['key'],p['n']),certificate=cert,exact_reencrypt=encrypt(o['plaintext'],o['key'],p['n'])==p['ciphertext'],suffix_mean=score,accepted=cert and score>=-2.46)
def grade(p,a,o):
    d=decision(p,o);correct=sum(x==y for rr,tt in zip(a['plaintext'],o['plaintext']) for x,y in zip(rr,tt))
    return dict(**d,correct=correct,accuracy=correct/1027,physical_correct=correct if d['certificate'] else None,passes=d['accepted'] and correct>=1007,names=sum(x==y for x,y in zip(a['key']['q'],o['key']['q'])),moves=sum(x==y for x,y in zip(a['key']['T'],o['key']['T'])))
def checkpoint(stage):
    clock('checkpoint_'+stage)
    dump('CHECKPOINT_'+stage,dict(utc=utc(),awake_seconds=clock('stage_'+stage+'_done')))
    subprocess.run(['git','add','--','scripts/d83_1366_*','results/deck83_1366_20261117','notes/DECK83_20261117.md'],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','DECK83 1366: '+stage],check=True)
    for _ in range(10):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
