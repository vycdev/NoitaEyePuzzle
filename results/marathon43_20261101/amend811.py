import sys;print('811_CHILD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import datetime,hashlib,json,signal
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
rows=[]
for name in ['run811v2.py','amend811.py']:
    b=(D/name).read_bytes();rows.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
p=D/'CONTROLS_REVISION.json';assert not p.exists()
p.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_pilot=True,reason='Repair control-fixture alias isolation; complete already-declared cap-as-exact reporting control; scope compound null integrity control honestly. No science domain, mechanism or inference changes.',initial_attempt='generated/logs/preflight-0.log',files=rows),sort_keys=True,indent=2)+'\n')
print('811_CONTROL_REPAIR_FROZEN',flush=True)
