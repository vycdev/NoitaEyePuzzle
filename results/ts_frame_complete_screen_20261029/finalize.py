"""Delivery and hash branches, exercised on saved-only rehearsals before any freeze."""
import json,hashlib,datetime
from pathlib import Path
from analysis import safe
HERE=Path(__file__).resolve().parent

def pin(p):
    p=Path(p);data=p.read_bytes()
    return dict(path=str(p),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def write(p,value):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    text=json.dumps(safe(value),indent=2,allow_nan=False)+'\n'
    p.write_text(text);assert json.loads(p.read_text())==safe(value)
    receipt=pin(p);assert receipt==pin(p)
    return receipt

def disposition(preparation,capability,pilot=None,main=None):
    if preparation!='PASS':return 'INCOMPLETE_PREPARATION'
    if not capability.get('pass'):return 'INCOMPLETE_CAPABILITY'
    if pilot is None:return 'READY_NOT_RUN'
    if not pilot['advancing']:return 'PILOT_STOP'
    if main is None:return 'MAIN_NOT_RUN'
    return 'FINITE_SCREEN_COMPLETE'

def finalize(destination,preparation,capability,pilot=None,main=None,uncertainty=None,validation=None,rehearsal=False):
    destination=Path(destination)
    status=disposition(preparation,capability,pilot,main)
    receipt=dict(status=status,rehearsal=rehearsal,preparation=preparation,capability=capability,pilot=pilot or {'status':'NOT_RUN','advancing':None},main=main or {'status':'NOT_RUN','arms':None,'cells':None},uncertainty=uncertainty or {'status':'NOT_RUN','comparisons':None},validation=validation or {'status':'NOT_RUN'},utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),readable_eye_text=False,gate_credit=0)
    write(destination,receipt)
    return receipt

def manifest():
    files=[pin(p) for p in sorted((HERE/'generated').rglob('*')) if p.is_file()]
    return write(HERE/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),regenerate='See REPRODUCE.md; generated files are ignored.'))
