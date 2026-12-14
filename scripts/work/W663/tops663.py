"""Dual end search for the ceiling and uniform mass of its ties."""
from trial663 import Counter, detail, inputs, gaps, math, time, save, OUT, json, w
from collections import defaultdict, deque
from itertools import product
from fractions import Fraction


def distances(arcs,v):
    d={v:0}
    q=deque([v])
    while q:
        u=q.popleft()
        for z in arcs[u]:
            if z not in d:
                q.append(z)
                d[z]=d[u]+1
    return d


def complete(left,start,end,counter):
    stack=[start]
    edges=defaultdict(list)
    for (a,b),m in left.items():
        edges[a].extend([b]*m)
    trail=[]
    while stack:
        u=stack[-1]
        if edges[u]:
            stack.append(edges[u].pop())
        else:
            trail.append(stack.pop())
    if len(trail)!=1+sum(left.values()): return 0
    trail.reverse()
    assert trail[0]==start and trail[-1]==end and Counter(zip(trail,trail[1:]))==+left
    return counter(trail)


def ceiling(s,limit=1000000,counter=w.support.count):
    m=len(s)-1
    left=Counter(zip(s,s[1:]))
    targets=frozenset(e for e,n in left.items() if n>1)
    r=len(targets)
    assert r>0
    adj=[defaultdict(list),defaultdict(list)]
    for a,b in left:
        adj[0][a].append(b)
        adj[1][b].append(a)
    d=[{e:distances(adj[1-i],e[i]) for e in targets} for i in range(2)]
    nodes=0
    best=m
    mass=0
    # In a common-cut solution the two stopped scans never share an arc.
    # Each step must pay one unit per target still missing AFTER that step.
    def visit(side,u,missing,cost,endpoint):
        nonlocal best,mass,nodes
        nodes+=1
        if nodes>limit: raise OverflowError
        if not missing:
            if side==0:
                visit(1,s[-1],targets,cost,u)
            else:
                n=complete(left,endpoint,u,counter)
                if n:
                    if cost<best: best,mass=cost,0
                    mass+=n
            return
        moves=[]
        for v in adj[side][u]:
            e=(v,u) if side else (u,v)
            if left[e]<=0 or (side==0 and left[e]==1 and e in targets): continue
            todo=missing-{e}
            nc=cost+len(todo)
            lb=nc+sum(d[side][t].get(v,m+1) for t in todo)
            if not side: lb+=suffix_bound
            if lb<=best: moves.append((lb,v,e,todo,nc))
        for lb,v,e,todo,nc in sorted(moves):
            if lb>best: break
            left[e]-=1
            visit(side,v,todo,nc,endpoint)
            left[e]+=1
    suffix_bound=sum(d[1][t][s[-1]] for t in targets)
    try:
        visit(0,s[0],targets,0,None)
    except OverflowError:
        return dict(nodes=nodes,cap=True)
    # Disjoint intervals give at most m-2 for their two gaps together.
    if not mass or (r>=2 and best>=m):
        return dict(nodes=nodes,disjoint=True)
    return dict(nodes=nodes,top=r*(m-1)-best,mass=mass)


def audit():
    n=skip=0
    for s in product(range(3),repeat=9):
        if not all(a!=b for a,b in zip(s,s[1:])) or not detail(s):continue
        row=ceiling(s)
        h=Counter(map(gaps,w.old.exact(s)))
        if 'mass' not in row:
            assert max(h)<=(len(s)-2)*len(detail(s))-len(s)+1
            skip+=1
            continue
        assert (max(h),h[max(h)])==(row['top'],row['mass'])
        n+=1
    return dict(exact=n,fallback=skip)


def packet(seq,law):
    from policies663 import prob
    mass=Fraction(1)
    rows=[]
    for a in law['spans']:
        j=a['index']
        t=ceiling(seq[j])
        if 'mass' in t and 'hist' in a:
            assert [t['top'],t['mass']]==a['hist'][-1]
        if 'mass' not in t and 'hist' in a:
            t['top'],t['mass']=a['hist'][-1]
            t['fallback']=True
        t.update(index=j,size=a['size'],selected=a['observed'])
        rows.append(t)
        if 'mass' in t: mass*=Fraction(t['mass'],a['size'])
    if any('mass' not in t for t in rows): return dict(rows=rows,unresolved=True)
    return dict(rows=rows,mass=str(mass),at_top=all(t['top']==t['selected'] for t in rows),
                oracle=prob(mass.numerator,mass.denominator,199),
                reach=1-(1-float(mass))**256)


if __name__=='__main__':
    start=time.monotonic()
    obs,draw,_=inputs()
    a=json.loads((OUT/'conditional.json').read_text())
    res=dict(audit=audit(),eye=packet(obs,json.loads((OUT/'exact.json').read_text())['eye']))
    for arm,source in [('pos','base'),('neg','neg')]:
        res[arm]=[packet(draw(source,i),p) for i,p in enumerate(a[arm])]
        for i,p in enumerate(res[arm]):
            if p['rows']: print(arm,i,p,flush=True)
    res.update(seconds=time.monotonic()-start)
    save('tops',res)
