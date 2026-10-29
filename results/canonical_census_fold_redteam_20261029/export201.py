import json,hashlib,math
from pathlib import Path
from verifier201 import finalize

def sanitize(x):
 if isinstance(x,float) and math.isinf(x):return '+Infinity' if x>0 else '-Infinity'
 if isinstance(x,dict):return {k:sanitize(v) for k,v in x.items()}
 if isinstance(x,list):return [sanitize(v) for v in x]
 return x
def export(dest,objects,missing=(),discrepancies=()):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);manifest=[]
 for name,obj in objects.items():
  payload=(json.dumps(sanitize(obj),sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p=dest/name;p.write_bytes(payload)
  manifest.append({'path':name,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
 result={'status':finalize(missing,discrepancies),'missing':list(missing),'discrepancies':list(discrepancies),'files':manifest}
 data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(dest/'MANIFEST.json').write_bytes(data)
 for x in manifest:
  b=(dest/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
 return result
