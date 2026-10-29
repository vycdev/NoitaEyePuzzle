import hashlib,json,datetime
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
files=[]
for f in sorted(G.rglob('*')):
 if f.is_file():files.append({'path':str(f.relative_to(P)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files),'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
