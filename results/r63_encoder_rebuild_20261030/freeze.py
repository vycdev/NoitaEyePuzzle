import datetime,hashlib,json,pathlib
p=pathlib.Path(__file__).resolve().parent

def balanced(start,n):
 groups=[[],[]];t=start
 while min(map(len,groups))<n//2:
  k=int(t%9>=3)
  if len(groups[k])<n//2:groups[k].append(t)
  t+=1
 return [x for pair in zip(*groups) for x in pair]
q={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'DRAFT_ONLY_NOT_AUTHORIZATION_TO_GENERATE','arms':['R_6_3','K0'],'pilot':balanced(663000000,16),'main':balanced(663100000,128),'source_namespace':663000000,'reference_identifiers':[[6,7,67,70,34],[7,8,33,32,33],[7,8,67,65,33],[1,2,28,33,28],[6,8,67,68,30]],'reference_provenance':'results/action_strength_dose_v2_20261030/reused611/vendor/results/marathon31_delayed_commit_20261030/counters.py AE','note':'Rehearsal controls preceded this draft; no pilot/main blocks generated. Complete and seal full protocol, counters, runner and pre-pilot controls before any generation.'}
(p/'DRAFT_COHORT.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
