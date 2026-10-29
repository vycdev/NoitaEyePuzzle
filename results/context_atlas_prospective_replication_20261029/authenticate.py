"""Authenticate 225's recorded lazy closure before any factory import."""
import datetime,hashlib,json
from pathlib import Path
P=Path(__file__).parent
old=Path('results/context_atlas_fresh_redteam_20261029')
seal=json.loads((old/'SEAL.json').read_text())
checks=[]
for x in seal['files']:
 p=old/x['path']; raw=p.read_bytes(); checks.append({'path':str(p),'ok':len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256']})
for x in seal['source_closure']['reads']:
 p=Path(x['path']);
 try:raw=p.read_bytes();ok=len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256']
 except OSError:ok=False
 checks.append({'path':str(p),'ok':ok})
fail=[x for x in checks if not x['ok']]
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not fail else 'FAIL','checked':len(checks),'failures':fail,'root':'/Users/vycdev/code/NoitaEyePuzzle','note':'Historical 225 recorded closure; no 258 factory was imported or lazy closure observed.'}
(P/'AUTHENTICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt));assert not fail
