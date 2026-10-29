import json,collections
from pathlib import Path

def finalize(path,cohorts,reps):
 seen=set();n=0
 with Path(path).open() as f:
  for line in f:
   row=json.loads(line);key=(row['mode'],row['cohort'],row['rep']);assert key not in seen;seen.add(key)
   assert row['mode'] in ('stratified_bootstrap','stratified_subset','unstratified_bootstrap') and row['cohort'] in cohorts and type(row['rep']) is int and 0<=row['rep']<reps
   assert len(row['indices'])==128 and isinstance(row['result']['v3'],bool) and isinstance(row['result']['v5'],bool);n+=1
 assert n==3*len(cohorts)*reps
 return {'records':n,'status':'PASS'}
if __name__=='__main__':
 import sys
 cohorts=set(r['cohort'] for r in map(json.loads,open('results/cohort_v5_stability_20261029/generated/rows.jsonl')))
 print(json.dumps(finalize(sys.argv[1],cohorts,int(sys.argv[2]))))
