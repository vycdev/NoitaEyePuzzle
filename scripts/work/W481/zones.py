"""Variable padding widths. No search for decryption keys."""
import time, json
from collections import Counter
import screen as sc
import replay
from inventory import frontier, dual


def endpoint_distances(Y,H):
    dist = {v:[] for v in sc.K}
    endpoints = [Counter(),Counter()]
    for x,g in zip(Y,H):
        n = len(x)
        for j,v in enumerate(reversed(x[24:])):
            dist[v].append(min((min(j-(n-b),n-a-1-j)+1 for a,b in g if n-b<=j<n-a),
                               default=float('inf')))
            for c,idx in zip(endpoints,(0,1)):
                if any(j==(n-a-1,n-b)[idx] for a,b in g):
                    c[v]+=1
    return dist,endpoints


def main():
    start = time.perf_counter()
    X,G,chart = sc.load()
    Y,H,_ = replay.inputs()
    out = {}
    for groups in (G,H):
        groups.append([a+b for a,b in zip(*groups)])
    for name,g,h in zip(('row','atlas','union'),G,H):
        dist,verify = endpoint_distances(Y,h)
        ends = [Counter(x[j] for x,line in zip(X,g) for j in sc.roles(line)[idx]) for idx in (0,1)]
        assert verify==ends
        need = [(sum(e.values())+1)//2 for e in ends]
        bounds = [sorted(max(dist[v]) for v in e.elements())[k-1] for k,e in zip(need,ends)]
        first = [math_inf,math_inf]
        rows = []
        for w in range(1,1+max(b-a for line in g for a,b in line)):
            outside,inside = Counter(),Counter()
            for x,line in zip(X,g):
                zone = {j for a,b in line for j in range(a,b) if j<a+w or j>=b-w}
                inside.update(x[j] for j in zone)
                outside.update(x[j] for j in range(24,len(x)) if j not in zone)
            reserved = inside.keys()-outside.keys()
            assert reserved=={v for v in dist if dist[v] and max(dist[v])<=w}
            covered = [sum(e[v] for v in reserved) for e in ends]
            costs = []
            for j,(e,k) in enumerate(zip(ends,need)):
                if covered[j]>=k:
                    first[j] = min(first[j],w)
                cost = frontier([(e[v],outside[v]) for v in e])[k]
                assert cost==dual([(e[v],sum(x>w for x in dist[v])) for v in e])[k]
                costs.append(cost)
            if w<=7:
                rows.append(dict(width=w,zone=sum(inside.values()),reserved=sorted(chart[v] for v in reserved),
                                 covered=covered,cost=costs))
        assert first==bounds
        out[name] = dict(need=need,first=[v if v!=math_inf else None for v in first],rows=rows)
        print(name,need,first,[(z['width'],z['zone'],z['reserved'],z['covered'],z['cost']) for z in rows])
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (sc.OUT/'zones.json').write_text(json.dumps(out)+'\n')

math_inf = float('inf')
if __name__=='__main__':
    main()
