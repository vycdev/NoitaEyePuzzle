import json,time
from pathlib import Path
from selector import hits
from direct import direct
P=Path(__file__).parent;t=time.monotonic();n=0
with open(P/'generated/main_packets.jsonl') as f:
 for line in f:
  z=json.loads(line)
  if z['group'] not in (16,17) or z['c'] not in (0,5):continue
  assert set(hits(z['S']))==direct(z['S']);n+=1
assert n==12
(P/'DIRECT.json').write_text(json.dumps({'selected_groups':[16,17],'c':[0,5],'mechanisms':['TC','O3','Q4'],'packets':n,'status':'PASS','seconds':time.monotonic()-t},indent=2)+'\n')
print('PASS direct maximal enumeration',n,flush=True)
