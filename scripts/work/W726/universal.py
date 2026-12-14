"""Follow-up 5. Symbolic slots. Never assign a free slot or clock."""
import itertools as it
import time
import csv
from collections import defaultdict, Counter
import numpy as np
from inputs726 import w, OUT, atlas, decks, heads, eye, GROUPS, dump
from extend import boundary
from trim import union,repair
from check726 import Partition

SLOTS = [x for x in range(83) if x!=5]
TAIL = [50,80,36,76,63,34,27,77,33]
FIXED = {x:i for i,x in enumerate(TAIL,74)}


def premises():
    at = atlas()
    for name,tab in [('raw',at),('repair',repair(at))]:
        for group in GROUPS:
            yield name,group,sorted(union(tab,group))


def tokens(m):
    # The origin is the glyph at that absolute slot immediately after c2.
    ids = {}
    for i,row in enumerate(m):
        owner = {x:x for x in SLOTS}
        for c in range(3,len(row)):
            q = owner.pop(row[c])
            ids[i,c] = q
            owner[row[c-1]] = q
    return ids


def backwards(m):
    ids = {}
    for i,row in enumerate(m):
        for c in range(3,len(row)):
            x = row[c]
            for j in range(c-1,2,-1):
                a,b = row[j-1:j+1]
                x = b if x==a else a if x==b else x
            ids[i,c] = x
    return ids


def validate(m,ids):
    count = 0
    for deck in list(decks().values())+heads():
        for rule in w.YRULES[2:]:
            start = w.start_of(*rule)
            if start==1 and deck[0]==66:
                continue
            rows,bad = w.y_streams(deck,m,rule)
            assert all(x is None for x in bad)
            unrotated = list(deck)
            for x in ([66,5] if start==1 else [5]):
                j = unrotated.index(x)
                unrotated[0],unrotated[j] = x,unrotated[0]
            assert unrotated[74:]==TAIL and unrotated[0]==5
            pos = {x:a for a,x in enumerate(unrotated)}
            for i,row in enumerate(m):
                for c in range(4,len(row)):
                    delta = pos[ids[i,c-1]] if rule[1].endswith('U1') else 0
                    assert (pos[ids[i,c]]-delta-1)%82 == rows[i][c-start]
                    count += 1
    return count


def comparisons(pairs,d):
    """All endpoint pairs whose complete d+1 strings lie in copy classes."""
    cls = w.classes(pairs)
    label = {a:j for j,g in enumerate(cls) for a in g}
    for group in cls:
        for a,b in it.combinations(group,2):
            (i,c),(j,u) = a,b
            if all(label.get((i,c-k),-1)==label.get((j,u-k),-2) for k in range(1,d+1)):
                yield a,b


def other_rows(pairs,d):
    vertices = sorted({v for pair in pairs for v in pair},reverse=True)
    colors = Partition(vertices)
    for a,b in reversed(pairs):
        colors.combine(a,b)
    grouped = {}
    labels = colors.labels()
    for a in vertices:
        i,t = a
        key = tuple(labels.get((i,u),(i,u)) for u in range(t-d,t+1))
        if key in grouped:
            yield a,grouped[key]
        grouped[key] = a


def equations(rows,ids,mode,rotate,pinned):
    # RHS at column -1, slot variables indexed by glyph, clocks by c+83.
    if pinned:
        for glyph,pos in FIXED.items():
            yield {glyph:1,-1:pos}
    for a,b in rows:
        eq = Counter()
        for (i,c),sign in [(a,1),(b,-1)]:
            eq[ids[i,c]] += sign
            if rotate:
                eq[ids[i,c-1]] -= sign
            if mode=='T':
                eq[c+83] -= sign
        yield dict(eq)


