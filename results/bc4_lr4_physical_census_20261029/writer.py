"""Task-owned exclusive writer and closed-file identity/footer verifier."""
import hashlib,json,pathlib

def raw(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
def write(path,rows):
 path=pathlib.Path(path);seen=set();sha=hashlib.sha256();n=0
 with path.open('xb') as f:
  for q in rows:
   identity=(q['trial'],q['id'],q['control'])
   if identity in seen:raise ValueError('duplicate identity')
   seen.add(identity);b=raw(q);sha.update(b);f.write(b);n+=1
  f.write(raw({'footer':True,'count':n,'sha256':sha.hexdigest()}));f.flush()

def read(path,expected=None):
 seen=set();sha=hashlib.sha256();out=[];footer=None
 with open(path,'rb') as f:
  for line in f:
   if footer is not None:raise ValueError('trailing data')
   if not line.endswith(b'\n'):raise ValueError('incomplete line')
   q=json.loads(line)
   if q.get('footer') is True:footer=q;continue
   identity=(q['trial'],q['id'],q['control'])
   if identity in seen:raise ValueError('duplicate identity')
   seen.add(identity);sha.update(line);out.append(q)
 if footer is None or footer.get('count')!=len(out) or footer.get('sha256')!=sha.hexdigest():raise ValueError('bad or missing footer')
 if expected is not None and seen!=set(expected):raise ValueError('missing or extra identities')
 return out
