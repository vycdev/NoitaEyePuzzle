"""Single-arm gate, with strict packet pairing and finite-field checks."""
import math
from collections import Counter

def signflip(d):
    if not d or any(type(x) is not int for x in d): raise ValueError('integer differences required')
    c=Counter({0:1})
    for x in filter(None,d):
        z=Counter()
        for k,v in c.items(): z[k+abs(x)]+=v; z[k-abs(x)]+=v
        c=z
    return sum(v for k,v in c.items() if k>=sum(d))/sum(c.values())

def decide(rows):
    if len(rows)!=32: raise ValueError('exactly 32 paired rows required')
    if len({r['trial'] for r in rows})!=32: raise ValueError('duplicate trial')
    if Counter(r['language'] for r in rows)!={'en':16,'fi':16}: raise ValueError('language balance')
    for r in rows:
        if type(r['sr']) is not int or type(r['tb3']) is not int or not (0<=r['sr']<=64 and 0<=r['tb3']<=64): raise ValueError('invalid run')
        if type(r['doubles']) is not int or r['doubles']<0: raise ValueError('invalid doubles')
        if len(r['floors'])!=6 or any(type(v) is not bool for v in r['floors']): raise ValueError('invalid floor flags')
    d=[r['sr']-r['tb3'] for r in rows]; floors=[sum(r['floors'][i] for r in rows) for i in range(6)]
    mean=sum(d)/32; p=signflip(d); doubles=sum(r['doubles'] for r in rows)
    structure=min(floors)>=4 and doubles==0
    return dict(mean=mean,p=p,floors=floors,doubles=doubles,structure=structure,
                verdict='REPLICATED' if structure and mean>0 and p<.01 else ('STRUCTURE_FAILURE' if not structure else 'NO_REPLICATION_EVIDENCE'))
