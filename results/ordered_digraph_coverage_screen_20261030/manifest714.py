#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,hashlib,json
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';items=[]
for f in sorted(G.rglob('*')):
 if f.is_file():
  h=hashlib.sha256()
  with f.open('rb') as stream:
   for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
  items.append({'path':str(f.relative_to(P)),'bytes':f.stat().st_size,'sha256':h.hexdigest()})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':items,'total_bytes':sum(x['bytes'] for x in items)},sort_keys=True,indent=2)+'\n')
