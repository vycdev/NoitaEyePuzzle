"""Recount serialized packet vectors and enforce matched-group identities."""
import hashlib,json
from collections import Counter
import numpy as np
from extract40 import extract
from precheck import counter
from physical import verify

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def export(rows):
    return [dict(trial=q['trial'],arm=q['id'],language=q['language'],source_hash=q['source_hash'],key_hash=q['key_hash'],vector=extract(q['S']),packet_hash=digest(q)) for q in rows]
def finalize(rows,carriers,trials,arms):
    assert len(rows)==len(carriers)==len(trials)*len(arms)
    expected={(t,a) for t in trials for a in arms}
    assert {(q['trial'],q['id']) for q in rows}==expected
    assert {(q['trial'],q['arm']) for q in carriers}==expected
    lookup={(q['trial'],q['arm']):q for q in carriers};chars=0
    for q in rows:
        t=q['trial'];a=q['id'];v=lookup[t,a]
        assert v['packet_hash']==digest(q) and v['language']==q['language'] and v['source_hash']==q['source_hash'] and v['key_hash']==q['key_hash']
        assert q['language']==('en' if t%9<3 else 'fi')
        assert q['key']['trial']==(t+9000000 if a=='K0-independent' else t)
        raw=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        assert raw(q['pt'])==q['source_hash'] and raw(q['key'])==q['key_hash']
        chars+=verify(q)
        z=extract(q['S']);assert list(v['vector'])==list(z)
        assert all(abs(float(x)-float(y))<1e-14 for x,y in zip(v['vector'].values(),counter(q['S'])))
    assert Counter(t%9<3 for t in trials)=={True:len(trials)//2,False:len(trials)//2}
    return chars
