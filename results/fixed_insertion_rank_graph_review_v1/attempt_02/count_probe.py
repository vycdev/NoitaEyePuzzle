import json
from pathlib import Path
c=json.loads((Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')/'controls.json').read_text(encoding='utf-8-sig'))
for x in c[:3]+c[6:7]:
 count=0; repeat=[]; pivots=0
 for cb in x['ciphertext_bodies']:
  seen={cb[0]}
  for t,z in enumerate(cb[1:],1):
   if z in seen: count+=1; repeat.append((z,t))
   seen.add(z)
 print(x['seed'],count,x['eligible_event_count'],len(x['vertices']))
