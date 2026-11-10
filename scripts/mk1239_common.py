"""Task-local short-key puzzle experiments. No input is opened by import."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/mk1239'; R=ROOT/'results/marathon112_1239_20261110'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache'); os.environ['PYTHONDONTWRITEBYTECODE']='1'
import ast, collections, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-09T23:46:50+00:00'); END=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python'; ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]
def setup():
    for p in (G,R,*[G/x for x in ('tmp','cache','books','inputs','answers','outputs','pins')]): p.mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n!.gitignore\n')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(x,sort_keys=True)+'\n')
def pin(p):
    p=Path(p);s=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(s),sha256=hashlib.sha256(s).hexdigest())
def clock(stage):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1239',dict(utc=utc(),stage=stage,awake_seconds=elapsed));assert elapsed<14400,'TIME_LIMIT';return elapsed
def disk(stage,launch=True):
    n=shutil.disk_usage(ROOT).free;event('DISK_MONITOR1239',dict(utc=utc(),stage=stage,free_bytes=n));assert n>=5*1024**3 if launch else n>=3*1024**3;return n
def checkpoint(stage):
    clock(stage);disk(stage,False)
    paths=['scripts/mk1239*','results/marathon112_1239_20261110','generated/mk1239/.gitignore','notes/MARATHON112_20261110.md','notes/IDEAS.md','notes/pending','README.md','data/research-map.json','research-map.html']
    paths=[p for p in paths if '*' in p or (ROOT/p).exists()]
    subprocess.run(['git','add','-A','--',*paths],check=True)
    subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','commit','-m','MARATHON112 step1239: '+stage],check=True)
    for _ in range(12):
        if subprocess.run(['git','push','origin','HEAD:main']).returncode==0:return
        subprocess.run(['git','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('PUSH_FAILED')
def pushed(name):
    p=R/(name+'.json');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),'FREEZE_NOT_PUSHED'
def norm(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower()).encode('ascii','ignore').decode()).split())
def pattern(s):
    d={};return tuple(d.setdefault(x,len(d)) for x in s)
def defs(path,names):
    nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
ROLES=[0,1,2,3,4,5,6,5,8];ENTRY=[86,89,92,50,52,54,56,58,60]
PAIR_LAWS=[[(1,28),(2,31),(3,35)],[(1,28),(2,31),(3,35)],[(1,28),(2,31),(3,35)],[(1,17),(3,34),(8,45),(12,50)],[(1,16),(4,25),(9,35),(12,43),(20,51)],[(1,29),(5,39),(10,44),(14,47),(19,52),(22,55)]]
EXTRA=[0,5,24,0,0,0]
defs('scripts/m111_1233_models.py',{'DSU','geometry','source_classes','transform'})
defs('scripts/m111_1233_round3_models.py',{'transform3'})
defs('scripts/m111_1233_bridge_models.py',{'bridge_actions','bridge_encode','bridge_metrics'})
defs('scripts/m111_1233_late_models.py',{'late_grammar'})
defs('scripts/m111_1233_root.py',{'pattern_certificate'})
defs('scripts/s3c1230_base_root.py',{'matching'})
defs('scripts/m111_1233_late_roots.py',{'images','rootR','rootOwn'})
def windows():return read(G/'pins/SKELETON1225.json')['windows']
