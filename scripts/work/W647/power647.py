"""Finite-reference sensitivity, conditional on fixed graphs."""
from functools import lru_cache
import json
from math import comb, fsum, sqrt
from statistics import mean
import time
from trial import OUT, call, save
from ordinary import convolve

K = (1,2,4,8,16,32,64,0)  # 0 denotes an infinite offer (graph minimum)


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def best(row,k):
    n = row['trees']
    h = {}
    if not k:
        return {row['mass'][0][0]:1}
    remaining = n
    for v,m in row['mass']:
        h[v] = remaining**k-(remaining-m)**k
        remaining -= m
    assert remaining==0
    return h


def combine(packet,k):
    g = {0:1}
    for r in packet:
        g = convolve(g,best(r,k))
    return g


def cdf(h):
    total = sum(h.values())
    a = 0
    f = []
    for t in range(max(h)+1):
        a += h.get(t,0)
        f.append(a/total)
    return lambda v:f[min(v,len(f)-1)]


def summary(h,t):
    n = sum(h.values())
    m = sum(v*j for v,j in h.items())/n
    sd = sqrt(fsum((v-m)**2*(j/n) for v,j in h.items()))
    F = cdf(h)
    return dict(n=n,mean=m,sd=sd,lo=min(h),hi=max(h),floor=h[min(h)]/n,
                le=F(t),tie=h.get(t,0)/n,
                quantiles=[min(v for v in h if F(v)>=q) for q in (.025,.05,.5,.95,.975)])


@lru_cache(None)
def bins(p,n):
    # Plus-one p <= alpha iff count <= alpha*(n+1)-1.
    terms = [comb(n,j)*p**j*(1-p)**(n-j) for j in range((n+1)//20)]
    return fsum(terms[:len(terms)//2]),fsum(terms)


def probabilities(p,q,n):
    a,b = bins(p,n)
    c,d = bins(q,n)
    return (b,d,a*d+b*c-a*c)


def calculate(packet,row,mdist,precision,B):
    d = combine(packet,1)
    M = cdf(mdist)
    D = cdf(d)
    R = cdf(precision)
    t = row['T']
    if row.get('choices'):
        assert row['lengths']==[c[2] for c in row['choices']]
    else:
        assert row['lengths']==[r['observed'] for r in packet]
    minimum = min(d)
    assert minimum<=t
    oracle = [(1+sum(m for v,m in row[z]['hist'] if v<=minimum))/(1+B) for z in 'MD']
    assert row['call'] == call(row['M']['p'],row['D']['p'])
    power = {}
    for k in K:
        # Keep integer count laws through selection per span. Pool normalized
        # floating probabilities to avoid raising the full packet mass to 64.
        law = {0:1.}
        for r in packet:
            counts = best(r,k)
            n = sum(counts.values())
            law = convolve(law,{v:j/n for v,j in counts.items()})
        assert abs(fsum(law.values())-1)<1e-12
        vals = [0.]*6
        for v,w in law.items():
            a,b,c = probabilities(M(v),D(v),B)
            est = probabilities(R(v),D(v),B)[2]
            for j,u in enumerate([a,b,c,est,call(M(v),D(v)),v==minimum]):
                vals[j] += w*u
        power[k] = vals
    return dict(t=t,minimum=minimum,oracle=oracle,oracle_call=call(*oracle),
                observed=[M(t),D(t)],floor=[M(minimum),D(minimum)],
                fixed=sum(len(r['mass'])==1 for r in packet),
                constant=sum(r['mass'][0][0] for r in packet if len(r['mass'])==1),
                power=power)


def compare(h,g):
    f = cdf(h)
    F = cdf(g)
    return max(abs(f(v)-F(v)) for v in h.keys()|g.keys())


def main():
    start = time.monotonic()
    graphs,controls,eye = map(read,('exact','controls','eye'))
    ordinary = read('ordinary')
    assert [r['size'] for r in ordinary['rows']]==[n for n,_ in read('totals')['rows']]
    precision = read('precision')
    m = dict(ordinary['hist'])
    d = combine(graphs['eye'][0],1)
    out = dict(M=summary(m,eye['T']),D=summary(d,eye['T']),Dhist=sorted(d.items()),
               precision=summary(dict(precision['hist']),eye['T']),
               gaps=[compare(m,dict(precision['hist'])),compare(m,dict(eye['M']['hist'])),
                     compare(d,dict(eye['D']['hist']))],
               panel_gaps=[compare(dict(r['hist']),dict(g))
                           for r,g in zip(ordinary['rows'],precision['panels'])])
    for arm,source in [('eye','eye'),('pos','base'),('neg','neg')]:
        rows = [eye] if arm=='eye' else controls[arm]
        vals = [calculate(packet,row,m,dict(precision['hist']),999 if arm=='eye' else 199)
                for packet,row in zip(graphs[source],rows)]
        out[arm] = vals
        out[arm+'Mean'] = {k:list(map(mean,zip(*(v['power'][k] for v in vals)))) for k in K}
        print(arm,'oracle',sum(v['oracle_call'] for v in vals),out[arm+'Mean'][64])
    out['seconds'] = time.monotonic()-start
    save('power',out)


if __name__ == '__main__':
    main()
