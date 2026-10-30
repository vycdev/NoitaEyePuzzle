import os, json, hashlib, shutil
from pathlib import Path
O=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
D=SRC/'results/marathon24_structured_key_late_returns_20261030'
G=O/'generated'; R=G/'shadow'; W=R/'results/marathon24_structured_key_late_returns_20261030'
G.mkdir(exist_ok=True); W.mkdir(parents=True,exist_ok=True)
closure=json.loads((D/'INPUT_CLOSURE.json').read_text()); core=json.loads((D/'CORE_SEAL.json').read_text()); sampler=json.loads((D/'SAMPLER_SEAL.json').read_text())
for x in closure['files']+core['pins']+sampler['pins'][:1]:
 p=Path(x['path']); assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],p
for x in closure['files']:
 p=Path(x['path'])
 if str(p).startswith(str(SRC)+'/'):
  dest=R/p.relative_to(SRC);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
for n in ['common406.py','worker406.cjs','canonical406.cjs','physical406.py','triangle406.py','detector406.cjs','keys406.cjs']:
 shutil.copyfile(D/n,W/n)
# Worker path root is the shadow tree; allow only pinned shadow dependencies and original pinned public books.
allowed=[]
for x in closure['files']:
 p=Path(x['path']); allowed.append(dict(path=str(R/p.relative_to(SRC)) if str(p).startswith(str(SRC)+'/') else str(p)))
(W/'INPUT_CLOSURE.json').write_text(json.dumps({'files':allowed}))
p=W/'worker406.cjs';s=p.read_text();s=s.replace("source_attempts:base.structural_attempts||1", "source_attempts:base.structural_attempts||1,rejections:base.rejections,rejected_plans:base.rejected_plans,baseline_source_hash:base.baseline_source_hash,baseline_events:base.baseline_events")
p.write_text(s)
print('verified closure and created owned shadow',len(closure['files']))
