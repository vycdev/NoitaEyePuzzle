import pathlib,hashlib,json
D=pathlib.Path(__file__).resolve().parent;root=D.parents[1];G=D/'generated';files=[]
for p in sorted(G.rglob('*')):
 if not p.is_file():continue
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 files.append({'path':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'bytes':sum(x['bytes'] for x in files),'note':'Owned generated bulk; source main input hashes are in AUTHENTICATION.json.'},sort_keys=True,indent=2)+'\n')
print('files',len(files),'bytes',sum(x['bytes'] for x in files))
