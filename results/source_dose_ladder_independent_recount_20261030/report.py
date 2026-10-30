import collections, csv, datetime, hashlib, json, pathlib
import recount as R
x=json.loads((R.G/'numerical.json').read_text());comp=json.loads((R.O/'COMPARISON.json').read_text());rows=[json.loads(s) for s in (R.G/'original'/'projection.jsonl').open()];idx={(q['stage'],q['id'],q['trial']):q for q in rows}
trials=sorted({q['trial'] for q in rows if q['stage']=='pilot'});dev=sorted({q['trial'] for q in rows if q['stage']=='dose0'})
assert all(idx['dose'+str(i),'NAT',t]['S']==idx['dose0','NAT',t]['S'] for i in range(6) for t in dev)
assert all(idx['pilot',a,t]['S']==idx['pilot','NAT',t]['S'] for a in ('AIM','LATE','PLANT') for t in trials)
for name,header,records in [
 ('DOSE_TABLE.csv',['arm','round','dose','S2_median','E8_median','S2_ci','E8_ci','shared_joint','n'],[[a,i,c['dose'],c['S2'],c['E8'],c['S2_interval'],c['E8_interval'],c['joint'],c['n']] for a,cs in x['curves'].items() for i,c in enumerate(cs)]),
 ('PILOT_TABLE.csv',['arm','n','undefined_E8','S2_median','S2_ci','E8_median','E8_ci','shared_joint','events_1_4','risk_1_4','events_5_8','risk_5_8','H'],[[a,c['n'],c['undefined_E8'],c['S2']['median'],c['S2']['bootstrap95'],c['E8']['median'],c['E8']['bootstrap95'],c['joint_shared'],sum(c['first_return']['events'][:4]),sum(c['first_return']['risk'][:4]),sum(c['first_return']['events'][4:8]),sum(c['first_return']['risk'][4:8]),c['first_return']['H']] for a,c in x['cells']['pilot'].items()])]:
 with (R.O/name).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(records)
write=R.write
write(R.O/'RESULTS.json',{'selected':x['chosen'],'status':x['status'],'power':x['power'],'development_NAT':x['cells']['dose0']['NAT'],'development_REFRAIN':x['cells']['dose0']['REFRAIN'],'aliases':{'repeated_development_NAT':True,'pilot_AIM_LATE_PLANT_are_NAT':True},'records':len(rows),'groups':{'development':len(dev),'pilot':len(trials),'physics':2},'comparison_scalars':comp['scalar_comparisons'],'discrepancies':len(comp['discrepancies'])})
manifest=[]
for f in sorted(R.G.rglob('*')):
 if f.is_file():
  b=f.read_bytes();manifest.append({'path':str(f.relative_to(R.O)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
write(R.O/'GENERATED_MANIFEST.json',{'files':manifest,'file_count':len(manifest),'total_bytes':sum(y['bytes'] for y in manifest)})
print('NAT dev',x['cells']['dose0']['NAT']['S2']['median'],x['cells']['dose0']['NAT']['E8']['median'],'REFRAIN',x['cells']['dose0']['REFRAIN']['S2']['median'],x['cells']['dose0']['REFRAIN']['E8']['median'])
