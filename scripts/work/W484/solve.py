"""Anonymous packet classifier. Only runtime input is a JSON pipe."""
import json
import sys
from itertools import combinations
from math import fsum
from statistics import mean, pstdev

ARMS = "DOA"


def features(obs, keep=None, vowels=None):
    freq, triples = obs
    groups = [[] for _ in range(83)]
    for x, y, z in triples:
        groups[y].append((x,z))
    out = []
    for lo,hi in [(2,4),(5,8)]:
        rows = []
        sites = 0
        for y,pairs in enumerate(groups):
            n = len(pairs)
            if not lo <= n <= hi or (keep is not None and y not in keep):
                continue
            sites += n
            left = right = both = 0
            for (a,b),(c,d) in combinations(pairs,2):
                left += a == c
                right += b == d
                both += (a,b) == (c,d)
            l,r = zip(*pairs)
            row = [left,right,both,len(set(l))/n,len(set(r))/n,
                   sum(freq[j] for j in l+r)/(2*n)]
            if vowels is not None:
                row.append(sum(a in vowels and b in vowels for a,b in pairs)/n)
            rows.append(row)
        out.extend([len(rows),sites])
        out.extend([fsum(col)/len(rows) for col in zip(*rows)] if rows
                   else [0]*(6+(vowels is not None)))
    return out


def fit(train):
    # Translation by the grand mean cancels in differences.
    scale = list(map(pstdev,zip(*(v for _,v in train))))
    mu = {a:list(map(mean,zip(*(v for b,v in train if a==b)))) for a in ARMS}
    def call(v):
        return min(ARMS,key=lambda a:fsum(((x-y)/s)**2
                   for x,y,s in zip(v,mu[a],scale) if s))
    return call


def support(v):
    return v[:2]+v[8:10]


def solve(data):
    result = {}
    for lang,(train,blind) in data.items():
        tr = [(a,features(obs)) for a,obs in train]
        full = fit(tr)
        base = fit([(a,support(v)) for a,v in tr])
        out = {}
        for idx,(obs,twin) in enumerate(blind):
            v,w = features(obs),features(twin)
            assert support(v)==support(w)
            out[idx] = [full(v),base(support(v)),full(w)]
        result[lang] = out
    return result


if __name__ == '__main__':
    json.dump(solve(json.load(sys.stdin)),sys.stdout,separators=(',',':'))
