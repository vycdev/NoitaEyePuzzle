"""Scientific seal: called only after complete disk scoring, report and span audit."""
import json,hashlib,datetime
from pathlib import Path
p=Path(__file__).resolve().parent;names=['FREEZE.json','TOY_ROWS.json','TOY_VALIDATION.json','generated/screen_jobs.json','generated/screen_packets.jsonl','generated/screen_scores.json','generated/screen_report.json','generated/screen_rendered.json','generated/screen_span_audit.json']
files=[]
for n in names:
 b=(p/n).read_bytes();files.append({'path':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(p/'SCIENTIFIC_SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'scope':'frozen toy rows and full fresh tables, witnesses and report before historical measurement code, outcomes or packets'},indent=2)+'\n')
