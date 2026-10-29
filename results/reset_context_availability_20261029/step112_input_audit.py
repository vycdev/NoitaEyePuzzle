#!/usr/bin/env python3
"""Authenticate and inspect only the four explicitly allowed synthetic packet schemas."""
import hashlib, json, pathlib, time, datetime
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
out=pathlib.Path('results/reset_context_availability_20261029')
start=time.monotonic()
items=[]
for group,names in [('finite_m_redteam_20261029',['main_m8.jsonl','main_m16.jsonl']),('b_s2_source_sweep_20261029',['main_m8_B_packets.jsonl','main_m16_B_packets.jsonl'])]:
 base=root/'results'/group; manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text())
 for name in names:
  path=base/'generated'/name
  matches=[v for v in manifest['files'] if pathlib.Path(v['path']).name==name]
  assert len(matches)==1
  raw=path.read_bytes(); pin=matches[0]; digest=hashlib.sha256(raw).hexdigest()
  assert len(raw)==pin['bytes'] and digest==pin['sha256']
  counts={}; total=0
  for line in raw.splitlines():
   p=json.loads(line); total+=1
   for k in ('S','plaintext','key'):
    counts[k]=counts.get(k,0)+int(k in p)
  items.append(dict(path=str(path),bytes=len(raw),sha256=digest,records=total,field_presence=counts))
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'audit_seconds':time.monotonic()-start,'files':items,'status':'INCOMPLETE: arm B lacks plaintext and key fields','new_controls':'NOT_RUN','natural_screen':'NOT_RUN'}
(out/'INPUT_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
