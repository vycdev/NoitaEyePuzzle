"""Reconstruct extremizers without random draws. Audit shortest paths and probabilities."""
from collections import Counter
import math
import time
from trial import inputs, rng, score, save, erase
from power647 import read
from joint import minor


def certificate(s):
    # Bellman relaxation to terminal, and deterministic last exits.
    limit = len(s)
    potential = {x:limit for x in s}
    potential[s[-1]] = 0
    arcs = list(zip(s,s[1:]))
    for _ in range(limit):
        for x,y in arcs:
            potential[x] = min(potential[x],potential[y]+1)
    adj = {v:[] for v in s}
    for x,y in arcs:
        adj[x].append(y)
    for x in adj:
        adj[x].sort(key=lambda y:(potential[y],y))
    walk = [s[0]]
    while adj[walk[-1]]:
        walk.append(adj[walk[-1]].pop())
    return dict(walk=walk,potential=sorted(potential.items()))


def check(s,row):
    h = dict(row['potential'])
    w = row['walk']
    assert (w[0],w[-1])==(s[0],s[-1])
    assert sorted(zip(w,w[1:]))==sorted(zip(s,s[1:]))
    assert h[w[-1]]==0 and set(h)==set(w)
    assert all(h[x]-h[y]<=1 for x,y in zip(w,w[1:]))
    assert score(w)==h[s[0]]+1
    assert [h[x] for x in erase(w)]==list(reversed(range(score(w))))
    return score(w)


def reverse(s):
    incoming = {x:Counter() for x in s}
    graph = {x:Counter() for x in s}
    for x,y in zip(s,s[1:]):
        graph[x][y] += 1
        incoming[y][x] += 1
    todo = [(s[-1],{s[-1]},1)]
    counts = Counter()
    masses = Counter()
    while todo:
        y,path,k = todo.pop()
        if y==s[0]:
            counts[len(path)] += 1
            masses[len(path)] += k*minor(graph,path)
        else:
            for x,m in incoming[y].items():
                if x not in path:
                    todo.append((x,path|{x},k*m))
    return counts,masses


def polynomial(histograms):
    width = math.prod(sum(h.values()) for h in histograms).bit_length()
    product = math.prod(sum(m<<(width*k) for k,m in h.items()) for h in histograms)
    out = {}
    i = 0
    while product:
        product,m = divmod(product,1<<width)
        if m:
            out[i] = m
        i += 1
    return out


def decision(row,n):
    t = sum(len(p) for p in row['paths'])
    assert t==row['T']
    ranks = []
    for key in 'MD':
        h = row[key]['hist']
        rank = n+1-sum(j for v,j in h if v>t)
        assert sum(j for v,j in h)==n
        assert rank/(n+1)==row[key]['p']
        ranks.append(rank)
    assert (40*min(ranks)<=n+1 and 20*max(ranks)<=n+1)==row['call']


def main():
    start = time.monotonic()
    obs,draw,_ = inputs()
    graphs,controls,eye = map(read,('exact','controls','eye'))
    data = {}
    for arm in ('eye','base','neg'):
        certs = []
        for i,graph in enumerate(graphs[arm]):
            packet = obs if arm=='eye' else draw(rng(arm,i))
            rows = list(map(certificate,packet))
            certs.append(rows)
            scores = [check(s,r) for s,r in zip(packet,rows)]
            assert scores==[r['mass'][0][0] for r in graph]
            source = eye if arm=='eye' else controls['pos' if arm=='base' else 'neg'][i]
            decision(source,999 if arm=='eye' else 199)
            if arm=='base':
                assert scores==source['lengths']
            else:
                assert list(map(erase,packet))==source['paths']
        data[arm] = certs
    save('witnesses',data)
    masses = []
    for s,r in zip(obs,graphs['eye'][0]):
        count,mass = reverse(s)
        assert count==dict(r['by_size']) and mass==dict(r['mass'])
        masses.append(mass)
    assert polynomial(masses)==dict(read('power')['Dhist'])
    ordinary = read('ordinary')
    h = polynomial([dict(r['hist']) for r in ordinary['rows']])
    assert h==dict(ordinary['hist'])
    t = sum(score(s) for s in obs)
    z = sum(check(s,c) for s,c in zip(obs,data['eye'][0]))
    out = {}
    for law,dist in [('M',h),('D',polynomial(masses)),('precision',dict(read('precision')['hist']))]:
        n = sum(dist.values())
        lo = 0
        cutoff = []
        for k in range(max(dist)+1):
            lo += dist.get(k,0)
            if 20*lo<=n:
                cutoff.append(k)
        out[law] = dict(cutoff=max(cutoff),n=n,at_floor=sum(m for k,m in dist.items() if k<=z),
                        at_eye=sum(m for k,m in dist.items() if k<=t))
    out['seconds'] = time.monotonic()-start
    print({k:(v['cutoff'],v['at_floor']/v['n']) for k,v in out.items() if k!='seconds'})
    save('audit',out)


if __name__ == '__main__':
    main()
