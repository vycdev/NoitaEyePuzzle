"""Matched randomization of intact occurrences within lowercase parent."""
from collections import Counter
from math import comb, fsum, isclose
from statistics import mean, pstdev
from time import perf_counter
from run import build, MID, LANG, ARMS, rng, features, dump, vowel_set
from replay import tables

def model(tr):
    training = [(a,features(obs)) for a,obs in tr]
    sd = list(map(pstdev,zip(*(v for a,v in training))))
    mu = [list(map(mean,zip(*(v for a,v in training if a==b)))) for b in ARMS]
    def margin(v):
        d,o,a = [fsum(((x-y)/s)**2 for x,y,s in zip(v,m,sd) if s) for m in mu]
        return min(o,a)-d
    return margin


def convolve(a,b):
    c = Counter()
    for i,x in a.items():
        for j,y in b.items():
            c[i+j] += x*y
    return c


def tail(d,x):
    return sum(v for i,v in d.items() if i>=x)/sum(d.values())


def expectation(d):
    return sum(i*v for i,v in d.items())/sum(d.values())


def strata(rows,k,key,vowels):
    parent = {r:c.lower() for c,g in key.items() for r in g}
    for panel,(row,indices) in enumerate(zip(rows,MID)):
        for rank in k:
            c = parent[rank]
            sites = [i for i in indices if parent[row[i]]==c and
                     parent[row[i-1]]!=c and parent[row[i+1]]!=c]
            count = sum(row[i]==rank for i in sites)
            if count:
                yield panel,sites,rank,[row[i-1] in vowels and row[i+1] in vowels for i in sites]


def hyper(n,h,k):
    d = {i:comb(h,i)*comb(n-h,k-i) for i in range(max(0,k+h-n),min(k,h)+1)}
    assert sum(d.values())==comb(n,k)
    return d


def exact(rows,groups):
    d = {0:1}
    obs = 0
    for p,sites,rank,bits in groups:
        hits = [b for i,b in zip(sites,bits) if rows[p][i]==rank]
        obs += sum(hits)
        d = convolve(d,hyper(len(sites),sum(bits),len(hits)))
    return d,obs


def permute(rows,groups,gen,placebo):
    new = [r[:] for r in rows]
    v = 0
    for p,sites,rank,bits in groups:
        movable = [i for i in sites if not placebo or rows[p][i]!=rank]
        values = [rows[p][i] for i in movable]
        gen.shuffle(values)
        for i,x in zip(movable,values):
            new[p][i] = x
        v += sum(b for i,b in zip(sites,bits) if new[p][i]==rank)
    return new,v


def simulate(lang,packets,truth):
    margin = model(packets[0])
    count = 999
    kinds = ['exchange','placebo']
    sims = {kind:[[0,0.,0] for _ in range(count)] for kind in kinds}
    joint = {0:1}
    cases = []
    for (obs,_),(i,a,rows,k,key) in zip(packets[1],truth[1]):
        if a!='D':
            continue
        groups = list(strata(rows,k,key,vowel_set(key,lang)))
        d,actual = exact(rows,groups)
        joint = convolve(joint,d)
        score = margin(features(obs))
        row = dict(i=i,obs=score,v=actual,expected=expectation(d),p=tail(d,actual),
                   possible=tail(d,max(d))<=.05,groups=len(groups))
        for kind in kinds:
            gen = rng(lang+'-'+kind,i)
            hits = total = 0
            for j,result in enumerate(sims[kind]):
                new,v = permute(rows,groups,gen,kind=='placebo')
                sample = obs[0],[(r[m-1],r[m],r[m+1]) for r,idx in zip(new,MID) for m in idx]
                s = margin(features(sample))
                if not j:
                    assert isclose(s,margin(list(map(float,tables(sample)))),abs_tol=1e-10)
                    for x,y,idx in zip(rows,new,MID):
                        assert sorted(x)==sorted(y)
                        assert sorted(x[m] for m in idx)==sorted(y[m] for m in idx)
                        assert all(u!=w for u,w in zip([66]+y,y))
                result[0] += s>=0
                result[1] += s
                result[2] += v
                hits += s>=0
                total += s
            row[kind] = [hits,total/count]
        cases.append(row)
    observed = [sum(r['obs']>=0 for r in cases),sum(r['obs'] for r in cases),sum(r['v'] for r in cases)]
    report = dict(obs=observed,oracle=[expectation(joint),tail(joint,observed[2]),
                                       sum(r['p']<=.05 for r in cases),sum(r['possible'] for r in cases)])
    for kind,values in sims.items():
        report[kind] = [[mean(col),pstdev(col),(1+sum(x>=a-1e-10 for x in col))/1000]
                        for col,a in zip(zip(*values),observed)]
    print(lang,report,flush=True)
    return dict(summary=report,cases=cases)


if __name__=='__main__':
    start = perf_counter()
    packets,truth,_ = build()
    results = {lang:simulate(lang,packets[lang],truth[lang]) for lang in LANG}
    dump('exchange.json',results)
    print(perf_counter()-start)
