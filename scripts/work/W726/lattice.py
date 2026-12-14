"""Euclidean pivots and exact LLL for stable-deletion proof search.

All matrix rows are combinations of comparison equations, never candidate
positions. Verification below is independent of basis quality/completeness.
"""
from collections import Counter, defaultdict
from itertools import combinations
import time
import numpy as np
from inputs726 import eye, dump
from universal import premises,other_rows,comparisons,TAIL
from kernel import matrices,direct


def guard(limit):
    if time.monotonic()>=limit:
        raise TimeoutError


def euclid(a,limit):
    n,m = a.shape
    work = np.hstack((a,np.eye(n,dtype=int))).astype(object)
    while len(work):
        guard(limit)
        idx = np.nonzero(work[:,:m])
        if not len(idx[0]):
            break
        counts = np.bincount(idx[1],minlength=m)
        choices = np.flatnonzero(counts)
        j = min(choices,key=lambda c:(int(counts[c]),c))
        while True:
            active = list(np.flatnonzero(work[:,j]))
            k = min(active,key=lambda i:(abs(work[i,j]),sum(abs(work[i]))))
            if work[k,j]<0:
                work[k] *= -1
            q = work[k,j]
            active.remove(k)
            for i in active:
                work[i] -= ((work[i,j]+q//2)//q)*work[k]
            if not any(work[active,j]):
                work[[k,-1]]=work[[-1,k]]
                work = work[:-1]
                break
    return work[:,m:]


def gs(v):
    """Fraction-free Gram-Schmidt. D[j] is the j-vector Gram determinant."""
    n = len(v)
    g = v@v.T
    d = [1]
    lam = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            z = g[i,j]
            for k in range(j):
                z = (z*d[k+1]-lam[i][k]*lam[j][k])//d[k]
            if i==j:
                assert z>0
                d.append(z)
            else:
                lam[i][j] = z
    return d,lam


def lll(v,limit):
    """Exact integer basis reduction, Lovasz parameter 99/100."""
    n = len(v)
    d,l = gs(v)
    k = 1
    while k<n:
        guard(limit)
        for j in reversed(range(k)):
            if abs(2*l[k][j])<=d[j+1]:
                continue
            q = (l[k][j]+d[j+1]//2)//d[j+1]
            v[k] -= q*v[j]
            for u in range(j):
                l[k][u] -= q*l[j][u]
            l[k][j] -= q*d[j+1]
        a = l[k][k-1]
        num = d[k-1]*d[k+1]+a*a
        if num*100>=99*d[k]*d[k]:
            k += 1
            continue
        v[[k-1,k]]=v[[k,k-1]]
        l[k][:k-1],l[k-1][:k-1] = l[k-1][:k-1],l[k][:k-1]
        for i in range(k+1,n):
            x,y = l[i][k-1],l[i][k]
            l[i][k-1] = (d[k-1]*y+a*x)//d[k]
            l[i][k] = (d[k+1]*x-a*y)//d[k]
        d[k] = num//d[k]
        k = max(k-1,1)
    assert gs(v)==(d,l)
    return v


def find_cycle(graph):
    done = set()
    def dfs(x,stack):
        if x in stack:
            return stack[stack.index(x):]
        if x in done:
            return
        done.add(x)
        for y in graph.get(x,()):
            cycle = dfs(y,stack+[x])
            if cycle:
                return cycle
    for v in graph:
        p = dfs(v,[])
        if p:
            return p


def certify(m,pairs,d,path):
    # Independent expansion. For each rank coefficient s, the bit
    # coefficient of the event "current precedes previous" is s.
    valid = set(comparisons(pairs,d))
    pos = Counter()
    clocks = Counter()
    bits = Counter()
    fixed = 0
    for (a,b),w in path:
        assert (a,b) in valid or (b,a) in valid
        for (i,c),s in [(a,w),(b,-w)]:
            clocks[c] += s
            x,y = m[i][c],m[i][c-1]
            if x in TAIL:
                fixed += s*(73+TAIL.index(x)+int(y in TAIL and TAIL.index(x)<TAIL.index(y)))
            else:
                pos[x] += s
                if y not in TAIL:
                    bits[x,y] += s
                    fixed -= s
    assert not any(clocks.values()) and not any(pos.values())
    weights = {}
    low = high = fixed
    for a,b in {tuple(sorted(k)) for k in bits}:
        x,y = bits[a,b],bits[b,a]
        low += min(x,y)
        high += max(x,y)
        if x!=y:
            weights[(a,b) if x>y else (b,a)] = abs(x-y)
    original = low,high
    charge = Counter()
    found = []
    while True:
        if low<=high and all(t%2 or t%41 for t in range(low,high+1)):
            assert all(charge[e]<=weights[e] for e in charge)
            assert all(len(set(c))==len(c)>=3 for c in found)
            direct(m,path,(low,high))
            return dict(d=d,original=original,interval=(low,high),cycles=found,path=path)
        graph = defaultdict(list)
        for a,b in sorted(weights):
            if weights[a,b]>charge[a,b]:
                graph[a].append(b)
        cyc = find_cycle(graph)
        if not cyc:
            return None
        found.append(cyc)
        charge.update(zip(cyc,cyc[1:]+cyc[:1]))
        low += 1
        high -= 1


def propose(m,pairs,d,limit):
    rows = tuple(sorted(other_rows(pairs,d)))
    a,b,c = matrices(m,rows)
    k = euclid(a,limit)
    assert not np.any(k@a)
    info = {'dimension':len(k)}
    if not len(k):
        return info
    v = lll(np.hstack((k,4*(k@b))),limit)
    basis = v[:,:len(a)]
    assert not np.any(basis@a)
    info['shortest_seen'] = min(sum(abs(x)) for x in basis@b)
    def candidates():
        yield from basis
        for u,w in combinations(basis,2):
            yield u+w
            yield u-w
    for z in candidates():
        guard(limit)
        diff = z@b
        width = sum(abs(diff))
        if width>105:
            continue
        fixed = int((z@c)[0])+sum(min(x,0) for x in diff)
        if any(t%82==0 for t in range(fixed+14,fixed+width-13)):
            continue
        path = [(e,int(y)) for e,y in zip(rows,z) if y]
        cert = certify(m,pairs,d,path)
        if cert:
            info['proof'] = cert
            break
    return info


def main():
    m = eye()
    start = time.monotonic()
    out = {}
    cache = {}
    for name,g,pairs in premises():
        if g not in ('H','HR'):
            continue
        data = {}
        for d in (range(16,11,-1) if name=='raw' else range(7,-1,-1)):
            key = tuple(sorted(other_rows(pairs,d)))
            if key not in cache:
                try:
                    cache[key] = propose(m,pairs,d,time.monotonic()+60)
                except TimeoutError:
                    cache[key] = {'status':'UNKNOWN'}
            data[d] = cache[key]
            if 'proof' in data[d]:
                assert certify(m,pairs,d,data[d]['proof']['path'])==data[d]['proof']
            print(name,g,d,data[d].get('dimension'),data[d].get('shortest_seen'),
                  'proof' in data[d],round(time.monotonic()-start,2),flush=True)
        out[name+g] = data
    dump('lattice.json',{'results':out,'seconds':round(time.monotonic()-start,3)})


if __name__=='__main__':
    main()
