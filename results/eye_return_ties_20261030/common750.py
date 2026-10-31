import os,sys,pathlib
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'; OLD=ROOT/'results/eye_map_source_20261030'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
sys.path.insert(0,str(OLD))
from common747 import L,OPEN,NAMES,OFF,MAIN,MACHINES,FLOORS,LABELS,EYE_BINS,load,stream,sha,objsha,fork,UF,edges,graph,shape,qs,cp,exact,paired,delta,balanced
import json,datetime,time,hashlib,collections,statistics,math,itertools,subprocess
START=datetime.datetime.fromisoformat('2026-10-30T22:24:23+00:00');PY='/Users/vycdev/eyeloop/venv/bin/python'
raw_load=load
def load(p):
 x=raw_load(p)
 if isinstance(x,dict) and x.get('_kind')=='step750_group_parts':
  base=pathlib.Path(p).parent;groups={}
  for n in x.pop('_group_parts'):
   z=raw_load(base/n);assert not groups.keys()&z.keys();groups.update(z)
  expected=x.pop('_canonical_hash');x.pop('_kind');x['groups']=groups;assert objsha(x)==expected
 return x

def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):return dict(path=str(pathlib.Path(p).relative_to(ROOT)),bytes=pathlib.Path(p).stat().st_size,sha256=sha(p))
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=e,remaining_seconds=14400-e)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
 if e>14400-(0 if delivery else 1500):raise TimeoutError('25 minute delivery reserve')
 return 14400-e-(0 if delivery else 1500)
def env():
 e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');return e
def boot(v,tags,median=True):
 import numpy as np
 a=np.array(v,float);r=np.random.default_rng(750090000);ix=np.arange(len(a));strata={}
 for i,t in enumerate(tags):strata.setdefault(t,[]).append(i)
 plan=np.concatenate([r.choice(g,(2000,len(g)),replace=True) for g in strata.values()],axis=1)
 y=np.nanmedian(a[plan],axis=1) if median else np.nanmean(a[plan],axis=1)
 return dict(median=float(np.nanmedian(a)),whole_block95=[float(x) for x in np.quantile(y,[.025,.975])])
if __name__=='__main__':clock('start_recorded');save('START.json',dict(utc=START.isoformat(),cap_seconds=14400,delivery_reserve_seconds=1500,namespace=750000000,workers_max=2,python=PY))
