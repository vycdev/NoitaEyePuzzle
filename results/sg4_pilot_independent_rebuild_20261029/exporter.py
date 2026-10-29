"""Closed row export; valid hash alone is never scientific validation."""
import hashlib,json
from pathlib import Path
from verify import validate
from historical_shape import stage

def export(rows,path):
 data=''.join(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=True)+'\n' for r in rows).encode();Path(path).write_bytes(data)
 return {'bytes':len(data),'rows':len(rows),'sha256':hashlib.sha256(data).hexdigest()}

def read_checked(path,pin,packets,full=False):
 b=Path(path).read_bytes()
 if len(b)!=pin['bytes'] or hashlib.sha256(b).hexdigest()!=pin['sha256']:raise ValueError('hash or byte mismatch')
 rows=[json.loads(x) for x in b.splitlines()];assert len(rows)==pin['rows']==len(packets)
 identities=[(r['id'],r['trial']) for r in rows];assert len(set(identities))==len(rows)
 for p,r in zip(packets,rows):validate(p,r,full)
 return rows

def finalize(rows):return stage(rows)
