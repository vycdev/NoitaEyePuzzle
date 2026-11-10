"""Unscored development rerun; never overwrites the step1285 research receipts.

Requires an explicit unique TS1285_REFIT tag and new owner-directed invocation.
Timed numerical outputs may differ; historical results are never regraded.
"""
from ts1285_common import *
from concurrent.futures import ThreadPoolExecutor

def run(script,*args):
 subprocess.run([PY,'-B','scripts/'+script,*args],cwd=ROOT,check=True)
def main():
 assert REFIT,'Set TS1285_REFIT to a new unique development tag'
 assert not (R/'PINS.json').exists(),'REFIT_ALREADY_EXISTS'
 run('ts1285_setup.py');run('ts1285_run.py','stage0')
 if read(R/'STAGE0.json')['status']=='PASS':
  run('ts1285_stage1.py')
  if read(R/'STAGE1.json')['status']!='PASS':
   with ThreadPoolExecutor(max_workers=2) as pool:
    for future in [pool.submit(run,'ts1285_eager_case.py',str(m)) for m in (83,62)]:future.result()
   run('ts1285_stage1_finish.py')
 run('ts1285_audit.py')
 print('UNSCORED REFIT COMPLETE. No original result regraded; no later stage automatically authorized.',flush=True)
if __name__=='__main__':main()
