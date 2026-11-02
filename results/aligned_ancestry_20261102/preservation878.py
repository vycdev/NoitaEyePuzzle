"""Closeout-only exact allowlist pin verification; no new experiment."""
from common878 import *

clock('preservation_before')
pins=read(D/'REUSE.json')['inputs']
for pin in pins:
 p=Path(pin['path'])
 assert p.stat().st_size==pin['bytes'] and sha(p)==pin['sha256'],str(p)
write(D/'PRESERVATION.json',dict(status='PASS',input_pins=len(pins),all_reused_inputs_unchanged=True,paths=[x['path']for x in pins],scope='Exact REUSE allowlist only; four permitted metadata receipts, public source and reused875 code/libraries.'))
checkpoint('preservation_complete',input_pins=len(pins))
