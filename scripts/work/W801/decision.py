"""Two exact tests. Bit k in a policy result means k=0 ordinary or k=1 skip."""
from model import *

def relation(rows, pos, size):
    # At t with y observed and x earlier in the priority order, the only
    # explanation for their co-membership is a more recent x.
    graph = [((1<<size)-1) ^ (1<<i) for i in range(size)]
    for row in rows:
        last = [-1]*size
        for t,y in enumerate(row):
            h = pos[t]
            for x in list(members(graph[y])):
                if h[x]<h[y] and last[x]<=last[y]:
                    graph[y] ^= 1<<x
                    graph[x] ^= 1<<y
            last[y] = t
    return graph

def cliques(graph):
    def visit(s,choices):
        while choices:
            v = choices & -choices
            choices ^= v
            if s:yield s|v
            yield from visit(s|v,choices & graph[v.bit_length()-1])
    yield from visit(0,(1<<len(graph))-1)

def legality(rows, pos, g):
    # Project onto a single group as in W747/rings.py, but choose the
    # priority minimum, excluding the previous print in the skip case.
    group = set(members(g))
    allowed = 3
    if len(group)==1:return allowed
    for row in rows:
        prev = None
        for t,y in enumerate(row):
            if y not in group:continue
            if y==prev:allowed &= 1
            for x in group:
                if pos[t][x]<pos[t][y]:
                    allowed &= 2 if x==prev else 0
            if not allowed:return 0
            prev = y
    return allowed

def independent(rows,order,size):
    # Keep every event for a rank, including priority prefix and
    # recency order. No pruning by previously determined pair failures.
    events = [[] for _ in range(size)]
    bad = [0]*size
    for row in rows:
        last = [-1]*size
        for t,y in enumerate(row):
            above = 0
            for x in order[t]:
                if x==y:break
                above |= 1<<x
                if last[x]<=last[y]:
                    bad[y] |= 1<<x
            events[y].append((above,tuple(last)))
            last[y] = t
    edges = [{x for x in range(size) if x!=y and not (bad[x]>>y&1 or bad[y]>>x&1)} for y in range(size)]
    return edges,events

def level_sets(edges):
    # All increasing cliques by greatest vertex. Test every smaller
    # neighbour against the entire tuple before appending.
    level = [(y,) for y in range(len(edges))]
    while level:
        level = [g+(x,) for g in level for x in edges[g[-1]]
                 if x<g[-1] and all(x in edges[y] for y in g[:-1])]
        for group in level:yield mask(group)

def scan(events,g):
    group = list(members(g))
    if len(group)==1:return 3
    ordinary = skip = True
    for y in group:
        for above,last in events[y]:
            hi = above & g
            if hi:
                ordinary = False
                if hi & (hi-1):return 0
            latest = max(last[x] for x in group)
            if latest>=0 and last[y]==latest:skip=False
            if hi and (latest<0 or last[hi.bit_length()-1]!=latest):skip=False
            if not (ordinary or skip):return 0
    return int(ordinary)+2*int(skip)

def get_groups(rows,order,pos,size):
    graph = relation(rows,pos,size)
    checks = {g:legality(rows,pos,g) for g in cliques(graph)}
    edges,events = independent(rows,order,size)
    assert graph==list(map(mask,edges))
    other = {g:scan(events,g) for g in level_sets(edges)}
    assert checks==other
    return checks,graph

def cover(size,a,choices):
    # Return one witness only for physical checks. Never write it.
    @lru_cache(None)
    def fill(left,k):
        if not left:return () if k==0 else None
        if not 1<=k<=pop(left):return None
        if k==pop(left):return tuple(1<<x for x in members(left))
        live = [g for g in choices if g&left==g and pop(g)-1<=pop(left)-k]
        covered = 0
        for g in live:covered |= g
        if pop(left ^ covered)>=k:return None
        bit = left & -left
        for g in [u for u in live if u&bit]+[bit]:
            v = fill(left^g,k-1)
            if v is not None:return v+(g,)
        return None
    return fill((1<<size)-1,a)

def decisions(size,targets,checks):
    legal = [g for g,h in checks.items() if h]
    for a in targets:
        ok,union,nodes = rings_base.covers(size,a,legal,10**18)
        sol = cover(size,a,legal)
        assert ok==(sol is not None)
        yield a,sol,dict(pass_cover=ok,union=union,nodes=nodes)

def replay(rows,order,book,skip):
    assert set(pools(book))>=set(skip)
    for z in rows:
        txt = [book[y] for y in z]
        assert spell(txt,book,order,skip)==z

def as_book(size,solution,checks):
    book = [-1]*size
    skip = set()
    for i,g in enumerate(solution):
        if checks.get(g,1)==2:skip.add(i)
        for x in members(g):
            assert book[x]==-1
            book[x]=i
    assert min(book)>=0
    return tuple(book),skip

def summary(rows,order,pos,size=n,targets=widths):
    checks,graph = get_groups(rows,order,pos,size)
    rec = dict(support=len(set(it.chain(*rows))),
               incident=sum(map(bool,graph)),edges=sum(map(pop,graph))//2,
               cliques=Counter(map(pop,checks)),
               policy=Counter(f'{pop(g)}/{h}' for g,h in checks.items()),
               decisions={})
    for a,sol,r in decisions(size,targets,checks):
        rec['decisions'][a] = r
        if sol:replay(rows,order,*as_book(size,sol,checks))
    return rec
