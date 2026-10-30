"""Inventory only this task's ignored generated output, without opening external inputs."""
import hashlib,json,pathlib
root=pathlib.Path('results/r63_gate_anatomy_census_20261030'); files=[]
for p in sorted((root/'generated').rglob('*')):
 if not p.is_file():continue
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 files.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(root/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files),'scope':'task-owned pilot, controls, retained census and validation outputs; no other clone written'},indent=2)+'\n')
print('files',len(files),'bytes',sum(x['bytes'] for x in files))
