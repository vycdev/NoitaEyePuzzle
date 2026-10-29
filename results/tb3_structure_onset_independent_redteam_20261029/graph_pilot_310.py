import json,time,copy
from pathlib import Path
from rebuild_310 import scan,structure,physical,sufficient,direct
from certificates_310 import slow_scan,verify
D=Path(__file__).parent/'generated'; rows=[]; start=time.monotonic()
for q in map(json.loads,(D/'main_v2_packets.jsonl').open()):
 if q['id']!='TB3' or sum(r['language']==q['language'] for r in rows)>=4:continue
 t=time.monotonic(); H=scan(q['S']); graph=structure(q['S'],H); verify(q['S'],H,graph)
 slow=slow_scan(q['S']);fast=[(h['i'],h['j'],h['start'],h['end'],h['offset'],tuple(tuple(p) for p in h['arrows'])) for h in H]
 assert slow==fast
 x=sufficient(q['S']);assert direct(q['S'])==(x['b'],x['C6']);assert physical(q)==1027
 corrupt=copy.deepcopy(graph)
 if corrupt['closure_certificates']:
  corrupt['closure_certificates'][0][0]=99999
  try:verify(q['S'],H,corrupt)
  except (AssertionError,IndexError):pass
  else:raise AssertionError('invalid certificate accepted')
 rows.append(dict(id=[q['trial'],q['source_trial'],q['key_trial']],language=q['language'],seconds=time.monotonic()-t,passages=len(H),certificates=len(graph['closure_certificates'])))
 print('checked',len(rows),round(rows[-1]['seconds'],3),flush=True)
 if len(rows)==8:break
assert len(rows)==8 and len({tuple(r['id']) for r in rows})==8
result={'status':'PASS','eight':rows,'elapsed':time.monotonic()-start}
(D/'graph_pilot.json').write_text(json.dumps(result,indent=2)+'\n')
