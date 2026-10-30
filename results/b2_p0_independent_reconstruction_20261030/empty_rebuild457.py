"""Re-export and recalculate in a new empty task-local directory."""
import json,time,datetime
from pathlib import Path
from export457 import export,model
from rebuild457 import rebuild
from pipeline457 import sha
root=Path(__file__).resolve().parent/'generated';dest=root/'empty_rebuild'
if dest.exists() and any(dest.iterdir()):raise RuntimeError('rebuild directory must be empty')
dest.mkdir(exist_ok=True)
tags=list(range(448000000,448000008))+[436100000,436100001];start=time.monotonic()
e=export(tags);m=model();(dest/'export.json').write_text(json.dumps(e,separators=(',',':'))+'\n');(dest/'model.json').write_text(json.dumps(m,separators=(',',':'))+'\n')
v=rebuild(e,m); original=json.loads((root/'scores.json').read_text());assert sha(v)==sha(original)
(dest/'scores.json').write_text(json.dumps(v,separators=(',',':'))+'\n')
receipt={'status':'PASS','input_sha256':sha(e),'model_sha256':sha(m),'score_sha256':sha(v),'seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
