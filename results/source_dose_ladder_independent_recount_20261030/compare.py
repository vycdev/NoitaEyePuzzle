#!/Users/vycdev/eyeloop/venv/bin/python
"""Compare only after own numerical seal; do not import or execute historical code."""
import json, math, pathlib
import recount as R
assert (R.O/'NUMERICAL_SEAL.json').exists()
ours=json.loads((R.G/'numerical.json').read_text()); discrepancies=[]; comparisons=0

def cmp(path,a,b):
 global comparisons
 comparisons+=1
 if isinstance(a,(float,int)) and not isinstance(a,bool) and isinstance(b,(float,int)) and not isinstance(b,bool):
  if abs(a-b)>1e-9:discrepancies.append([path,a,b])
 elif isinstance(a,dict) and isinstance(b,dict):
  if set(a)!=set(b):discrepancies.append([path,'keys',sorted(set(a)^set(b))])
  for k in a.keys() & b.keys():cmp(path+'.'+str(k),a[k],b[k])
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):discrepancies.append([path,'length',len(a),len(b)])
  for i,(x,y) in enumerate(zip(a,b)):cmp(path+'['+str(i)+']',x,y)
 elif a!=b:discrepancies.append([path,a,b])
rows=[json.loads(x) for x in (R.G/'original'/'projection.jsonl').open()]; measured=R.tally(rows)
by={(x['stage'],x['id'],x['trial']):x for x in measured}
for stage in R.STAGES:
 for line in (R.P/'generated'/stage/'scores.jsonl').open():
  s=json.loads(line);x=by[(stage,s['id'],s['trial'])]
  for k in ('S2','E8','lag_counts','opportunities'):cmp(stage+'/'+s['id']+'/'+str(s['trial'])+'/'+k,x[k],s[k])
  cmp(stage+'/'+s['id']+'/'+str(s['trial'])+'/first_returns',{'events':x['events'],'risk':x['risk']},s['first_returns'])
 tables=json.loads((R.P/'generated'/stage/'tables.json').read_text())
 for arm,c in ours['cells'][stage].items():
  saved=tables['cells'][arm]
  for k in ('S2','E8','lag_counts','opportunities'):cmp(stage+'/'+arm+'/'+k,c[k],saved[k])
  for k in ('events','risk','hazard_1_4','hazard_5_8','H'):cmp(stage+'/'+arm+'/first_return/'+k,c['first_return'][k],saved['first_return'][k])
  cmp(stage+'/'+arm+'/joint',c['joint_shared'],saved['joint'])
for filename,key in [('DOSE_CURVES.json','curves')]:cmp(filename,ours[key],json.loads((R.P/filename).read_text()))
selection=json.loads((R.P/'DOSE_SELECTION.json').read_text());cmp('selection.chosen',ours['chosen'],selection['chosen']);cmp('selection.status',ours['status'],selection['status'])
power=json.loads((R.P/'POWER.json').read_text())
for key in ('verdict','checks','physical_plant','measurement_shifts','pilot_S2','projected32_halfwidth','main_authorized'):cmp('power.'+key,ours['power'][key],power[key])
final=json.loads((R.P/'PILOT_FINALIZED.json').read_text());cmp('pilot_finalized.verdict',ours['power']['verdict'],final['verdict'])
verdict=json.loads((R.P/'VERDICT.json').read_text())
R.write(R.O/'COMPARISON.json',{'scalar_comparisons':comparisons,'discrepancies':discrepancies,'historical_verdict_object':verdict,'scope':'recurrent and first-event arrays, S2/E8 summary, shared joint counts, dose curves/selection and pilot power; no independent graph certification'})
print('comparisons',comparisons,'discrepancies',len(discrepancies));print(discrepancies[:8])
