from collections import Counter
import itertools
import json
import time
from marker import OUT, data, save
from collections import defaultdict


def trie(w):
    splits = []
    for t,col in enumerate(zip(*w)):
        children = defaultdict(set)
        for p,c in zip(w,col):
            children[tuple(p[:t])].add(c)
        splits.extend((t,sorted(g)) for g in children.values() if len(g)>1)
    passed = []
    for a in range(1,83):
        if all(any(all((a*y-j)%83<30 for y in g) for j in range(83)) for t,g in splits):
            passed.append(a)
    return splits,passed


def columns(w,a,width,n):
    # Represent columns by last-panel differences, explicitly try every
    # value of the reference panel in the source interval.
    offsets = [sum(1<<j for j in range(width) if (k+j)%83<width) for k in range(83)]
    sources,prior = [],[(0,)*8]
    for t in range(n):
        wire = tuple(a*(p[t]-w[-1][t])%83 for p in w[:-1])
        valid = set()
        for parent in itertools.chain(prior,*sources):
            mask = (1<<width)-1
            v = []
            for b,c in zip(wire,parent):
                delta = (b-c)%83
                mask &= offsets[delta]
                if not mask:
                    break
                v.append(delta)
            if mask:
                valid.add(tuple(v))
        yield len(valid)
        if not valid:
            break
        prior.append(wire)
        sources.append(valid)


def verify(w):
    data = json.loads((OUT/'exceptions.json').read_text())
    for d,xcost,*runs in data:
        pairs = Counter()
        deg = Counter()
        for i,p in enumerate(w):
            q = [None]*7
            for t,y in enumerate(p):
                j = q[int(d[t%4])-1]
                if j is not None:
                    pairs[p[j],y] += 1
                    deg[i,j] += 1
                    deg[i,t] += 1
                q.pop(0)
                q.append(t)
        counts = [sum(pairs[u,v] for u in range(83)) for v in range(83)]
        need = sum(sorted(counts)[:24])
        assert need==xcost[0] and sum(sorted(deg.values(),reverse=True)[:xcost[-1]-1])<need
        P = [{u for u in range(83) if (u,v) in pairs} for v in range(83)]
        for mode,(_,claim,certificate) in enumerate(runs):
            weights = Counter()
            demand = 0
            for anchor,times in certificate.items():
                a = int(anchor)
                demand -= 58*1000000*times
                for b in range(83):
                    s = P[a]&P[b]
                    if b==a or not s:
                        continue
                    demand += 1000000*times
                    raw = {u:1 if mode else pairs[u,a]*pairs[u,b] for u in s}
                    for u,z in raw.items():
                        for v in (a,b):
                            weights[u,v] += times*(-((-1000000*z)//(sum(raw.values())*pairs[u,v])))
            charges = [weights[k] for k in pairs.elements()]
            assert sum(sorted(charges,reverse=True)[:claim-1])<demand


def main():
    start = time.perf_counter()
    w = data()[2]
    s,p = trie(w)
    print(s,len(p),1 in p)
    save('trie.json',[s,p])
    for width in range(30,41):
        rows = json.loads((OUT/('common%d.json'%width)).read_text())
        assert len(rows)==82
        for a,b,*sequence in rows:
            assert b==width and sequence[-1]==0
            assert list(columns(w,a,b,97))==sequence
    verify(w)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
