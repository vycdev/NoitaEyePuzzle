"""Any-head SD necessary tests. No order is fitted.

A tail read is known. A head read is an index in 0..73 less an unknown
unit bit (zero for a tail predecessor). Head indices are distinct.
"""
import csv
from collections import Counter,defaultdict
from itertools import product
import time
from inputs726 import eye, dump, OUT
from universal import premises, comparisons, other_rows, FIXED, TAIL
from check726 import eliminate
from extend import boundary


def known(m,e):
    i,c = e
    x,p = m[i][c],m[i][c-1]
    if x in FIXED:
        return FIXED[x]-(FIXED.get(p,-1)<FIXED[x])
    return None


def adjacency(m,rows):
    graph = defaultdict(set)
    for (a,c),(b,u) in rows:
        x,y = m[a][c],m[b][u]
        if x!=y:
            graph[x].add(y)
            graph[y].add(x)
    if any(len(ns)>2 for ns in graph.values()):
        return 'degree'
    todo = set(graph)
    while todo:
        x = todo.pop()
        g = [x]
        for v in g:
            for u in graph[v]:
                if u in todo:
                    todo.remove(u)
                    g.append(u)
        ends = [v for v in g if len(graph[v])==1]
        if not ends:
            return 'cycle'
        if any(v in FIXED for v in g):
            path = [ends[0]]
            for v in path:
                path.extend(graph[v]-set(path))
            assert len(g)==len(path)
            def legal(sign):
                j = next(j for j,v in enumerate(path) if v in FIXED)
                origin = FIXED[path[j]]-j*sign
                for i,v in enumerate(path):
                    t = origin+i*sign
                    if t<0 or t>82 or (t>=74 and TAIL[t-74]!=v) or (t<74 and v in FIXED):
                        return False
                return True
            if not (legal(1) or legal(-1)):
                return 'pins'
    return '-'


def independent_adj(m,rows):
    edges = {tuple(sorted((m[a][c],m[b][u]))) for (a,c),(b,u) in rows if m[a][c]!=m[b][u]}
    vs = {v for e in edges for v in e}
    # A finite connected graph with maximum degree <=2 and fewer edges
    # than vertices is a path. Test pinned distances on each component.
    if any(sum(v in e for e in edges)>2 for v in vs):
        return True
    while vs:
        s = vs.pop()
        g = {s}
        while True:
            nxt = g | {v for e in edges if g.intersection(e) for v in e}
            if nxt==g:
                break
            g = nxt
        vs -= g
        if sum(x in g for x,y in edges)>=len(g):
            return True
        pins = g.intersection(TAIL)
        if pins:
            start = next(iter(pins))
            work = [(start,None,TAIL.index(start)+74)]
            # Verify either orientation using only distances along the two arms.
            sides = [b if a==start else a for a,b in edges if start in (a,b)]
            def ok(step):
                for i,u in enumerate(sides):
                    t = work[0][2]
                    prev = start
                    while u!=None:
                        t += step*(-1)**i
                        if u in TAIL:
                            if t!=74+TAIL.index(u):
                                return False
                        elif t not in range(74):
                            return False
                        prev,u = u,next((a+b-u for a,b in edges if u in (a,b) and prev not in (a,b)),None)
                return True
            if not any(map(ok,(-1,1))):
                return True
    return False


def short(rows,mode):
    graph = defaultdict(list)
    for a,b in rows:
        if mode=='C' or a[1]==b[1]:
            yield [(a,b)]
        else:
            graph[a[1]].append((a,b))
            graph[b[1]].append((b,a))
    def walk(v,history,path):
        for a,b in graph[v]:
            t = b[1]
            if t==history[0]:
                if path[0]<(b,a):
                    yield path+[(a,b)]
            elif t>history[0] and t not in history and len(path)<3:
                yield from walk(t,history+[t],path+[(a,b)])
    for u in graph:
        yield from walk(u,[u],[])


