print('785_SEQUENTIAL_CONTROLLER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from schedule785 import *
print('785_CONTROLLER_READY',flush=True)
phase=sys.argv[1];clock('sequential_'+phase+'_before');end=read('START.json')['epoch']+14400-2400;st=ledger(D/'CONTROL_LEDGER.json');jobs=[]
assert phase in ['census','report']
for r in read('COHORT.json'):
 if not r['fresh']:continue
 if phase=='census' and r['cell'] in PRIMARY:
  j=job(r,'sampler','census');j.update(args=[r['tag'],'census',5000,785850000+r['tag'],j['stem']]);jobs.append(j)
 if phase=='report' and r['cell'] not in PRIMARY:
  for m in METHODS:jobs.append(job(r,m,'report'))
rows=[];receipt='CENSUS_UNGRADED.json' if phase=='census' else 'REPORT_ROWS.json'
for j in jobs:
 rows+=run_jobs([j],'generated/sequential_last_job.json',end);save(receipt,rows)
clock('sequential_'+phase+'_checkpoint')
