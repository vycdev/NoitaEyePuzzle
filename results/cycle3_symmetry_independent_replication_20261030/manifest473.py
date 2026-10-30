import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent; G=R/'generated'; out={}
for p in sorted(G.rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   while chunk:=f.read(1024*1024): h.update(chunk)
  out[str(p.relative_to(G))]={'bytes':p.stat().st_size,'sha256':h.hexdigest()}
(R/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':out,'total_bytes':sum(x['bytes'] for x in out.values())},indent=2,sort_keys=True)+'\n')
print('manifest',len(out),'files',sum(x['bytes'] for x in out.values()),'bytes')
