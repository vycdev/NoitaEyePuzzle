import hashlib,json,pathlib,datetime
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   for v in iter(lambda:f.read(1048576),b''):h.update(v)
  files.append({'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_writers_closed':True,'files':files,'bytes':sum(x['bytes'] for x in files)},sort_keys=True,indent=2)+'\n')
