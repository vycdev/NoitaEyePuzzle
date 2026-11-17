"""Deterministic two-worker filesystem interleaving, without numerical work."""
import sys
sys.dont_write_bytecode=True
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from gr1372_prepare import *
import pc1372_job as job
base=G/'racecheck';base.mkdir(parents=True,exist_ok=True)
job.ROOT=base;job.B=base/'results/portfolio_cont_1372/generated'
for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
 p=base/'generated/pf1360'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('TEST_ONLY_'+name)
barrier=threading.Barrier(2);original=Path.symlink_to;attempts=[];collisions=[]
def simultaneous(self,target,*args,**kw):
 if self.name=='search':
  attempts.append(str(self));barrier.wait(timeout=5)
 try:return original(self,target,*args,**kw)
 except FileExistsError:
  collisions.append(self.name);raise
with patch.object(Path,'symlink_to',simultaneous):
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures=[pool.submit(job.runtime_links) for _ in range(2)]
  results=[str(f.result(timeout=10)) for f in futures]
assert len(attempts)==2 and 'search' in collisions
for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
 assert (job.B/'runtime'/name).resolve()==(base/'generated/pf1360'/name).resolve()
write(P/'RACE_CHECK.json',dict(utc=utc(),status='PASS',concurrent_workers=2,numerical_workers=0,forced_search_collision=True,search_link_attempts=len(attempts),caught_collisions=collisions,all_targets_exact=True,solver_calls=0,active_job_modified=False))
print('PASS forced simultaneous link creation;both workers retain exact target')
