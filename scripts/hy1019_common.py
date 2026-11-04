import sys;sys.dont_write_bytecode=True
"""Task-owned serial puzzle IO; no imports with historical write side effects."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/hybrid_naming_1019_20261104';G=R/'generated'
PR=ROOT/'results/language_naming_1013_20261104';PG=PR/'generated'
for d in ['tmp','cache','models','inputs','outputs','answers','books']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import json,hashlib,datetime,time,subprocess,random,itertools,re,functools,math,resource
START=datetime.datetime.fromisoformat('2026-11-04T15:40:06+00:00')
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
LANE1=Path('/Users/vycdev/code/NoitaEyePuzzle');LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def clock(stage,**kw):
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),conservative_machine_minutes=elapsed/60,**kw)
 with (R/'CLOCK1019.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);assert elapsed<12600,'210 conservative machine minute cap';return row

def load_module(path,name):
 import types
 mod=types.ModuleType(name);mod.__file__=str(path);exec(Path(path).read_text(),mod.__dict__);return mod

def packet995(path):
 tok=iter(Path(path).read_text().split());n,a,b=map(int,[next(tok),next(tok),next(tok)]);cap=float(next(tok));limit,en,variant,seed,profile=map(int,[next(tok)for _ in range(5)])
 domains=[[int(next(tok))for _ in range(int(next(tok)))]for _ in range(4)];q=[int(next(tok))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  length,known=int(next(tok)),int(next(tok));ct.append([int(next(tok))for _ in range(length)]);cr.append([int(next(tok))for _ in range(known)])
 seeds=[]
 if variant==5:
  for _ in range(int(next(tok))):seeds.append(dict(keyword=[int(next(tok)),int(next(tok)),0,0],q=[int(next(tok))for _ in range(n)]))
 assert not list(tok);return dict(seed_names=seeds,n=n,a=a,ct=ct,cr=cr,cap=cap,limit=limit,en=en,variant=variant,seed=seed,profile=profile,domains=domains,q=q)

def encode995(p,admin=True):
 d=[p['n'],p['a'],len(p['ct']),p['cap'],p['limit'],p['en']]
 if admin:d += [p['variant'],p['seed'],p['profile']]
 for v in p['domains']:d += [len(v),*v]
 d+=p['q']
 for c,r in zip(p['ct'],p['cr']):d += [len(c),len(r),*c,*r]
 return ' '.join(map(str,d))+'\n'
def flatten(x):return sum(x,[])
def split(x):return [list(x[sum(L[:i]):sum(L[:i+1])])for i in range(len(L))]
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