def interval(m,path):
    coeff = Counter()
    lo = hi = 0
    for pair in path:
        for sign,(i,c) in zip((1,-1),pair):
            val = known(m,(i,c))
            if val!=None:
                lo += val*sign
                hi += val*sign
            else:
                coeff[m[i][c]] += sign
                if m[i][c-1] not in FIXED:
                    lo -= int(sign==1)
                    hi += int(sign==-1)
    terms = sorted(x for x in coeff.values() if x)
    if not terms:
        return not any(x%82==0 for x in range(lo,hi+1))
    if terms==[-1,1]:
        return lo==hi and lo%82==0
    if terms in ([-1],[1]):
        return not any((r+terms[0]*i)%82==0 for i in range(74) for r in range(lo,hi+1))
    return False


def verify(m,path,mode,allowed):
    assert all(frozenset(pair) in allowed for pair in path)
    if mode=='T':
        assert Counter(a[1] for a,b in path)==Counter(b[1] for a,b in path)
    free = defaultdict(int)
    residues = {0}
    for a,b in path:
        for (i,c),sign in [(a,1),(b,-1)]:
            x,y = m[i][c],m[i][c-1]
            if x in TAIL:
                contrib = {73+TAIL.index(x)+int(y in TAIL and TAIL.index(x)<TAIL.index(y))}
            else:
                free[x] += sign
                contrib = {0} if y in TAIL else {-1,0}
            residues = {(r+sign*z)%82 for r in residues for z in contrib}
    factors = [v for v in free.values() if v]
    assert len(factors)<=2
    for pos in product(range(74),repeat=len(factors)):
        if len(set(pos))<len(pos):
            continue
        x = sum(c*z for c,z in zip(factors,pos))
        assert not any((x+r)%2==0 and (x+r)%41==0 for r in residues)


def check(m,pairs,d,mode,replay=False):
    rows = list(comparisons(pairs,d))
    forced = [(a[1] if mode=='T' else 0,b[1] if mode=='T' else 0,known(m,a)-known(m,b))
              for a,b in rows if known(m,a)!=None and known(m,b)!=None]
    if any(eliminate(forced,p) is None for p in (2,41)):
        if replay:
            # Explicit alternate tail ranks and independent difference propagation.
            from closure import Clock
            deck = [x for x in range(83) if x not in TAIL]+TAIL
            def rr(v):
                i,c = v
                return [x for x in deck if x!=m[i][c-1]].index(m[i][c])
            clk = Clock(137,mode,82)
            assert any(clk.add(a[1],b[1],rr(a)-rr(b)) for a,b in reversed(rows)
                       if all(m[i][c] in TAIL for i,c in [a,b]))
        return 'pinsOnly',[]
    if mode=='C':
        reason = adjacency(m,rows)
        if reason!='-':
            if replay:
                assert independent_adj(m,rows)
            return reason,[]
    for path in short(rows,mode):
        if interval(m,path):
            if replay:
                verify(m,path,mode,{frozenset(pair) for pair in rows})
            return 'signed',path
    return '-',[]


def main():
    t0 = time.monotonic()
    m = eye()
    out = []
    for name,g,pairs in premises():
        for mode in 'CT':
            first = boundary(43,lambda d:check(m,pairs,d,mode)[0]!='-')
            reason,path = '-',[]
            if first:
                d = first-1
                # Check that every virtual row is implied by the independent
                # d+1 grouping, even when it is a transitive comparison.
                from check726 import Partition
                q = Partition({v for pair in pairs for v in pair})
                for a,b in other_rows(pairs,d):
                    q.combine(a,b)
                assert all(q.block[a] is q.block[b] for a,b in comparisons(pairs,d))
                reason,path = check(m,pairs,d,mode,True)
                assert reason!='-'
            out.append((name,g,mode,first,reason,' '.join(f'{a}.{u}-{b}.{v}' for (a,u),(b,v) in path)))
        print(name,g,round(time.monotonic()-t0,3),flush=True)
    with (OUT/'deletion.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout group k first previous witness'.split())
        wr.writerows(out)
    dump('deletion.json',{'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    main()
