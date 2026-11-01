import sys;print('811_CHILD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import datetime,hashlib,json,signal
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
files=['PROTOCOL.md','observer811.py','checker811.py','report811.py','run811.py','runtime811.py','interrupt811.py','boot754.py','seal811.py']
rows=[]
for name in files:
    b=(D/name).read_bytes();rows.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
seal=D/'FREEZE.json';assert not seal.exists(),'Never overwrite a prior freeze'
seal.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage='before_preflight',files=rows,selected_screens=['S1','S2'],ideas=12,scoped_new=8,seed_s1=81143001,seed_s2=81143002),sort_keys=True,indent=2)+'\n')
print('811_PROTOCOL_AND_CODE_FROZEN',flush=True)
