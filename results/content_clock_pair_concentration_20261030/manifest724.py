import pathlib,hashlib,json,datetime
root=pathlib.Path.cwd();D=root/'results/content_clock_pair_concentration_20261030';files=[]
for p in sorted(D.rglob('*')):
 if not p.is_file() or p.name=='MANIFEST.json' or '__pycache__' in p.parts:continue
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 files.append({'path':str(p.relative_to(root)),'bytes':n,'sha256':h.hexdigest()})
for p in [root/'notes/CONTENT_CLOCK_PAIR_CONCENTRATION_20261030.md',root/'notes/pending/step724_IDEAS_ROWS.md']:
 b=p.read_bytes();files.append({'path':str(p.relative_to(root)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(D/'MANIFEST.json').write_text(json.dumps({'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'owned task files excluding this manifest','file_count':len(files),'total_bytes':sum(x['bytes'] for x in files),'files':files},indent=2,sort_keys=True)+'\n');print('manifest',len(files),'files',sum(x['bytes'] for x in files),'bytes')
