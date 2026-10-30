"""Close the independent measurements and aggregates before any reference read."""
import datetime,hashlib,json
from pathlib import Path
r=Path(__file__).resolve().parent
report=json.loads((r/'generated/main_vectors.report.json').read_text())
audit=json.loads((r/'MAIN_OMISSION_AUDIT.json').read_text())
assert report['status']=='SUCCESS' and report['packets']==512 and report['views']==5120 and report['rebuild']=='verified'
assert audit['status']=='PASS' and audit['views']==5120
paths=['DEFINITION_FREEZE.json','IMPLEMENTATION_SEAL.json','PILOT_325.json','MAIN_JOBS.json','MAIN_OMISSION_AUDIT.json','generated/main_ciphertext.jsonl','generated/main_vectors.jsonl','generated/main_vectors.report.json','generated/main_aggregate.json','generated/main_induced.jsonl']
files=[]
for path in paths:
    p=r/path;data=p.read_bytes();files.append({'path':path,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
manifest={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'vectors':5120,'renamed_vectors':5120,'features':189,'physically_replayed_packets':512,'rebuild':'all rows re-extracted and compared after reload','omission_audit':audit['status'],'producer_code_opened':False,'files':files}
dst=r/'MEASUREMENT_SEAL.json'
with dst.open('x') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps(manifest,indent=2))
