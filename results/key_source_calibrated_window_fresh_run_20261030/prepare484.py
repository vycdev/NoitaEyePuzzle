import hashlib,json,shutil
from pathlib import Path
O=Path(__file__).resolve().parent; L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); F=O/'factory'; src=L/'results/key_source_two_lever_corner_20261030'
pins=json.loads((src/'INPUTS.json').read_text())['paths']; entries=[]
for x in pins:
 p=Path(x['path']); b=p.read_bytes(); assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],p
 if p.is_relative_to(L):
  d=F/p.relative_to(L); d.parent.mkdir(parents=True,exist_ok=True); d.write_bytes(b); x={**x,'path':str(d)}
 entries.append(x)
D=F/'results/key_source_two_lever_corner_20261030';D.mkdir(parents=True,exist_ok=True)
for n in ['worker474.cjs','inherited474.py','metrics474.py','study474.py','physical419.py','endpoint462.cjs','source.cjs','encoders.cjs','tc109.cjs','block_null.cjs']:
 shutil.copyfile(src/n,D/n)
(D/'INPUTS.json').write_text(json.dumps({'paths':entries},indent=2)+'\n')
(O/'DEPENDENCY_ALLOWLIST.json').write_text(json.dumps({'historical_input_manifest_sha256':hashlib.sha256((src/'INPUTS.json').read_bytes()).hexdigest(),'paths':entries,'task_entrypoints':{n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ['PROTOCOL.json','worker474.cjs','inherited474.py','metrics474.py','study474.py','physical419.py','endpoint462.cjs','INPUTS.json']}},indent=2)+'\n')
print('verified and copied',len(entries),'pins')
