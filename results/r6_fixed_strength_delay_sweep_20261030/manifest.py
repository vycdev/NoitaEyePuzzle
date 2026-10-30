import hashlib,json,pathlib
D=pathlib.Path(__file__).resolve().parent;root=D.parents[1];g=D/'generated';files=[]
for p in sorted(g.rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
  files.append({'path':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_files':len(files),'total_bytes':sum(x['bytes'] for x in files),'scope':'Ignored owned generated files; deterministic files hash-reproducible, except environment/path or timing-bearing files where documented.'},indent=2)+'\n');print(len(files),sum(x['bytes'] for x in files))
