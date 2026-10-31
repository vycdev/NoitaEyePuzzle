"""Owned generated-artifact manifest; never traverses another results path."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
rows=[]
for p in sorted((R/'generated').rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   while block:=f.read(1048576):h.update(block)
  rows.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=h.hexdigest()))
(R/'GENERATED_MANIFEST.json').write_text(json.dumps(dict(artifacts=rows,total_bytes=sum(r['bytes'] for r in rows)),sort_keys=True,indent=2)+'\n')
