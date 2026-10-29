"""Rebuild frozen outputs in an owned directory without rewriting receipts."""
import json
from pathlib import Path
import census_257 as C
import pipeline_257 as P
C.verify_seal()
jobs,packets,scores=C.inputs()
rows=[P.make_row(packets[j['trial']],scores[j['trial']]) for j in jobs]
d=C.B/'reproduction';d.mkdir(exist_ok=True)
P.export(rows,d/'census.jsonl')
assert (d/'census.jsonl').read_bytes()==(C.B/'census.jsonl').read_bytes()
assert P.finalize(d/'census.jsonl',rows,d/'aggregate.json')=='PASS'
assert (d/'aggregate.json').read_bytes()==(C.B/'aggregate.json').read_bytes()
print(json.dumps({'status':'PASS','rows':len(rows),'census_and_aggregate':'byte-identical'}))
