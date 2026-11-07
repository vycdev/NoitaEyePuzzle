"""MARATHON99 puzzle utilities; importing this module never reads Eye data."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = Path(os.environ.get('M99_GENERATED_ROOT',str(ROOT/'generated/m99_1163'))).resolve()
R = Path(os.environ.get('M99_RESULTS_ROOT',str(ROOT/'results/marathon99_1163_20261107'))).resolve()
assert G.is_relative_to(ROOT/'generated') and R.is_relative_to(ROOT)
for p in (G, R, G/'tmp', G/'cache', G/'books', G/'logs', G/'pinned'):
    p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math, random, re, subprocess, time
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-11-07T02:51:56+00:00')
DEADLINE = START + dt.timedelta(seconds=12600)
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
ALIGN = [54,57,60,50,52,54,56,58,60]
MASK = [True]*24+[False]*4+[True]*4+[False]*4+[True]*13
OPEN = [24,24,24,5,9,5,20,20,20]
def fork(i,j): return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE = [(i,j,fork(i,j)) for i,j in itertools.combinations(range(9),2)]
COPIES = [(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),method='All elapsed time charged on owner-declared nonsleeping Mac',numerical_workers=1,threads=1,**kw)
    with (R/'CLOCK1163.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True);assert now<DEADLINE;return row
def child(script,args,cap,tag,memory=6*1024**3):
    """Retry one monitor fault, then use child self-reporting fallback."""
    attempts=[]
    for attempt,mode in enumerate(('libproc','libproc','self')):
        log=G/'logs'/f'{tag}_{attempt}.log';receipt=G/'logs'/f'{tag}_{attempt}.monitor.json'
        cmd=[PY,str(ROOT/'scripts/m99_1163_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode',mode,'--receipt',str(receipt),'--',str(ROOT/script),*map(str,args)]
        with log.open('w') as f:
            p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        if not receipt.exists():raise RuntimeError(f'Supervisor missing receipt: {log}')
        row=read(receipt)|dict(tag=tag,attempt=attempt,mode=mode,log=pin(log),receipt=pin(receipt),supervisor_returncode=p.returncode)
        attempts.append(row)
        with (R/'CHILDREN1163.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
        if row['reason']!='MONITOR_FAULT':break
    return dict(final=attempts[-1],attempts=attempts)
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('m99_1163_*')]+[str(R.relative_to(ROOT)),'notes/MARATHON99_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
    paths += ['notes/pending/step'+str(s)+'_IDEAS_ROWS.md' for s in (1156,1158,1161)]
    tracked=set(subprocess.check_output(['git','ls-files','--',*paths],text=True).splitlines())
    paths=[p for p in paths if (ROOT/p).exists() or p in tracked]
    subprocess.run(['git','add','-A','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON99 step1163: '+label],check=True)
    for _ in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Delivery failed')
