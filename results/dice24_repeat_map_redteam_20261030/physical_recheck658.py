import json
import redteam as r
r.check('physical_recheck_before')
allpackets=r.lines(r.SRC/'generated/main.jsonl');by={(q['trial'],q['id']):q for q in allpackets}; counts={}
for tag in ('pilot_regen','validation_regen'):
 packets=r.lines(r.G/tag/'packets.jsonl');originals=nulls=0
 for q in packets:
  assert q==by[q['trial'],q['id']]
  if q['control']:r.nullcheck(q,by[q['trial'],q['parent_id']]);nulls+=1
  else:r.physical(q);originals+=1
 counts[tag]={'originals_forward_inverse':originals,'nulls_independent_constraints':nulls}
r.save(r.P/'PHYSICAL_RECHECK.json',counts);r.check('physical_recheck_after')
