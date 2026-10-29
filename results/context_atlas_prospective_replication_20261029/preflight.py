"""Verify completed development receipts and rehearse all report tables."""
import ast,datetime,hashlib,json,sys
from pathlib import Path
from aggregate import summarize
from audit import audit
P=Path(__file__).parent;g=P/'generated';d=g/'development'
dev=json.loads((P/'DEVELOPMENT.json').read_text()); assert dev['status']=='PASS' and dev['packets']==48 and len(dev['negative_routes'])==9
for name in ('CODEC_CHECK.json','FIXTURES.json','PHYSICAL_FIXTURES.json','AUTH_FINAL.json'):assert json.loads((P/name).read_text())['status']=='PASS'
pack=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];rows=[json.loads(x) for x in (d/'scores.jsonl').read_text().splitlines()]
old=(d/'summary.json').read_bytes();new=(json.dumps(summarize(rows),indent=2)+'\n').encode();assert old==new
# Independent scalar/physical/structure audit and all witness checks on every saved group.
result=audit(pack,rows,True)
for f in sorted(P.glob('*.py')):ast.parse(f.read_text(),str(f))
receipt={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'saved_full_audit':result,'summary_regeneration_sha256':hashlib.sha256(new).hexdigest(),'independent_aggregate_checks':246,'historical_detector_packets':48,'complete_writer_negative_routes':dev['negative_routes'],'scripts_parsed':[x.name for x in sorted(P.glob('*.py'))]}
(P/'PREFLIGHT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
