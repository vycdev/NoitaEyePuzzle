"""Rebuild geometry, histograms and exact rational classification from counts."""
import json
from collections import Counter, defaultdict
from pathlib import Path
from fractions import Fraction as Q
from math import isclose
import solve

names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
assert len(atlas['rows'])==18
exclude = {name:set(range(24)) for name in names}
for r in atlas['rows']:
    for b,(lo,hi) in zip(r['bodies'],r['coordinates']):
        exclude[b].update(range(lo,hi))


def audit(rows,obs,twin=None):
    f = Counter()
    seen = []
    for name,row in zip(names,rows):
        seq = [None if i in exclude[name] else x for i,x in enumerate(row)]
        f.update(seq)
        block = [t for t in zip(seq,seq[1:],seq[2:]) if None not in t]
        if twin:
            sub = twin[1][len(seen):len(seen)+len(block)]
            assert all(x!=y and y!=z for x,y,z in sub)
            assert list(map(Counter,zip(*sub)))==list(map(Counter,zip(*block)))
            assert [y for _,y,_ in sub]==[y for _,y,_ in block]
            assert twin[0]==obs[0]
        seen.extend(block)
    assert seen==obs[1] and [f[i] for i in range(83)]==obs[0]


def tables(obs,keep=None,vowels=None):
    freq,sites = obs
    groups = defaultdict(Counter)
    for x,y,z in sites:
        if keep is None or y in keep:
            groups[y][x,z] += 1
    out = []
    for limits in [range(2,5),range(5,9)]:
        sums = [0]*(6+(vowels is not None))
        nr = ns = 0
        for g in groups.values():
            n = sum(g.values())
            if n not in limits:
                continue
            nr += 1
            ns += n
            l,r = Counter(),Counter()
            for (x,z),m in g.items():
                l[x] += m
                r[z] += m
                if vowels is not None and x in vowels and z in vowels:
                    sums[6] += Q(m,n)
            for i,h in enumerate([l,r,g]):
                sums[i] += (sum(m*m for m in h.values())-n)//2
                if i<2:
                    sums[3+i] += Q(len(h),n)
                    sums[5] += Q(sum(freq[x]*m for x,m in h.items()),2*n)
        out.extend([Q(nr),Q(ns)]+[Q(x,max(nr,1)) for x in sums])
    assert all(isclose(float(x),y,abs_tol=1e-12) for x,y in
               zip(out,solve.features(obs,keep,vowels)))
    return out


def classifier(train,cols):
    # common quadratic term cancels, compare linear discriminants
    n = len(train)
    offsets = {a:0 for a in 'DOA'}
    weights = defaultdict(dict)
    for j in cols:
        var = n*sum(x[j]**2 for _,x in train)-sum(x[j] for _,x in train)**2
        if var:
            for a in offsets:
                m = sum(x[j] for b,x in train if a==b)/64
                offsets[a] -= m*m/var
                weights[a][j] = 2*m/var
    return lambda v:max(offsets,key=lambda a:offsets[a]+sum(w*v[j] for j,w in weights[a].items()))


def check(lang,packets,truth,calls,oracles):
    def vec(obs,t):
        i,a,rows,k,key = t
        vs = [r for c,p in key.items() if c in ('aeiou' if lang=='EN' else 'aeiouyäö') for r in p]
        return tables(obs),tables(obs,k),tables(obs,k,vs)
    training = [[],[],[]]
    for (a,obs),t in zip(packets[0],truth[0]):
        audit(t[2],obs)
        for group,v in zip(training,vec(obs,t)):
            group.append((a,v))
    models = [classifier(training[i],cols) for i,cols in
              [(0,range(16)),(0,[0,1,8,9]),(1,range(16)),(2,range(18))]]
    for j,((obs,twin),t) in enumerate(zip(packets[1],truth[1])):
        audit(t[2],obs,twin)
        v,u,w = vec(obs,t)
        assert [models[0](v),models[1](v),models[0](tables(twin))]==calls[str(j)]
        assert [models[2](u),models[3](w)]==[f(list(map(float,x))) for f,x in zip(oracles,[u,w])]
