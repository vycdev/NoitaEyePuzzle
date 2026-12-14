"""Finite Monte Carlo detection probabilities, no simulated plants needed."""
import json
import math
from itertools import product
from time import monotonic
from screen657 import OUT
from exact import convolve


def binom(n,k,q):
    if q==1:
        return 0.
    if q==0:
        return 1.
    return math.fsum(math.comb(n,i)*q**i*(1-q)**(n-i) for i in range(k+1))


def main():
    tic = monotonic()
    report = json.loads((OUT/'exact.json').read_text())
    hist = {p:{int(i):n for i,n in row['hist'].items()} for p,row in report.items()
            if isinstance(row,dict) and 'hist' in row}
    base = convolve(hist.values())
    direct = {}
    for pair in product(*(h.items() for h in hist.values())):
        i = sum(x for x,n in pair)
        direct[i] = direct.get(i,0)+math.prod(n for x,n in pair)
    assert direct==base
    n = sum(base.values())
    tail = {}
    accum = 0
    for v in sorted(base,reverse=True):
        accum += base[v]
        tail[v] = accum/n
    cutoff = min(v for v in base if tail[v]<=.05)
    call = {v:binom(999,49,q) for v,q in tail.items()}
    calib = {v:binom(199,9,q) for v,q in tail.items()}

    def evaluate(d):
        z = sum(d.values())
        return dict(mean=sum(v*w for v,w in d.items())/z,
                    exact=sum(w for v,w in d.items() if v>=cutoff)/z,
                    ref999=math.fsum(w/z*call[v] for v,w in d.items()),
                    ref199=math.fsum(w/z*calib[v] for v,w in d.items()))

    result = dict(cutoff=cutoff,threshold_tail=tail[cutoff],previous_tail=tail[cutoff-1],
                  m=evaluate(base),single={},models={})
    for p in hist:
        result['single'][p] = evaluate(convolve({max(h):1} if q==p else h for q,h in hist.items()))
    for name,affected in [('all',set(hist)),('E3',{'E3'}),('others',set(hist)-{'E3'})]:
        rows = {}
        for r in [1,1.25,1.5,2,3,4,8,16]:
            dists = []
            for p,h in hist.items():
                a,b = (r if p in affected else 1).as_integer_ratio()
                dists.append({i:w*a**math.isqrt(i)*b**(math.isqrt(max(h))-math.isqrt(i))
                              for i,w in h.items()})
            rows[r] = evaluate(convolve(dists))
        result['models'][name] = rows
    result['seconds'] = monotonic()-tic
    print(result['m'],cutoff,result['single'])
    for name,rows in result['models'].items():
        print(name,[round(row['ref999'],5) for row in rows.values()])
    (OUT/'power.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
