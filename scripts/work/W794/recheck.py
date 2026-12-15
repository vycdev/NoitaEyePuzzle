"""Recompute the designer bounds. One truth table per text and depth for U and R."""
from collections import Counter, defaultdict
from functools import lru_cache
import sys
import json
import time
import numpy as np
from base import A, X, OUT, rng, packet, dump


@lru_cache(maxsize=12)
def basis(d):
    # Direct column j alternates 2^j zeros, 2^j ones. Geometric sum.
    allset = (1<<(1<<d))-1
    return [allset//((1<<(1<<j))+1) << (1<<j) if j<12 else
            int.from_bytes((bytes(1<<(j-3))+b'\xff'*(1<<(j-3)))*(1<<(d-j-1)),'little')
            for j in range(d)]+[0,allset]


def constraints(rows):
    by_clock = defaultdict(list)
    for i,j,seq in [(0,1,[*range(29,33),*range(37,50)]),(6,8,[26,27,29,30,31,35,40,42])]:
        for c in seq:
            by_clock[c].append((i,j,c))
    matched = []
    for i,j,c in ADJ:
        if rows[i][c:c+2] == rows[j][c:c+2]:
            matched.append((i,j,c))
    return by_clock,matched


O = set(X.OTHER)
ADJ = [(p,q,c) for p,q,c in X.OTHER if (p,q,c+1) in O]


def solve(rows,top,n,m,required,hits):
    def pairs(i,j,c):
        return {tuple(sorted(ab)) for ab in zip(rows[i][max(c-m,1):c],rows[j][max(c-m,1):c])
                if ab[0]!=ab[1]}
    clocks = [set().union(*(pairs(*entry) for entry in group)) for group in required.values()]
    terms = [pairs(*h) for h in hits]
    if terms.count(set())>1:
        return [],[]
    uses = Counter(e for item in clocks for e in item)
    # Any edge at two clocks is mandatory for U <= 1.
    graph = [set() for _ in range(n)]
    for (a,b),magnitude in uses.items():
        if magnitude>=2:
            graph[a].add(b)
            graph[b].add(a)
    label = {}
    groups = []
    for v in top+[a for term in (terms+clocks) for pair in term for a in pair]:
        if v in label:
            continue
        queue = {v}
        while queue:
            u = queue.pop()
            if u not in label:
                label[u]=len(groups)-1
                queue.update(graph[u])
        groups.append(v)
    def cond(e):
        return [(label[i],label[j]) for i,j in e if label[i]!=label[j]]
    moves = [cond(e) for e in clocks if cond(e)]
    tests = sorted(map(cond,terms),key=len)
    if tests.count([])>1:
        return [],[]
    d = len(groups)-1
    w = min(18,d)
    p = max(label[a] for a in top)+1
    low = basis(w)
    full = low[-1]
    result = [0,0]
    for v in range(1<<(d-w)):
        bits = low[:w]+[full*((v>>i)&1) for i in range(d-w)]+[0]
        safe = full
        spent = 0
        # Track whether one bigram has already been forced.
        for term in tests:
            avoid = 0
            for i,j in term:
                avoid |= bits[i]^bits[j]
            spent = (spent & avoid) | (safe & ~avoid)
            safe &= avoid
            if not (spent|safe):
                break
        if not (spent|safe):
            continue
        a = b = safe|spent
        for changes in moves:
            active = 0
            for i,j in changes:
                active |= bits[i]^bits[j]
            b &= a|~active
            a &= ~active
        for j,q in enumerate([a,b]):
            if not q:
                continue
            if p<3:
                while q:
                    result[j]|=q&((1<<(1<<p))-1)
                    q>>=1<<p
            else:
                z = np.frombuffer(q.to_bytes(1<<(w-3),'little'),np.uint8).reshape(-1,1<<(p-3))
                result[j]|=int.from_bytes(np.bitwise_or.reduce(z,axis=0).tobytes(),'little')
    def expand(mask):
        if not mask:
            return []
        idx = np.nonzero(np.unpackbits(np.frombuffer(mask.to_bytes(max(1,1<<max(0,p-3)),'little'),
                                                np.uint8),bitorder='little'))[0]
        out = np.zeros_like(idx)
        for v in reversed(top[1:]):
            out = 2*out+((idx>>label[v])&1 if label[v]>=0 else 0)
        return out
    return [expand(v) for v in result]


def check(lang):
    t = time.perf_counter()
    meta = json.loads((OUT/f'designer_{lang}.json').read_text())
    labels = X.L.book(lang+str(A[lang]))
    top = sorted(range(A[lang]),key=lambda j:(-labels.count(j),j))[:18]
    n = meta['n']
    g = rng('designer',lang,'study')
    stats = [0,0]
    counts = np.zeros((3,2,1<<17),np.int32)
    for i in range(n):
        tx = [[-1]+r for r in packet(g,lang,stats)]
        required,hits = constraints(tx)
        for j,m in enumerate([2,3,4]):
            for k,idx in enumerate(solve(tx,top,A[lang],m,required,hits)):
                if len(idx):
                    counts[j,k,idx]+=1
        if (i+1)%1000==0:
            print(lang,i+1,time.perf_counter()-t,flush=True)
    assert stats==meta['stats']
    assert [[np.bincount(v).tolist() for v in row] for row in counts]==meta['hist']
    assert counts.max(2).tolist()==meta['maxima']
    dump('recheck_'+lang,dict(n=n,maxima=counts.max(2),seconds=time.perf_counter()-t))


if __name__ == '__main__':
    check(sys.argv[1])
