import hashlib,json,shutil
from pathlib import Path
O=Path(__file__).resolve().parent
L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
F=O/'generated/factory'
source=L/'results/k0_source_s2_matched_ladder_20261030'
for name in ('INPUTS.json','FREEZE.json','REPRODUCE.md','source.cjs','tc109.cjs','encoders.cjs','worker.cjs'):
 p=source/name; assert p.exists(); d=F/p.relative_to(L);d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,d)
manifest=json.loads((source/'INPUTS.json').read_text())
for x in manifest['paths']:
 p=Path(x['path']); b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],p
 if p.is_relative_to(L):
  d=F/p.relative_to(L);d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b)
print('verified',len(manifest['paths']),'pins')
