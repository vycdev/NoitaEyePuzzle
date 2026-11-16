"""MIDRUNG synthetic puzzle utilities; no historical module import side effects."""
import os, sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/mr1338'
R = ROOT/'results/midrung_1338_20261116'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-11-16T19:48:30+00:00')
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for name in ('tmp','cache','inputs','answers','outputs','books'):
    (G/name).mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes = [n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
import numpy as np
defs(ROOT/'scripts/tq1283_model.py',{'source','Union'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'parse','native_input'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
def clock(stage, **kw):
    elapsed = (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed < 14400, 'FOUR_HOUR_LIMIT'
    if kw.get('solver'): assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def fraction_counts(num,den):
    # The custom 1298/25% rung used Hamilton/largest remainder rounding.
    # Preserve that rule for new intermediate rungs, with nearest total.
    counts = [n*num//den for n in L]
    target = (sum(L)*num*2+den)//(2*den)
    for b in sorted(range(9),key=lambda b:(-(L[b]*num%den),b))[:target-sum(counts)]:
        counts[b] += 1
    assert sum(counts) == target
    return counts
def crib(text,num,den):
    counts = fraction_counts(num,den)
    return [[x if t<counts[b] else None for t,x in enumerate(row)] for b,row in enumerate(text)]
def checkpoint(label):
    clock('checkpoint_'+label)
    paths = ['scripts/mr1338_common.py','scripts/mr1338_run.py','results/midrung_1338_20261116']
    for p in ('notes/MIDRUNG_20261116.md','notes/pending/step1338_IDEAS_ROWS.md'):
        if (ROOT/p).exists(): paths.append(p)
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','MIDRUNG1338: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode == 0: return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
def model_tables():
    return {lang:{k:v for k,v in np.load(G/f'lm_{lang}.npz').items()} for lang in ('en','fi')}
TABLES = None
def lm_score(text,lang):
    global TABLES
    if TABLES is None: TABLES = model_tables()
    return sum(float(TABLES[lang][f'lp{min(i+1,4)}'][tuple(row[max(0,i-3):i+1])]) for row in text for i in range(len(row)))
def grade(packet,answer,out):
    cert = certificate(packet,out['key'],out['plaintext'])
    assert legal(out['key'],29)
    if cert: assert physical(out['plaintext'],out['key'],29) == packet['ciphertext']
    assert abs(lm_score(out['plaintext'],packet['language'])-out['lm']) < 1e-7
    return dict(certified=cert,correct=sum(x==y for r,s in zip(answer['plaintext'],out['plaintext']) for x,y in zip(r,s)),names_right=sum(x==y for x,y in zip(answer['key']['q'],out['key']['q'])),moves_right=sum(x==y for x,y in zip(answer['key']['T'],out['key']['T'])),move_cells_right=sum(x==y for r,s in zip(answer['key']['T'],out['key']['T']) for x,y in zip(r,s)),LM=out['lm'],proposals=out['proposals'])
