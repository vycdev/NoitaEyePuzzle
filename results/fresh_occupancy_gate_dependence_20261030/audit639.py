import json,time
import run639 as R
from slow639 import recount
R.M.clock('additional_audit_before');q=R.rows(R.G/'main/packets.jsonl');rr={(r['trial'],r['id']):r for r in R.rows(R.G/'main/rows.jsonl')};start=time.monotonic()
for x in q:
 k=x['key'];n=len(k['deck'])
 for tape,action in zip(k['tapes'],k['actions']):
  perm=list(range(n))
  for a,b in tape:perm[a],perm[b]=perm[b],perm[a]
  assert action==[k['S'][i] for i in perm]
reg=R.rows(R.G/'main_regenerated/packets.jsonl')
for x in reg:
 z=recount(x['S'],x['H']);r=rr[x['trial'],x['id']]
 for name,v in z.items():
  if name in ('E8','S2'):continue
  assert v==r[name],(x['trial'],x['id'],name,v,r[name])
R.save('ADDITIONAL_AUDIT.json',dict(status='PASS',physical_action_constructions=len(q),independent_stack_graph_recounts=len(reg),seconds=time.monotonic()-start));R.M.clock('additional_audit_checkpoint')
