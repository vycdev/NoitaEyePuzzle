import json,hashlib,subprocess,sys
from pathlib import Path
import run584 as m
m.clock('independent source regeneration and pin audit start')
P=m.P;G=m.G; old=json.loads((G/'main_jobs.json').read_text()); regenerated=m.jobs(m.books(),128,584100000);assert m.canon(old)==m.canon(regenerated)
chosen=[];seen=set()
for j in regenerated:
 if j['book'] not in seen:chosen.append(j);seen.add(j['book'])
for j in regenerated:
 if len(chosen)==16:break
 if j not in chosen:chosen.append(j)
(G/'source_replay').mkdir();raw=m.generate(chosen,'source_replay/replay');orig={x['seed']:x for x in (json.loads(l) for l in (G/'main_raw.jsonl').read_text().splitlines())};assert m.canon(raw)==m.canon([orig[x['seed']] for x in raw]);assert m.canon([m.row(x) for x in raw])==m.canon([m.row(orig[x['seed']]) for x in raw])
pins=json.loads((G/'PINS.json').read_text())['pins'];root=G/'factory';checked=[];missing=[];mismatch=[]
for path,h in pins.items():
 p=root/path
 if p.exists():
  actual=hashlib.sha256(p.read_bytes()).hexdigest();checked.append(path)
  if actual!=h:mismatch.append(path)
 else:missing.append(path)
assert not mismatch
m.save(P/'AUDIT.json',{'regenerated_all_256_source_jobs_equal':True,'regenerated_16_all_nine_books':True,'packet_masks_events_equal':True,'factory_pins_verified':checked,'pins_not_in_factory':missing,'mismatched':mismatch,'note':'Books are independently verified against SOURCES.json; step 576 generated job and generator pins are not factory files.'})
m.clock('source regeneration and pin audit complete')
