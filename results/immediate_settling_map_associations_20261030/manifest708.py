import pathlib,hashlib,json
D=pathlib.Path(__file__).resolve().parent
files=[]
for p in sorted((D/'generated').rglob('*')):
 if p.is_file():
  b=p.read_bytes();files.append(dict(path=str(p.relative_to(D)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
(D/'GENERATED_MANIFEST.json').write_text(json.dumps(dict(files=files,count=len(files),bytes=sum(x['bytes'] for x in files),rule='Owned ignored generated files only; manifest does not include itself.'),sort_keys=True,indent=2)+'\n')
