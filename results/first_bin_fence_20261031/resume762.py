print('762_RESUME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base762 import *
import study762 as W
import cohort762 as H
ORIGINAL_KEYS=W.make_keys

def cached_keys(stage,n,base):
 path=G/stage/'keys.jsonl'
 if not path.exists():return ORIGINAL_KEYS(stage,n,base)
 values=list(rows(path));jobs=read(G/stage/'key_jobs.json');assert len(values)==n and len(jobs)==n
 for i,(v,j) in enumerate(zip(values,jobs)):
  expected=dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']));assert j==expected and all(v[k]==x for k,x in expected.items());assert set(v['keys'])=={'K0','R_6_3'}
 save('KEY_CACHE_REUSE.json',dict(stage=stage,records=n,sha256=sha(path),jobs_sha256=sha(G/stage/'key_jobs.json'),all_job_records_exact=True,rule='identical serialized keys; avoid redundant constructor child after startup watchdog restart'))
 return {v['trial']:v for v in values}

def complete_rows(path):
 out=[]
 if not path.exists():return out
 with path.open() as f:
  for line in f:
   try:out.append(json.loads(line))
   except json.JSONDecodeError:assert not f.read();break
 return out

def main():
 W.make_keys=cached_keys;retired=G/'interrupted_main_startup';retired.mkdir(exist_ok=False);prefix={}
 for name in ['packets.jsonl','rows.jsonl','sources.jsonl']:
  p=G/'main'/name;prefix[name]=complete_rows(p)
  if p.exists():p.rename(retired/name)
 save('INTERRUPTED_PREFIX.json',dict(status='RETAINED_NOT_POOLED',files={n:dict(complete_objects=len(v),canonical_hash=digest(v),raw_sha256=sha(retired/n) if (retired/n).exists() else None) for n,v in prefix.items()},value_changes=False))
 H.main();checks={}
 for name,previous in prefix.items():
  current=[]
  for q in rows(G/'main'/name):
   current.append(q)
   if len(current)==len(previous):break
  assert canon(current)==canon(previous),(name,len(previous));checks[name]=dict(objects=len(previous),hash=digest(current),identical=True)
 save('PREFIX_IDENTICAL_REPLAY.json',dict(files=checks,all_pass=True,fresh_draws=False,same_seeds_same_objects=True));clock('main_restart_prefix_identity_complete')

def audit():
 import checkpoint762
 checkpoint762.audit()
if __name__=='__main__':globals()[sys.argv[1]]()
