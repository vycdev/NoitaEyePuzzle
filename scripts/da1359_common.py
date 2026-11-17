"""Synthetic restart-disagreement practice puzzles; task-local writes only."""
import os, sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/da1359'; R=ROOT/'results/disagree_1359_20261117'
PY='/Users/vycdev/eyeloop/venv/bin/python'; ABC='abcdefghijklmnopqrstuvwxyz '
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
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
defs(ROOT/'scripts/ln1350_run.py',{'lm_score','grade','asout','prefix','serialize'})
defs(ROOT/'scripts/tq1283_child.py',{'parse','native_input'})
defs(ROOT/'scripts/ln1350_lns.py',{'name_block','row_weights','block','readability'})
def clock(stage,launch=False,solver=False,**kw):
    elapsed=time.monotonic()-read(R/'START.json')['start_monotonic']; free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free))
    assert elapsed<14400,'FOUR_HOUR_CAP'
    if launch or solver: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def timed(args,tag,cap,cwd=ROOT):
    clock('launch_'+tag,True); beg=time.monotonic(); child=None
    with (G/'tmp'/(tag+'.log')).open('w') as fd:
        try:
            child=subprocess.Popen(list(map(str,args)),cwd=cwd,stdout=fd,stderr=subprocess.STDOUT)
            event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap,args=list(map(str,args))))
            try: child.wait(timeout=cap)
            except subprocess.TimeoutExpired: child.kill()
        finally:
            if child is not None:
                if child.poll() is None: child.kill()
                child.wait(); event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-beg))
    assert child.returncode==0,(tag,(G/'tmp'/(tag+'.log')).read_text()[-4000:])
def checkpoint(label,extras=()):
    clock('checkpoint_'+label)
    paths=['scripts/da1359_common.py','scripts/da1359_run.py','results/disagree_1359_20261117',*extras]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','DISAGREE1359: '+label],check=True)
