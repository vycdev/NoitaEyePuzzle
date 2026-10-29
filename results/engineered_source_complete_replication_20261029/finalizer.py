"""Strict JSONL writer and membership/hash finalizer, independent of scoring."""
import hashlib,json,os,pathlib

def dumps(z):return json.dumps(z,sort_keys=True,separators=(',',':'),allow_nan=False)
def seal(path,expected):
 path=pathlib.Path(path)
 raw=path.read_bytes()
 if not raw or not raw.endswith(b'\n'):raise ValueError('missing or truncated output')
 rows=[]
 for line in raw.splitlines():
  q=json.loads(line)
  if not isinstance(q,dict) or set(q)!={'uid','payload','sha256'}:raise ValueError('corrupt envelope')
  got=hashlib.sha256(dumps(q['payload']).encode()).hexdigest()
  if got!=q['sha256'] or q['uid']!=q['payload']['uid']:raise ValueError('payload digest mismatch')
  rows.append(q['uid'])
 if len(rows)!=len(set(rows)):raise ValueError('duplicate membership')
 if set(rows)!=set(expected) or len(rows)!=len(expected):raise ValueError('missing or unexpected membership')
 return dict(count=len(rows),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),ids_sha256=hashlib.sha256(dumps(sorted(rows)).encode()).hexdigest())
def append(f,payload):
 uid=payload['uid'];body=dumps(payload);f.write(dumps(dict(uid=uid,payload=payload,sha256=hashlib.sha256(body.encode()).hexdigest()))+'\n')
