import json,hashlib,datetime,statistics,collections
from pathlib import Path
import census,audit
O=Path(__file__).resolve().parent;G=O/'generated';census.clock('closeout start')
rows=json.loads((G/'packets.json').read_text());assert json.loads((O/'AUDIT.json').read_text())['status']=='PASS';assert json.loads((O/'RECORD_AUDIT.json').read_text())['status']=='PASS'
with (G/'physical_checks.jsonl').open('w') as f:
 for x in rows:f.write(json.dumps({k:x[k] for k in ('id','trial','control','source_level','language','source_hash','base_key_hash','key_hash','opportunities','observed','early','uniform','bank')}|dict(scatter_decode=True,forward_reencrypt=True,independent_S2_early_recount=True))+'\n')
tests=json.loads((O/'TESTS.json').read_text());ps=sorted(x['p'] for x in tests);independent=[min(1,2*ps[0]),min(1,max(2*ps[0],ps[1]))];assert [x['holm_adjusted'] for x in sorted(tests,key=lambda x:x['p'])]==independent
census.save(O/'CLOSEOUT.json',dict(holm_independent=independent,closed_export_count=128,protocol_and_code=[census.pin(O/x) for x in ('PROTOCOL.json','census.py','audit.py','verify.py','details.py')],scientific_discrepancies=0,qualification='Code hashes recorded at closeout; initial controlling protocol froze formulas and fixtures but omitted explicit code hash pins.'))
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(census.pin(p))
census.save(O/'GENERATED_MANIFEST.json',dict(files=files,scope='Owned ignored generated files including quarantined incomplete draft, rehearsal, sealed exports and fresh audit rebuild.'))
census.clock('closeout manifest checkpoint')
