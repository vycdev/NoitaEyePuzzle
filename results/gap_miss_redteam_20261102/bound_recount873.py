print('STEP873 BOUND PACKET RECOUNT',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from independent873 import recount_all,decode
from study873 import jsonlines
clock('bound_packet_recount_before');rows=[];checked=[];corners=0
for i,p in enumerate(jsonlines(G/'bound/packets.jsonl')):
 m=metrics(p['ct']);r=p['row'];assert 2*m['gaps'][0]+m['gaps'][1]==r['W']
 corner=m['CMm5'];corners+=corner
 if r['key']<4 or corner:
  # First four keys x four packets =16, eight per alphabet.
  z=recount_all(p['ct']);assert decode(p['ct'],p['key'])==p['source']['pt']
  for k in z:
   if k=='windows':assert sorted(z[k])==sorted(m[k])
   else:assert json.loads(canon(z[k]))==json.loads(canon(m[k])),(i,k)
  checked.append(dict(key=r['key'],packet=r['packet'],A=r['A'],corner=corner))
 rows.append(dict(key=r['key'],packet=r['packet'],A=r['A'],CMm5=corner,LATE5=m['LATE5'],gaps=m['gaps']))
write(G/'bound/descriptive_rows.json',rows)
write(D/'BOUND_RECOUNT.json',dict(packets=len(rows),n_recounted=len(checked),minimum_balanced=16,corners=corners,all_corners=True,all_source_W_agree=True,checked=checked));clock('bound_packet_recount_complete',n=len(checked),corners=corners)
