"""Follow-up C. Finite source, all legal intact draws at the stored cutoff."""
from array import array
from collections import Counter
import itertools
import math
import time
import prose as p
from integrate import bounds
import recount as r

SCALE = 10**12
UNIT = SCALE//100
PAD = SCALE//10**7


def windows(v,tables):
    a,b = [t['FI'] for t in tables[1:]]
    def excess(q):
        return round(SCALE*(p.j.running.term(q,29,a)-p.j.running.term(q,29,b)-p.CUT))
    series = [excess(q) if any(i+j in v.boundaries for j in (1,2,3)) else 0
              for i,q in enumerate(p.j.base.quads(p.j.base.ranks(v.text)))]
    prefix = list(itertools.accumulate(series,initial=0))
    return [array('q',(b-a for a,b in zip(prefix,prefix[n-3:]))) for n in p.L]


def check(samples):
    s,ids = r.load()
    models = r.subtract(r.ref.parse('FI'),'FI',29)
    def term(i):
        if ids[i]==ids[i+3]:
            return 0
        q = s[i:i+4]
        a,b = [d.get(q,e.get(q[:3],-math.log(29))) for d,e in models]
        return round((a-b-r.FIX['cutoffs'][2])*SCALE)
    xs = [term(i) for i in range(len(s)-3)]
    delta = 0
    for v,n in zip(samples,r.L):
        m = n-3
        assert len(v)==len(xs)-m+1
        total = sum(xs[:m])
        for i,value in enumerate(v):
            if i:
                total += xs[i+m-1]-xs[i-1]
            delta = max(delta,abs(value-total))
    assert delta*9 < PAD
    return delta


def bracket(samples):
    lo,hi,n = bounds(samples,0,UNIT,PAD)
    assert 0<=lo<=hi<=n==math.prod(map(len,samples))
    return dict(total=n,accepted=[n-hi,n-lo],rates=[1-hi/n,1-lo/n])


def audit():
    g = p.seed('small',0)
    for k in range(2,10):
        for _ in range(4):
            vals = [[g.randrange(-5,5)*UNIT+g.choice([-PAD,0,PAD]) for _ in range(3)] for j in range(k)]
            vals[0][0] = -sum(v[0] for v in vals[1:])
            a,b = bracket(vals)['accepted']
            assert a<=sum(sum(t)>=0 for t in itertools.product(*vals))<=b


if __name__=='__main__':
    t = time.monotonic()
    audit()
    values = windows(p.source(),p.train()[1])
    delta = check(values)
    cells = [bracket(values)]
    for q in range(4):
        cells.append(bracket([v[(len(v)*q+3)//4:(len(v)*(q+1)+3)//4] for v in values]))
    report = dict(cells=cells,max_delta_units=delta,windows=sum(map(len,values)),seconds=time.monotonic()-t)
    print(report)
    p.save('population',report)
