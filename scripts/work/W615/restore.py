"""Spacing sensitivity on the surviving projected two-panel routes."""
import time,json,itertools as it
from collections import Counter
import crib as c
from strict import solve,independent
from replay import controls,raw
from omit import Relax
from check import possible


def test(y,t,missing):
    z=Relax(y)
    def text(mask):
        return ''.join(v if i not in missing else chr(128+i) for i,v in enumerate(t)
                       if i not in missing or mask>>missing.index(i)&1)
    small=text(0)
    w=solve(small,y)
    assert bool(w)==independent(small,y)
    bad=[]
    good=[]
    states={}
    # Classify the entire downset under a maximal success or the entire
    # upset above a minimal failure after each new query.
    def ok(m):
        return z.solve(text(m)) is not None
    bits=[1<<i for i in range(len(missing))]
    for m in range(1<<len(missing)):
        if m in states: continue
        yes=ok(m)
        for bit in reversed(bits):
            if bool(m&bit)!=yes and ok(m^bit)==yes:m^=bit
        (good if yes else bad).append(m)
        free=m if yes else (1<<len(bits))-1-m
        mask=free
        while True:
            assert states.setdefault(m^mask,yes)==yes
            if not mask:break
            mask=(mask-1)&free
    assert len(states)==1<<len(missing)
    for m in bad+good:
        s=text(m)
        assert possible(s,y,{v for v,n in Counter(s).items() if n>1})==states[m]
    def positions(m):return [v for j,v in enumerate(missing) if m>>j&1]
    z.domains.cache_clear()
    return dict(strict=w,breaks=[positions(m) for m in bad],
                maximal=[positions(m) for m in good],counts=Counter(len(positions(m)) for m,v in states.items() if v))


if __name__=='__main__':
    start=time.monotonic()
    rows,a,bs=controls(0,'E',raw())
    shared=set(a)&set(bs[2])
    t=a+bs[2]
    missing=[i for i,v in enumerate(t) if v not in shared or i<11 and a.index(v)!=i]
    assert len(missing)==15
    result=dict(missing=missing)
    for k,l in [('E1','W2'),('E4','E3')]:
        v=result[k+l]=test(rows[k]+rows[l],t,missing)
        print(k,l,bool(v['strict']),v['counts'],[z for z in v['breaks'] if len(z)==1],flush=True)
    result['seconds']=time.monotonic()-start
    (c.OUT/'restore.json').write_text(json.dumps(result,indent=1)+'\n')
