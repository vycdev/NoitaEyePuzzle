"""COMMUTEREL: edit prices for public Noita puzzle copy maps, no decoder."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
from pathlib import Path
import json,hashlib,datetime as dt,random,collections,itertools,time,shutil,subprocess,re,unicodedata,math,ast
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/cr1257';R=ROOT/'results/commute_release_1257_20261110'
START=dt.datetime.fromisoformat('2026-11-10T13:21:47+00:00')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
N=83;L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:b])for b in range(9)];CELLS=[(b,t)for b,n in enumerate(L)for t in range(n)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();free=shutil.disk_usage(ROOT).free
 assert elapsed<10800,'THREE_HOUR_CAP';assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=free,**kw)
 with (R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
 print(stage,round(elapsed,3),kw,flush=True)
def pin(p,git=True):
 p=Path(p);v=p.read_bytes();s=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p);x=dict(path=s,bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
 if git:x.update(source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',s],cwd=ROOT,text=True).strip(),git_blob=subprocess.check_output(['git','hash-object',s],cwd=ROOT,text=True).strip())
 return x
def load_defs(path,names):
 tree=ast.parse((ROOT/path).read_text());nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names];assert {x.name for x in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
load_defs('scripts/oc1251_common.py',{'DSU','pos','source_partition','implied_runs'})
load_defs('scripts/cb1252_common.py',{'inverse','compose','permutation_inverse','permutation_compose','power','shape','geometry','eye','closed_maps','squares'})
