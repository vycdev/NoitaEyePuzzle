"""Frozen restart portfolios for synthetic Noita practice puzzles only."""
import os, sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/pf1360'; R = ROOT/'results/portfolio_1360_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'; ABC = 'abcdefghijklmnopqrstuvwxyz '
for name in ('tmp','cache','inputs','outputs','workerroots'):
    (G/name).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
def defs(path,names):
    src=Path(path).read_text()
    if Path(path).name=='tq1283_replay.py':
        src=src.replace('np.load(G/f\'lm_{packet["language"]}.npz\')','tables_for(packet["language"])')
    nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'})
import numpy as np
_TABLES={}
def tables_for(language):
    if language not in _TABLES:
        with np.load(G/f'lm_{language}.npz') as d: _TABLES[language]={k:d[k] for k in d.files}
    return _TABLES[language]
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'})
defs(ROOT/'scripts/tq1283_child.py',{'parse','native_input'})
defs(ROOT/'scripts/ln1350_run.py',{'lm_score','asout'})
def clock(stage,launch=False,solver=False,**kw):
    elapsed=time.monotonic()-read(R/'START.json')['start_monotonic']; free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_CAP'
    if launch or solver: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def assess(p,out,threshold):
    """Input/output only: complete physical certificate and suffix LM."""
    text=out['plaintext'];key=out['key'];n=p['n'];a=p['a']
    shape=(len(text)==len(p['ciphertext']) and all(len(x)==len(y) for x,y in zip(text,p['ciphertext'])))
    valid_key=legal(key,n,a)
    cert=bool(shape and valid_key and certificate(p,key,text))
    reencrypt=bool(shape and valid_key and physical(text,key,n)==p['ciphertext'])
    unknown=[(row,t) for cr,row in zip(p['crib'],text) for t,x in enumerate(cr) if x is None]
    tab=tables_for(p['language'])
    score=sum(float(tab[f'lp{min(t+1,4)}'][tuple(row[max(0,t-3):t+1])]) for row,t in unknown)
    mean=score/max(1,len(unknown))
    return dict(legal=valid_key,certified=cert,exact_reencrypt=reencrypt,unknown_characters=len(unknown),suffix_lm=score,suffix_mean=mean,accepted=bool(cert and reencrypt and mean>=threshold),readable=bool(cert and reencrypt and mean>=threshold))
def timed(args,tag,cap,cwd=ROOT):
    clock('launch_'+tag,True);beg=time.monotonic();child=None
    with (G/'tmp'/(tag+'.log')).open('w') as fd:
        try:
            child=subprocess.Popen(list(map(str,args)),cwd=cwd,stdout=fd,stderr=subprocess.STDOUT)
            event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap,args=list(map(str,args))))
            child.wait(timeout=cap)
        finally:
            if child is not None:
                if child.poll() is None:child.kill()
                child.wait();event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-beg))
    assert child.returncode==0,(tag,(G/'tmp'/(tag+'.log')).read_text()[-3000:])
def checkpoint(label,extras=()):
    clock('checkpoint_'+label)
    subprocess.run(['git','add','--','scripts/pf1360_common.py','scripts/pf1360_run.py','results/portfolio_1360_20261117',*extras],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','PORTFOLIO1360: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
