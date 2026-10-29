"""Create compact output seals after verifying fixed core and informed audits."""
import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
for f in ['FORMAL_CODE.sha256','RESPONSE_CODE.sha256','DIGEST_CODE.sha256','REPRODUCE_CODE.sha256']:
 for line in (p/f).read_text().splitlines():
  digest,path=line.split(None,1); q=Path(path.strip()); assert hashlib.sha256(q.read_bytes()).hexdigest()==digest
files=['CAPABILITY_188.json','PILOT_188.json','REDTEAM_188.json','RESPONSE_AUDIT_188.json','DIGEST_AUDIT_188.json','CLOCK.jsonl','GENERATED_MANIFEST.json','independent.py','runner.py','regenerate.cjs','response_audit.py','digest_audit.py','reproduce.py','finalize.py']
seals=[]
for name in files:
 b=(p/name).read_bytes();seals.append({'path':name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(p/'OUTPUT_SEALS.json').write_text(json.dumps({'files':seals},indent=2)+'\n')
print('output seals:',len(seals))
