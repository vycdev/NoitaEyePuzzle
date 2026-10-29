import json,hashlib,datetime
from pathlib import Path
from redteam import write
P=Path(__file__).resolve().parent;b=json.loads((P/'COMPLETE_BARRIER.json').read_text())
for name,h in b['frozen_sha256'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==h
files=[]
for name in ('census.json','reader_input.json','validation.json','complete_census.json'):
 p=P/'generated/complete_run1'/name;raw=p.read_bytes();files.append({'path':str(p.relative_to(P)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
write(P/'COMPLETE_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'barrier_sha256':hashlib.sha256((P/'COMPLETE_BARRIER.json').read_bytes()).hexdigest(),'prior_historical_exposure':'historical numerical results were read in the earlier run; no blinding claim'});print('Complete census sealed')
