print('VALIDATE_DIALS763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from dials763 import *
clock('report_dials_validation_start',delivery=True);native();path=G/'report_dials/packets.jsonl';counts=collections.Counter();slow=collections.Counter();chars=0
if path.exists():
 stored={(r['trial'],r['id']):r for r in stream(G/'report_dials/rows.jsonl')}
 for q in stream(path):
  if q['id']=='R_6_3_BRANCH':
   k=dict(q['key']);k.pop('routing',None);src={f:q[f]for f in ('trial','index','w','language','book','pt','source_hash')};src['A']=len(k['read']);re=railpacket(src,k,q['stage']);assert re['S']==q['S'];chars+=1027
  else:chars+=physical(q)
  r=measured(q);old=stored[q['trial'],q['id']]
  assert all(canon(v)==canon(old[k])for k,v in r.items())
  key=q['id'],q['language']
  if slow[key]<8:
   assert canon(short(q['S']))==canon(short_slow(q['S']));sl=slow_rank(q['S']);assert all(r[k]==v for k,v in sl.items());slow[key]+=1
  counts[q['id']]+=1
 save('REPORT_DIAL_VALIDATION.json',dict(status='PASS',counts=dict(counts),physical_characters=chars,slow={str(k):v for k,v in slow.items()},all_measured_rows_match=True))
else:save('REPORT_DIAL_VALIDATION.json',dict(status='NOT_RUN'))
clock('report_dials_validation_complete',delivery=True)
