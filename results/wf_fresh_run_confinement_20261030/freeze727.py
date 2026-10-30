"""Freeze all prospective code/protocol/controls and retained dependency bytes."""
from runtime727 import *
clock('freeze_before')
assert json.loads((D/'CONTROLS.json').read_text())['status']=='PASS'
assert json.loads((D/'INSTRUMENTS.json').read_text())['status']=='PASS'
files=[]
for p in sorted(D.iterdir()):
 if p.is_file() and ((p.suffix in ('.py','.cjs') and p.name!='deliver727.py') or p.name in ('PROTOCOL.json','ALLOCATION.json','AUTHENTICATION.json','CHECKLIST.md','FACTORY_CLOSURE.json','CONTROLS.json','INSTRUMENTS.json','INSTRUMENT_DEFINITIONS.json','HARNESS_FIXES.json','CONSUMER_WIRING_RESTART.json','BOOK_IDENTITY_RESTART.json','COMMIT_AUTHENTICATION.json','ENVIRONMENT.json','DEPENDENCIES.json','DEPENDENCY_REPLAY.json')):
  b=p.read_bytes();files.append(dict(path=p.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
for p in sorted((G/'closure').rglob('*')):
 if p.is_file():
  b=p.read_bytes();files.append(dict(path=str(p.relative_to(D)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
save(D/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='FROZEN_BEFORE_PILOT',files=files,scope='Main/pilot source, key, null, consumers, allocation, control checklist and successful controls sealed together. No pilot/main generated.'))
clock('freeze_checkpoint')
