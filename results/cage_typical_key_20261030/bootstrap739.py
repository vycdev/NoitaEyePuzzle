"""Authenticate and copy only the named historical code/public book closure."""
from pathlib import Path
import json,hashlib,shutil,datetime
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';old=ROOT/'results/marathon35_20261030'
auth=json.loads((old/'AUTHENTICATION.json').read_text());receipts=[]
for p in sorted((D/'reused611').rglob('*')):
 if p.is_file():
  src=old/p.relative_to(D);assert p.read_bytes()==src.read_bytes();receipts.append({'source':str(src.relative_to(ROOT)),'copy':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
for z in auth['public']:
 rel=Path(z['path']).relative_to(Path('results/marathon35_20261030/generated/public'))
 candidates=[ROOT/z['path'],ROOT/rel]+[Path('/Users/vycdev/code')/('NoitaEyePuzzle' if k==1 else f'NoitaEyePuzzle-lane{k}')/rel for k in range(1,16) if k!=2]
 candidates +=[Path('/Users/vycdev/code/NoitaEyePuzzle')/'results/marathon35_20261030/generated/public'/rel]
 p=next((p for p in candidates if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==z['sha256']),None)
 if p is None:raise FileNotFoundError(str(rel))
 dst=G/'public'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);receipts.append({'source':str(p),'copy':str(dst.relative_to(ROOT)),'sha256':z['sha256'],'bytes':z['bytes']})
(D/'AUTHENTICATION.json').write_text(json.dumps({'status':'PASS','files':receipts,'original_pin':'results/marathon35_20261030/AUTHENTICATION.json','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'missing_first_attempt':'710 ignored public folder absent; searched exact public corpus paths only across lanes; no source change'},sort_keys=True,indent=2)+'\n')
print('authenticated',len(receipts))
