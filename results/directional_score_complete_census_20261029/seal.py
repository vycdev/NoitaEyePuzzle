import json,hashlib,datetime
from pathlib import Path
P=Path(__file__).resolve().parent; out=P/'generated/run1'; barrier=json.loads((P/'BARRIER.json').read_text())
for name,h in barrier['frozen_sha256'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==h
files=[]
for name in ('census.json','reader_input.json','validation.json'):
 p=out/name;b=p.read_bytes();files.append({'path':str(p.relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(P/'SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'barrier_sha256':hashlib.sha256((P/'BARRIER.json').read_bytes()).hexdigest()},indent=2)+'\n');print('Complete census sealed')
