"""Finite blind-sample optimistic envelopes, deliberately using answers."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction
from itertools import product
from time import perf_counter
from run import build, LANG, ARMS, features, dump, vowel_set, rng
from solve import support
from statistics import mean,pstdev
from math import fsum


def knapsack(items,b=6):
    states = {(0,0):0}
    for d,o,a in items:
        for (i,j),v in list(states.items()):
            k = i+o,j+a
            if max(k)<=b:
                states[k] = max(states.get(k,0),v+d)
    @lru_cache(None)
    def opt(t,i,j):
        if not t:
            return 0
        d,o,a = items[t-1]
        z = opt(t-1,i,j)
        if o<=i and a<=j:
            z = max(z,d+opt(t-1,i-o,j-a))
        return z
    assert opt(len(items),b,b)==max(states.values())
    return opt(len(items),b,b)


def lookup(data):
    g = defaultdict(Counter)
    for a,x in data:
        g[x][a]+=1
    items = [[t[a] for a in ARMS] for t in g.values()]
    return [knapsack(items),len(g)]


def cutoff(data):
    # Must strictly exceed each rival's seventh largest score.
    cut = max(sorted((x for a,x in data if a==b),reverse=True)[6] for b in 'OA')
    result = [sum(a==b and x>cut for a,x in data) for b in ARMS]
    c = Counter()
    best = 0
    g = defaultdict(Counter)
    for a,x in data:
        g[x][a]+=1
    for x in sorted(g,reverse=True):
        c.update(g[x])
        if max(c['O'],c['A'])<=6:
            best = c['D']
    assert best==result[0]
    return result


def margin(train):
    mu = [list(map(mean,zip(*(v for a,v in train if a==b)))) for b in ARMS]
    sig = list(map(pstdev,zip(*(v for a,v in train))))
    def score(v):
        return min(fsum(((x-m)**2-(x-d)**2)/s**2
                        for x,m,d,s in zip(v,h,mu[0],sig) if s) for h in mu[1:])
    return score


def study(lang,packets,truth):
    tr,te = packets
    def vectors(obs,t):
        i,a,rows,k,key=t
        f = features(obs)
        return f,support(f),features(obs,k),features(obs,k,vowel_set(key,lang))
    names = ['full','support','signs','vowels']
    models = [margin([(a,vectors(obs,t)[j]) for (a,obs),t in zip(tr,truth[0])])
              for j in range(4)]
    scores = defaultdict(list)
    summaries = defaultdict(list)
    for (obs,_),t in zip(te,truth[1]):
        i,a,rows,k,key=t
        vs = vowel_set(key,lang)
        for name,f,v in zip(names,models,vectors(obs,t)):
            scores[name].append((a,f(v)))
        counts = Counter(y for x,y,z in obs[1])
        for name in ['eligible','all']:
            bits = [x in vs and z in vs for x,y,z in obs[1] if y in k and
                    (name=='all' or 2<=counts[y]<=8)]
            summaries[name].append((a,(len(bits),sum(bits))))
            scores[name].append((a,Fraction(sum(bits),max(len(bits),1))))
    return dict(cutoffs={k:cutoff(data) for k,data in scores.items()},
                lookup={k:[lookup(data),lookup([(a,n) for a,(n,h) in data])]
                        for k,data in summaries.items()})


if __name__=='__main__':
    start = perf_counter()
    for i in range(60):
        gen = rng('knapsack',i)
        small = [[gen.randrange(5) for j in range(3)] for k in range(9)]
        assert knapsack(small)==max(d for d,o,a in
            (tuple(sum(v*u for v,u in zip(col,bits)) for col in zip(*small))
             for bits in product(range(2),repeat=9)) if o<=6 and a<=6)
    packets,truth,_ = build()
    results = {lang:study(lang,packets[lang],truth[lang]) for lang in LANG}
    dump('ceilings.json',results)
    print(results,perf_counter()-start)
