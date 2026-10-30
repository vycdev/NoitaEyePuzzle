import hashlib,json,pathlib
D=pathlib.Path('results/repeat_map_gate_relaxations_20261030');root=D/'generated';files=[]
for p in sorted(root.rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
  files.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files)},indent=2)+'\n')
print(json.dumps({'files':len(files),'bytes':sum(x['bytes'] for x in files)}))
