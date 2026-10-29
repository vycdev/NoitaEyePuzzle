import json,math
from pathlib import Path
from aggregate import aggregate
p=Path(__file__).resolve().parent;r=[json.loads(x) for x in (p/'generated/independent_rows.jsonl').open()];a=aggregate(r);h=json.loads((p/'generated/reconstructed_pilot.json').read_text());n=0
for arm in ('SG4','TB3'):
 for lang in (None,'en','fi'):
  x=a['arms'][arm] if lang is None else a['arms'][arm]['per_language'][lang];y=h['cells'][arm] if lang is None else h['cells'][arm]['per_language'][lang]
  assert x['n']==y['n'] and x['doubles']==y['card']['doubles'] and x['card_v3']==y['card_v3'] and x['cohort_v5']==y['provisional_cohort_v5'] and x['onset']==y['counts']['onset_corner'];n+=5
  for k in ('S2','E8','C6'):
   for f in ('central95','median','inside'):assert x[k][f]==y[k][f];n+=1
  for k in x['marginals']:
   for f in ('central95','median','inside'):assert x['marginals'][k][f]==y['marginals155'][k][f];n+=1
  for k in x['scalars']:
   assert x['scalars'][k]['central95']==y['card']['scalars'][k]['central95'] and x['scalars'][k]['lower_middle']==y['card']['scalars'][k]['median'] and x['scalars'][k]['inside']==y['card']['scalars'][k]['pass'];n+=3
  for k in x['floors']:
   assert x['floors'][k]['hits']==y['card']['structure'][k]['hits'][0] and x['floors'][k]['pass_floor']==y['card']['structure'][k]['pass'];n+=2
assert a['pass_binding']==h['pass_binding'];assert list(a['criteria'].values())==list(h['binding']['criteria'].values());n+=12
for k in ('positive','negative','ties','mean_difference','p'):assert math.isclose(a['paired'][k],h['paired_test'][k],abs_tol=1e-12);n+=1
assert a['variance']==h['paired_variance']['sample_variance'];n+=2
print(json.dumps({'status':'PASS','crosschecked_decision_and_summary_fields':n,'reader':'aggregate.py','strata':6}))
