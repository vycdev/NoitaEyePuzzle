"""Shared format and ENTIRE strict parser; no science or physical rules."""
import json
def dump(x): return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d: raise ValueError('duplicate key '+k)
        d[k]=v
    return d
def parse(b):
    # Decode the entire byte sequence; json.loads rejects trailing nonspace.
    s=b.decode('utf-8',errors='strict')
    return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
