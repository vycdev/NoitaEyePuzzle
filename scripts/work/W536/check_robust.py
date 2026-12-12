"""Recompute all splits from sparse direct dots. Rebuild stars by common digits."""
from replay import physical, sparse
from screen import E, OUT, seed
from itertools import combinations
from collections import defaultdict, Counter
from statistics import mean
from time import perf_counter
import json

def rebuild():
    start=perf_counter()
    x,masks,g=physical()
    src=json.loads((OUT/'robust.json').read_text())['eye']
    avg=[[[0.]*83 for _ in range(83)] for d in range(2)]
    err=0
    def directly(m,q):
        z,p=0.,0.
        for a,b in g:
            z+=sum(m[q[i]][q[j]] for i,j in a)
            p+=sum(m[q[i]][q[j]] for i,j in b)*len(a)/len(b)
        return (z-p)/187
    for t,first in enumerate(combinations(range(9),5)):
        order=list(first)+sorted(set(range(9))-set(first))
        freq,mats=sparse([x[p] for p in order],[masks[p] for p in order])
        if t==0:
            orig=mats
        for d,m in enumerate(mats):
            err=max(err,abs(directly(m,range(83))-src['splits'][d][t]))
            for i,row in enumerate(m):
                for j,v in enumerate(row):
                    avg[d][i][j]+=v/126
    codes=sorted({tuple(t['digits']) for m in json.loads((E/'messages.json').read_text())['messages'].values() for t in m['trigrams'][1:]})
    stars=[]
    for k in range(3):
        lookup=defaultdict(dict)
        for i,s in enumerate(codes):
            lookup[s[:k]+s[k+1:]][s[k]]=i
        stars.append([(f[0],[r for d,r in f.items() if d]) for f in lookup.values() if 0 in f and len(f)>2])
    rng=seed('exact-null-eye')
    for t,answer in enumerate([src['obs']]+src['null']):
        q=list(range(83))
        if t:
            for n in sorted(set(freq.values())|{0}):
                group=[v for v in range(83) if freq[v]==n]
                vals=group[:]
                rng.shuffle(vals)
                for k,v in zip(group,vals):
                    q[k]=v
        for d,m in enumerate(avg):
            ds=[]
            for bases in stars:
                contrasts=[]
                for root,other in bases:
                    a=[m[q[root]][q[v]] for v in other]
                    b=[m[q[i]][q[j]] for i,j in combinations(other,2)]
                    contrasts.append(sum(a)/len(a)-sum(b)/len(b))
                ds.append(sum(contrasts)/len(contrasts))
            vals=[directly(orig[d],q),directly(m,q),sum(ds)/3]+ds
            err=max(err,max(abs(v-w) for v,w in zip(vals,answer[d::2])))
    assert err<1e-13
    report=dict(err=err,seconds=perf_counter()-start,split_signs=Counter(''.join('+' if v>0 else '-' for v in row) for row in zip(*src['splits'])))
    print(report)
    (OUT/'robust_replay.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    rebuild()
