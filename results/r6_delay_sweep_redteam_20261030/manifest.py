import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parent
paths=sorted(p for p in root.rglob('*') if p.is_file() and p.name!='MANIFEST.json')
rows=[{'path':str(p.relative_to(root)), 'bytes':p.stat().st_size, 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]
(root/'MANIFEST.json').write_text(json.dumps({'files':rows},indent=2)+'\n')
