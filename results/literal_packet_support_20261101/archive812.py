"""Preserve attempt 1 before serialization-only repair; no science evaluation."""
import signal,faulthandler,json,shutil
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable();print('ENTRY812 archive',flush=True)
D=Path(__file__).resolve().parent;dest=D/'attempt1';dest.mkdir()
seal=json.loads((D/'INDEPENDENT_SEAL.json').read_text())
for name in set(seal['sha256'])|{'INDEPENDENT_SEAL.json','seal812.py','PREFLIGHT.json','PILOT.json','RESULT.json','RESULT.txt','RUNTIME.jsonl','CHECKPOINTS.jsonl'}:
    if (D/name).exists():shutil.copyfile(D/name,dest/name)
bulk=D/'generated/attempt1';bulk.mkdir()
for name in ('full_A.jsonl','full_B.jsonl','rebuild_empty'):
    if (D/'generated'/name).exists():shutil.move(str(D/'generated'/name),str(bulk/name))
for name in ('PREFLIGHT.json','PILOT.json','RESULT.json','RESULT.txt'):(D/name).unlink()
(D/'ATTEMPTS.json').write_text(json.dumps({'attempts':[{
  'attempt':1,'status':'FAILED_CONTROL','failure':'independent rebuild JSON pretty byte ordering; semantic JSON and rendered bytes matched first',
  'recorded_utc':datetime.now(timezone.utc).isoformat(),
  'repair':'rebuild uses sorted JSON keys to match the contract renderer; no packet/domain/member/control changes',
  'prior_controls_credit':'retained as historical attempt1 only; entire unchanged suite will be rerun after reseal',
  'archive':'attempt1/','bulk_archive':'generated/attempt1/'}]},indent=2)+'\n')
print('Attempt 1, including failed runtime and sealed implementations, preserved.',flush=True)
