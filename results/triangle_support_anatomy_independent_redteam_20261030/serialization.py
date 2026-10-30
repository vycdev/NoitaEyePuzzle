"""Canonical record integrity validates values, even if an attacker rehashes."""
import hashlib,json
from anatomy import detect,summarize,independent_triangles

def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def make(identity,S):
 H=detect(S);z=summarize(S,H);ind=independent_triangles(S,H)
 assert all(z[k]==v for k,v in ind.items())
 body=dict(identity=identity,S=S,passages=H,geometry=z)
 return dict(body=body,sha256=digest(body))
def validate(record,expected_identity):
 assert record['sha256']==digest(record['body'])
 assert record==make(expected_identity,record['body']['S'])

def validate_batch(records,expected):
 assert len(records)==len(expected)
 ids=[r['body']['identity'] for r in records]
 assert len(set(ids))==len(ids) and set(ids)==set(expected)
 for r in records:validate(r,r['body']['identity'])
