import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;G=H/'generated';entries=[]
for p in sorted(G.rglob('*')):
 if p.is_file() and 'tmp' not in p.relative_to(G).parts and 'reproduction' not in p.relative_to(G).parts:
  entries.append({'path':str(p.relative_to(H)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(H/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':entries},indent=2,sort_keys=True)+'\n');print(len(entries),'files',sum(x['bytes'] for x in entries),'bytes')
