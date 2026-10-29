import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent

def manifest(paths):
 out=[]
 for p in sorted(paths):
  if not p.is_file():continue
  b=p.read_bytes();out.append({'path':str(p.relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
 return {'files':out,'total_bytes':sum(x['bytes'] for x in out)}
def finish():
 (P/'GENERATED_MANIFEST.json').write_text(json.dumps(manifest((P/'generated').rglob('*')),indent=2)+'\n')
if __name__=='__main__':finish()
