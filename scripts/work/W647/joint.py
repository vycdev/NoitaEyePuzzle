"""D mass at the optimum. Reverse BFS and sparse determinant by integer row operations."""
from collections import Counter
import math
import time
from trial import inputs, old, rng, save
from precision import ordinary
from power647 import read, cdf, probabilities, call


def minor(graph,omit):
    # Positive diagonal, arc weights negated off-diagonal. Use an order
    # reducing single-exit rows first, without contracting any chains.
    rows = {}
    for x,adj in graph.items():
        if x not in omit:
            row = {y:-k for y,k in adj.items() if y not in omit}
            row[x] = row.get(x,0)+sum(adj.values())
            rows[x] = row
    num = den = 1
    for v in sorted(rows,key=lambda x:len(rows[x])):
        pivot = rows.pop(v)
        p = pivot.pop(v)
        assert p>0
        num *= p
        if not pivot:
            continue
        for row in rows.values():
            a = row.pop(v,0)
            if not a:
                continue
            g = math.gcd(p,a)
            u,w = p//g,a//g
            if u!=1:
                for x in row:
                    row[x] *= u
                den *= u
            for x,b in pivot.items():
                row[x] = row.get(x,0)-w*b
    assert num%den==0
    return num//den


def shortest_mass(s):
    graph = {x:{} for x in s}
    source,target = s[0],s[-1]
    if source==target:
        return 1,1,1
    for x,y in zip(s,s[1:]):
        graph[x][y] = graph[x].get(y,0)+1
    # BFS through the last layer that could contribute a shortest path.
    pred = {source:[]}
    level = {source:1}
    q = [source]
    for v in q:
        if target in level and level[v]>=level[target]:
            break
        for u,w in graph[v].items():
            if u not in level:
                level[u] = 1+level[v]
                pred[u] = []
                q.append(u)
            if level[u]==level[v]+1:
                pred[u].append((v,w))
    def count(v,vertices):
        if v==source:
            return minor(graph,vertices)
        return sum(w*count(u,vertices|{u}) for u,w in pred[v])
    num = count(target,{target})
    den = minor(graph,{target})
    assert 0<num<=den
    return level[target],num,den


def optimum(packet,reference=None):
    sizes = 0
    n = d = 1
    sel = 1.
    for i,s in enumerate(packet):
        k,a,b = shortest_mass(s)
        if reference:
            v,w = reference[i]['mass'][0]
            assert v==k and w*b==a*reference[i]['trees']
        sizes += k
        n *= a
        d *= b
        sel *= 1-((b-a)/b)**64
    return sizes,n/d,sel


def main():
    start = time.monotonic()
    obs,draw,runs = inputs()
    graphs = read('exact')
    for arm in ('eye','base','neg'):
        for i,row in enumerate(graphs[arm]):
            packet = obs if arm=='eye' else draw(rng(arm,i))
            optimum(packet,row)
    print('original graph checks passed',flush=True)
    F = cdf(dict(read('ordinary')['hist']))
    x,mask,_ = old.load()
    hist = Counter()
    B = [199,999,0]
    stats = {b:[0.]*5 for b in B}
    n = 19999
    for i in range(n):
        y = ordinary(x,mask,rng('precision',i))
        t,q,hit = optimum([y[p][a:b] for p,a,b in runs])
        hist[t] += 1
        p = F(t)
        for b in B:
            m,d,c = probabilities(p,q,b) if b else (p<=.05,q<=.05,call(p,q))
            for j,u in enumerate([m,d,c,hit*c,hit]):
                stats[b][j] += u/n
        if (i+1)%2000==0:
            print(i+1,time.monotonic()-start,flush=True)
    ref = Counter()
    for a,b,v in read('floors')['joint']:
        ref[b] += v
    assert ref==hist
    print(stats)
    save('joint',dict(stats=stats,seconds=time.monotonic()-start))


if __name__ == '__main__':
    main()
