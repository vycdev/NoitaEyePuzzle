"""Path and Hall obstructions independent of the wire chart."""
import itertools
import time
from marker import A, LENGTHS, MENU, books, circle, data, save
from collections import deque


def graph(packet,d):
    e = set()
    for b in packet:
        q = [None]*7
        for t,y in enumerate(b):
            p = q[int(d[t%4])-1]
            if p is not None:
                e.add((p,y))
            q = q[1:]+[y]
    check = {(row[i],y) for row in packet for t,y in enumerate(row)
             for i in [t-8+int(d[t%4])] if i>=0}
    assert e==check
    return e


def rotate(mask,k,n):
    k %= n
    return ((mask<<k)|(mask>>(n-k)))&((1<<n)-1)


def spread(mask,a,b,n):
    # Minkowski sum with [-a,b], deleting zero for different endpoints.
    def stretch(x,size):
        length = 1
        while length<size:
            h = min(length,size-length)
            x |= rotate(x,h,n)
            length += h
        return x
    return ((stretch(rotate(mask,-a,n),a) if a else 0) |
            (stretch(rotate(mask,1,n),b) if b else 0))


def hall(sets):
    owner = {}
    def place(i):
        if i in seen:
            return False
        seen.add(i)
        x = sets[i]
        while x:
            bit = x&-x
            x -= bit
            if bit not in owner or place(owner[bit]):
                owner[bit] = i
                return True
        return False
    for j in sorted(range(len(sets)),key=lambda i:bin(sets[i]).count('1')):
        seen = set()
        if not place(j):
            return sorted(seen)


def screen(e,a,b,n=83):
    adj = [[] for _ in range(n)]
    for u,v in sorted(e):
        if u!=v:
            adj[u].append((v,True))
            adj[v].append((u,False))
    full = (1<<n)-1
    cache = {}
    for root in sorted(range(n),key=lambda j:-len(adj[j])):
        sets = [full-1]*n
        sets[root] = 1
        q = deque([root])
        while q:
            u = q.popleft()
            if not sets[u]:
                return [root,[u]]
            for v,forward in adj[u]:
                key = sets[u],forward
                if key not in cache:
                    cache[key] = (spread(sets[u],a,b,n) if forward else spread(sets[u],b,a,n))
                changed = sets[v]&cache[key]
                if changed!=sets[v]:
                    sets[v] = changed
                    q.append(v)
        witness = hall(sets)
        if witness:
            return [root,witness]


def verify(e,a,b,cert,n=83):
    root,subset = cert
    assert len(subset)==len(set(subset))
    sets = [set(range(1,n)) for _ in range(n)]
    sets[root] = {0}
    steps = [i%n for i in range(-a,b+1) if i]
    arcs = [(x,y,steps) for x,y in e if x!=y]+[(y,x,[-i for i in steps]) for x,y in e if x!=y]
    allowed = {}
    for sweep in range(n*n+1):
        changed = False
        for x,y,inc in arcs:
            key = frozenset(sets[x]),inc[0] if inc else 0,inc[-1] if inc else 0
            if key not in allowed:
                domain = set()
                for v in sets[x]:
                    domain.update((v+i)%n for i in inc)
                    if len(domain)==n:
                        break
                allowed[key] = domain
            z = sets[y]&allowed[key]
            if z!=sets[y]:
                changed = True
                sets[y] = z
        if len(set.union(*(sets[i] for i in subset)))<len(subset):
            return
        assert changed
    raise AssertionError()


def checks():
    n = 5
    pairs = [(0,1),(0,2),(1,3),(3,2),(2,0),(3,4),(1,4),(4,2)]
    rejects = 0
    for mask in range(256):
        e = {p for j,p in enumerate(pairs) if (mask>>j)&1}
        for a,b in [(0,1),(1,1),(1,2)]:
            c = screen(e,a,b,n)
            if c:
                verify(e,a,b,c,n)
                rejects += 1
                assert not any(all((v[y]-v[x]+a)%n<=a+b for x,y in e)
                               for v in itertools.permutations(range(n)))
    print('tiny rejected',rejects)
    for lang,texts in books():
        packet = [list(map(A.index,s[:n-1])) for s,n in zip(texts,LENGTHS)]
        for m in MENU[:48]:
            w = [circle(m,s,True)[0] for s in packet]
            e = graph(w,m[2])
            if m[1]=='x':
                assert all(y<59 for _,y in e)
            else:
                assert all((y-x)%83<30 for x,y in e)
                assert screen(e,0,29) is None


def main():
    start = time.perf_counter()
    checks()
    w = data()[2]
    print('checks',time.perf_counter()-start,flush=True)
    graphs = {d:graph(w,d) for _,_,d in MENU[:24]}
    counts = [[d,len(e),sum(u==v for u,v in e),sum(u<v and (v,u) in e for u,v in e),
               len({v for _,v in e})] for d,e in graphs.items()]
    print('tails',len({v for p in w for v in p[7:]}),counts[0],min(r[-1] for r in counts))
    assert all(r[2] for r in counts)
    save('graph.json',counts)
    for width in range(30,84):
        failures,openings = [],[]
        for d,e in graphs.items():
            for a in range(width):
                b = width-1-a
                if b<a: # reverse every displacement by negating the chart
                    continue
                c = screen(e,a,b)
                if c:
                    failures.append([d,a,b,c])
                else:
                    openings.append([d,a,b])
        save('hall%d.json'%width,[failures,openings])
        print(width,len(failures),len(openings),openings[:3],time.perf_counter()-start,flush=True)
        for d,a,b,c in failures:
            verify(graphs[d],a,b,c)
        if openings:
            break
    print('verified',time.perf_counter()-start)


if __name__=='__main__':
    main()