def reduce_sparse(rows,p):
    pivot = {}
    def reduce_row(coeff):
        work = {k:v%p for k,v in coeff.items() if v%p}
        while work:
            u = max(work)
            if u not in pivot:
                break
            c = work[u]
            for j,v in pivot[u].items():
                a = (work.get(j,0)-c*v)%p
                if a:
                    work[j] = a
                else:
                    work.pop(j,None)
        return work
    for row in rows:
        work = reduce_row(row)
        if work:
            u = max(work)
            if u==-1:
                return None
            inv = pow(work[u],-1,p)
            pivot[u] = {k:v*inv%p for k,v in work.items()}
    # Project formal slot differences only. A reduced unit may still
    # contain lower pivots, so substitute in ascending pivot order.
    tags = defaultdict(list)
    normal = {}
    for u in sorted(set(pivot)|set(SLOTS)):
        if u not in pivot:
            normal[u] = {u:1}
        else:
            acc = Counter()
            for v,wgt in pivot[u].items():
                if v==u:
                    continue
                for a,z in normal.get(v,{v:1}).items():
                    acc[a] -= wgt*z
            normal[u] = {a:z%p for a,z in acc.items() if z%p}
        if u in SLOTS:
            tags[tuple(sorted(normal[u].items()))].append(u)
    return {e for g in tags.values() for e in it.combinations(g,2)}


def exact(rows):
    forced = reduce_sparse(rows,41)
    if forced is None:
        return '41'
    if reduce_sparse(rows,2) is None:
        return '2'
    opposite = [{a:1,b:1,-1:1} for a,b in forced]
    if opposite and reduce_sparse(rows+opposite,2) is None:
        return 'parity'
    return '-'


def dense(pairs,d,ids,mode,rotate,pinned):
    # Alternative generation: ascending-column Gauss-Jordan on a spanning
    # chain in each equal-history block. Compare unit vectors modulo rows.
    cols = {x:j for j,x in enumerate(SLOTS)}
    n = 82+137+1
    basis = []
    for (a,c),(b,u) in other_rows(pairs,d):
        v = np.zeros(n,dtype=np.int64)
        v[cols[ids[a,c]]] += 1
        v[cols[ids[b,u]]] -= 1
        if mode=='T':
            v[82+c] -= 1
            v[82+u] += 1
        if rotate:
            v[cols[ids[b,u-1]]] += 1
            v[cols[ids[a,c-1]]] -= 1
        basis.append(v)
    if pinned:
        for g in TAIL:
            v = np.zeros(n,dtype=np.int64)
            v[cols[g]] = 1
            v[-1] = 74+TAIL.index(g)
            basis.append(v)

    def test(rows,p,compare=False):
        if not rows:
            return []
        a = np.array(rows)%p
        i = 0
        piv = []
        for j in range(n-1):
            nz = np.flatnonzero(a[i:,j])
            if not len(nz):
                continue
            u = i+nz[0]
            a[[i,u]] = a[[u,i]]
            a[i] = a[i]*pow(int(a[i,j]),-1,p)%p
            idx = np.flatnonzero(a[:,j])
            idx = idx[idx!=i]
            a[idx] = (a[idx]-a[idx,j,None]*a[i])%p
            i += 1
            piv.append(j)
        if a[i:,-1].any():
            return None
        if not compare:
            return []
        units = np.eye(82,n,dtype=np.int64)
        reps = (units-units[:,piv]@a[:i])%p
        return [(x,y) for x,y in it.combinations(range(82),2) if np.array_equal(reps[x],reps[y])]
    duos = test(basis,41,True)
    if duos is None:
        return '41'
    if test(basis,2) is None:
        return '2'
    if duos:
        for x,y in duos:
            v = np.zeros(n,dtype=np.int64)
            v[[x,y,-1]] = 1
            basis.append(v)
        if test(basis,2) is None:
            return 'parity'
    return '-'


def machine():
    t0 = time.monotonic()
    m = eye()
    ids = tokens(m)
    other = backwards(m)
    assert ids==other
    checks = validate(m,ids)
    out = []
    for name,group,pairs in premises():
        for mode,rotate,pinned in it.product('CT',(False,True),(False,True)):
            def why(d):
                return exact(list(equations(comparisons(pairs,d),ids,mode,rotate,pinned)))
            first = boundary(43,lambda d:why(d)!='-')
            for d in (first-1,first):
                if 0<=d<=43:
                    assert dense(pairs,d,other,mode,rotate,pinned)==why(d)
            out.append((name,group,mode,int(rotate),int(pinned),first,why(first-1) if first else '-'))
        print(name,group,round(time.monotonic()-t0,3),flush=True)
    with (OUT/'machine.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout group k U tail first previous'.split())
        wr.writerows(out)
    dump('machine.json',{'rank_checks':checks,'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    machine()
