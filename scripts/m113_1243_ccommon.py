"""Task-local Noita puzzle experiment utilities. Imports open no puzzle inputs."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/m113_1243/canonical'
R = ROOT / 'results/marathon113_1243_20261110/canonical'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
for k in ('TMPDIR','TEMP','TMP'): os.environ[k] = str(G/'tmp')
os.environ['XDG_CACHE_HOME'] = str(G/'cache')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
import ast, collections, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
START = dt.datetime.fromisoformat('2026-11-10T03:47:50+00:00')
END = START + dt.timedelta(hours=4)
STOP = END - dt.timedelta(minutes=25)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
def setup():
    for p in ('tmp','cache','books','pins','inputs','answers','outputs','logs'): (G/p).mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n')
    R.mkdir(parents=True,exist_ok=True)
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    q=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    q.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n');os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);s=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(s),sha256=hashlib.sha256(s).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x),sort_keys=True)+'\n')
def clock(stage):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    event('CLOCK1243',dict(stage=stage,charged_awake_seconds=elapsed,method='All UTC elapsed charged on owner-declared nonsleeping Mac'))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    return elapsed
def disk(stage):
    free=shutil.disk_usage(ROOT).free
    size=sum(p.stat().st_size for p in G.parent.rglob('*') if p.is_file())
    event('DISK1243',dict(stage=stage,free_bytes=free,own_bulk_bytes=size))
    assert free>=6*1024**3,'BELOW_6_GiB'
    assert size<3*1024**3,'OWN_3_GiB_CAP'
    return free
def checkpoint(label):
    clock('checkpoint:'+label);disk('checkpoint')
    paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('m113_1243_*')]+[str(R.parent.relative_to(ROOT))]
    paths += [str(p.relative_to(ROOT))for p in [ROOT/'notes/MARATHON113_20261110.md',ROOT/'notes/pending/step1243_IDEAS_ROWS.md']if p.exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON113 step1243: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_RETRIES')
def pushed(n):
    p=R/(n+'.json')
    assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),'FREEZE_NOT_PUSHED'
def gitbytes(rev,p): return subprocess.check_output(['git','show',rev+':'+p])
def norm(s):return ' '.join(re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower()).encode('ascii','ignore').decode()).split())
def textnorm(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())
def pattern(s):
    d={};return [d.setdefault(x,len(d))for x in s]
def defs(p,names,ns):
    nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
if __name__=='__main__':setup();checkpoint(sys.argv[1])
