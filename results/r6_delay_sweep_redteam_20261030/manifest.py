import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parent;repo=root.parents[1]
paths=sorted(p for p in root.rglob('*') if p.is_file() and p.name!='MANIFEST.json')
paths += [repo/'notes/R6_DELAY_SWEEP_REDTEAM_20261030.md',repo/'notes/pending/step677_IDEAS_ROWS.md']
rows=[]
for p in paths:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 rows.append({'path':str(p.relative_to(repo)), 'bytes':p.stat().st_size, 'sha256':h.hexdigest()})
(root/'MANIFEST.json').write_text(json.dumps({'files':rows},indent=2)+'\n')
