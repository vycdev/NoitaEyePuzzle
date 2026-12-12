"""Upper by directed walks, lower by source transfer with three fixed bodies."""
import subprocess
import time
from draws import *


def longest(a,b):
    s,x = bytes(a[1:]),bytes(b[25:-15])
    n=0
    for i in range(len(x)):
        while i+n<len(x) and x[i:i+n+1] in s:
            n+=1
    return n


def analyze(c):
    w,text = c['wire'],c['plain']
    true = c['key'][0]
    diff = true[0]-true[1]
    hi = []
    for b,x in zip(w,text):
        s=' '.join(map(str,[len(b),*b,*x]))
        hi.append(list(map(int,subprocess.check_output([BULK/'spans'],input=s,text=True).split())))
    data = []
    for j,(u,v) in enumerate(running.ORDERS):
        y = audit.invert(w,((u,v),0))
        lo = [longest(a,b) for a,b in zip(text,y)]
        high = [q[j] for q in hi]
        assert all(min(i,48)<=k for i,k in zip(lo,high))
        if u-v==diff:
            continue
        data.append(dict(pair=[u,v],low=lo,high=high))
    def third(v):
        return sorted(v)[-3]
    best = max(data,key=lambda d:third(d['low']))
    p = best['pair']
    keep = sorted(range(9),key=lambda j:-best['low'][j])[:3]
    witness = [b if j in keep else c['twins'][0]['wire'][j] for j,b in enumerate(w)]
    distance = samples.check_null(w,witness)
    y = audit.invert(witness,(p,0))
    assert audit.forward(y,(p,0))==witness==emit(y,(p,0))
    lower = third(best['low'])
    assert third([longest(a,b) for a,b in zip(text,y)])==lower
    upper = max(third(d['high']) for d in data)
    assert upper<48
    print(lower,upper,keep,p,distance,flush=True)
    return dict(data=data,lower=lower,upper=upper,witness=pin_wire(witness),keep=keep,pair=p,distance=distance)


def pin_wire(wire):
    return digest(dumps(wire))


if __name__=='__main__':
    start=time.monotonic()
    report=[analyze(c) for c in generate(samples.load_books(),'development',False)]
    write(OUT/'spans.json',dict(cases=report,elapsed=time.monotonic()-start))
