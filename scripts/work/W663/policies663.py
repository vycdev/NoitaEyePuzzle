"""Sensitivity of the original W663 detector on the exact W2 graph."""
from trial663 import Counter, OUT, json, math, rng, save, time
from collections import defaultdict
from itertools import product, accumulate
from bisect import bisect_right

keys=[sum,min,lambda z:z[0],lambda z:z[1]]
labels=['sum','shorter','first','second']
sizes=[1,2,4,8,16,32,64,128,256,None]


def levels(h,key):
    d=defaultdict(Counter)
    for pair,n in h.items():
        d[key(pair)][sum(pair)]+=n
    return [d[x] for x in sorted(d)]


def select(levels,k):
    total=sum(sum(row.values()) for row in levels)
    c=0
    out=Counter()
    for row in levels:
        n=sum(row.values())
        # Integer arithmetic even in small tails.
        m=(int(c+n==total) if k is None else ((c+n)**k-c**k)/total**k)
        c+=n
        for t,v in row.items():
            out[t]+=m*(v/n)
    assert abs(math.fsum(out.values())-1)<1e-12
    return out


def checks():
    cases=0
    for sample in (((1,2),(2,1),(3,1),(1,3),(3,1)),((4,2),(2,3),(4,1),(4,2))):
        for key in keys:
            for k in range(1,6):
                h=Counter(sum(max(a,key=key)) for a in product(sample,repeat=k))
                predicted=select(levels(Counter(sample),key),k)
                assert all(abs(h[t]/len(sample)**k-predicted[t])<1e-14 for t in h.keys()|predicted.keys())
                cases+=1
    return cases


def simulate(h,reps):
    g=rng('order',0)
    pairs=list(h)
    cum=list(accumulate(h.values()))
    results={name:Counter() for name in labels}
    for _ in range(reps):
        sample=[pairs[bisect_right(cum,g.randrange(cum[-1]))] for _ in range(256)]
        for label,key in zip(labels,keys):
            t=sum(max(sample,key=key))
            results[label]['detect']+=t>=112
            results[label]['low']+=t<=59
    return {name:{k:row[k]/reps for k in ('detect','low')} for name,row in results.items()}


def prob(ge,n,b):
    if not b: return int(20*ge<=n)
    return sum(math.comb(b,j)*ge**j*(n-ge)**(b-j) for j in range((b+1)//20))/n**b


def main():
    start=time.monotonic()
    audit=checks()
    reverse=json.loads((OUT/'reverse.json').read_text())
    hist={tuple(k):v for k,v in reverse['joint']}
    assert reverse['hist']==json.loads((OUT/'exact.json').read_text())['eye']['spans'][0]['hist']
    n=sum(hist.values())
    bins=dict(reverse['hist'])
    cut={t:sum(v for k,v in bins.items() if k>=t) for t in bins}
    assert min(t for t,v in cut.items() if 20*v<=n)==112
    tests={b:{t:prob(v,n,b) for t,v in cut.items()} for b in (0,199,999)}
    out={}
    reps=32768
    mc=simulate(hist,reps)
    for label,key in zip(labels,keys):
        d=levels(hist,key)
        rows=[]
        for k in sizes:
            dist=select(d,k)
            low=math.fsum(v for t,v in dist.items() if t<=59)
            power=[math.fsum(v*rule[t] for t,v in dist.items()) for rule in tests.values()]
            rows.append(dict(k=k,le=low,power=power))
            if k==256:
                assert max(abs(mc[label]['low']-low),abs(mc[label]['detect']-power[0]))<.02
        first=next((r['k'] for r in rows if r['le']<.05/4),None)
        print(label,first,rows[0],rows[8],rows[-1])
        out[label]=dict(rows=rows,first=first)
    save('policies',dict(results=out,mc=mc,reps=reps,audit=audit,seconds=time.monotonic()-start))


if __name__=='__main__': main()
