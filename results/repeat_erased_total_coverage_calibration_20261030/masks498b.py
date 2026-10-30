import json
from study498b import *
for name in ['calibration','pilot','main']:
 with (G/name/'masks.jsonl').open('w') as f:
  for line in (G/name/'packets.jsonl').open():
   p=json.loads(line);total,_=oracle(p['pt']);protected,_=oracle(p['erased']);plant=[set() for s in p['pt']]
   for e in p['events']:plant[e['body']].update(range(e['at'],e['at']+e['length']))
   inc=[total[i]-protected[i]-plant[i] for i in range(9)];det,_,_=intervals(p['pt'],p['H'])
   serial=lambda x:[sorted(v) for v in x]
   f.write(json.dumps(dict(trial=p['trial'],total=serial(total),protected_before_plant=serial(protected),planted=serial(plant),incidental=serial(inc),detector=serial(det)),separators=(',',':'))+'\n')
