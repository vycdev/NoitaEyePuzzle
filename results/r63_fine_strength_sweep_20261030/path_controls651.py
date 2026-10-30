import json,pathlib,copy
from reducers651 import measure
from report651 import report,ARMS
D=pathlib.Path(__file__).resolve().parent
fixtures=json.loads((D/'generated/discovery_fixtures.json').read_text()); checks=[]
for p in fixtures:
 q={'S':p['S'],'H':p['H'],'id':'fixture','trial':0,'language':'en','book':'fixture'};r=measure(q);assert r['triangle_agreements']==p['n']
 rows=[]
 for t in range(2):
  for a in ARMS:
   x=copy.deepcopy(r);x.update(trial=t,id=a,language=('en' if t==0 else 'fi'));rows.append(x)
 z=report(rows,2,10000);assert z['arms']['all']['R_6_3']['floor_hits']['triangle_agreements']==(2 if p['n']==25 else 0);checks.append(p['n'])
# Corrupted arrow-map conflict and forced cap use the same reducer and table.
p=fixtures[1];h=copy.deepcopy(p['H']);h[0]['arrows'][0][1],h[0]['arrows'][1][1]=h[0]['arrows'][1][1],h[0]['arrows'][0][1]
for mode, H, cap in [('conflict',h,20000000),('UNKNOWN',p['H'],0)]:
 q={'S':p['S'],'H':H,'id':'x','trial':0,'language':'en','book':'fixture'};r=measure(q,cap);assert not r['hits']['triangle_agreements' if mode=='conflict' else 'closures'];rows=[]
 for t in range(2):
  for a in ARMS:
   x=copy.deepcopy(r);x.update(trial=t,id=a,language='en' if t==0 else 'fi');rows.append(x)
 z=report(rows,2);assert z['arms']['all']['R_6_3']['floor_hits']['triangle_agreements' if mode=='conflict' else 'closures']==0;checks.append(mode)
(D/'PATH_CONTROLS.json').write_text(json.dumps({'status':'PASS','checks':checks,'discovery':'24/25 through independent and canonical detectors; conflict is deliberately corrupted discovered arrow','consumer':'actual reducer, serialized result and 10000-resample reporting'},indent=2)+'\n')
