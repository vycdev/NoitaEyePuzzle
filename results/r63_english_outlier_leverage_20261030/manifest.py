import pathlib,hashlib,json
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';items=[]
for p in sorted(G.rglob('*')):
 if not p.is_file():continue
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 items.append({'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':items,'total_bytes':sum(x['bytes'] for x in items),'files_count':len(items)},indent=2,sort_keys=True)+'\n')
print('generated manifest',len(items),sum(x['bytes'] for x in items))
