"""Step918 local accounting and byte-pinned step917 dependencies."""
import os,sys,json,time,datetime,hashlib,subprocess,random,math,collections,re,itertools,ctypes as C
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[1];G=R/'generated';D917=ROOT/'results/small_key_longjob_20261102'
S=D917/'generated/pins/898'
START=datetime.datetime.fromisoformat('2026-11-02T15:52:56+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
sys.path.insert(0,str(D917))
import numpy as np
from readability917 import features_v3,accepts_v3,models,alphabet,sequence,natural,split,SETS,L,OFF,TREE,sha,read,digest,canon,load
RULE=read(D917/'READABILITY_FREEZE.json')['rules']['27']
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');q.replace(p)
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();assert s<14400,'4h cap'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);return row
def charge(stage,seconds,limit=3000,**kw):
 p=R/'MACHINE.jsonl';used=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
 assert used+seconds<=limit,'machine budget'
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds,**kw))+'\n')
 return used+seconds
