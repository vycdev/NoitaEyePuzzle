"""Minimum stalls or wrong outputs with the opening signs fixed."""
from collections import Counter
from itertools import chain, groupby
import json
import time
import header as h
import tree


def costs(rows, check=False):
    symbols = sorted(set(chain.from_iterable(rows))-set(h.HEAD))
    pos = []
    for r in rows:
        loc = {x:[] for x in symbols+h_list}
        for j,x in enumerate(r):
            loc[x].append(j)
        pos.append(loc)
    eligible = [b for b in symbols if sum(bool(l[b]) for l in pos)>=3]
    scores = []
    for a in h.HEAD:
        data = {}
        for b in eligible:
            stall = wrong = min_stall = min_wrong = 0
            for loc in pos:
                left,right = loc[a],loc[b]
                n,m = len(left),len(right)
                min_stall += max(0,n-m-1,m-n)
                min_wrong += abs(n-(n+m+1)//2)
                if not m:
                    stall += n-1
                    wrong += n//2
                    continue
                prev = None
                for j,i in enumerate(sorted(left+right)):
                    first = i in left
                    stall += prev == first
                    wrong += first == (j%2)
                    prev = first
            if check:
                seq = [[x for x in r if x in (a,b)] for r in rows]
                assert stall == sum(len(s)-len(list(groupby(s))) for s in seq)
                assert wrong == sum(s[::2].count(b)+s[1::2].count(a) for s in seq)
                assert stall >= min_stall and wrong >= min_wrong
            data[b] = stall,wrong,min_stall,min_wrong
        scores.append(data)
    return scores


h_list = list(h.HEAD)


def best(rows, check=False):
    l,r = costs(rows,check)
    out = []
    for j in range(4 if check else 2):
        ranked = sorted((v[j],k) for k,v in r.items())
        low = 10**6
        pairs = []
        for x,v in l.items():
            for value,y in ranked:
                if value+v[j] > low:
                    break
                if x==y:
                    continue
                if value+v[j] < low:
                    low = value+v[j]
                    pairs = []
                pairs.append((x,y))
        if check:
            allpairs = {(x,y):l[x][j]+r[y][j] for x in l for y in r if x!=y}
            assert low == min(allpairs.values())
            assert sorted(pairs)==sorted(k for k,v in allpairs.items() if v==low)
        out.append((low,pairs))
    return out,(l,r)


def compare(obs, reference):
    tails = [(1+sum(s[j]<=obs[j] for s in reference))/(len(reference)+1) for j in range(2)]
    adj = [min(1,max(min(tails)*2,t)) for t in tails]
    return dict(raw=tails,holm=adj,flag=min(adj)<=.05)


def arms(rows, i):
    g = h.rng('sparse',i)
    alphabet = sorted(set(chain.from_iterable(rows))-set(h.HEAD))
    partners = tuple(g.sample(alphabet,2))
    rest = sorted(set(alphabet)-set(partners))
    candidates = [[j for j,r in enumerate(rows) if r.count(a)>1] for a in h.HEAD]
    swaps = [g.choice(c) for c in candidates]
    packets = [[],[],[]]
    for j,r in enumerate(rows):
        counts = [2*(r.count(a)-1) for a in h.HEAD]
        n = sum(counts)
        sites = [k+x for k,x in enumerate(sorted(g.sample(range(3,len(r)-n+1),n)))]
        g.shuffle(sites)
        base = list(h.HEAD)
        while len(base)<len(r):
            x = g.choice(rest)
            if x!=base[-1]:
                base.append(x)
        draws = [list(base) for _ in packets]
        for t,(a,b,loc) in enumerate(zip(h.HEAD,partners,[sites[:counts[0]],sites[counts[0]:]])):
            exact = [b,a]*(counts[t]//2)
            altered = exact.copy()
            if swaps[t]==j:
                k = g.randrange(len(exact)-1)
                altered[k:k+2] = altered[k:k+2][::-1]
            for q,v in zip(draws,[exact,altered,g.sample(exact,len(exact))]):
                for k,x in zip(sorted(loc),v):
                    q[k] = x
        for packet,q in zip(packets,draws):
            assert all(x!=y for x,y in zip(q,q[1:]))
            assert sorted(q)==sorted(draws[0])
            packet.append(tuple(q))
    return partners,packets


def calibration(rows):
    results = []
    for i in range(64):
        truth,packets = arms(rows,i)
        reference = [tuple(v[0] for v in best(h.shuffled(packets[0],h.rng(f'sparseN{i}',j)))[0])
                     for j in range(99)]
        cases = []
        for q in packets:
            b,_ = best(q,True)
            values = [v for v,pairs in b[:2]]
            cases.append([int(compare(values,reference)['flag']),int(truth in b[0][1]),int(truth in b[1][1]),*values])
        assert cases[0][1:] == [1,1,0,0]
        results.append(cases)
    return [[sum(col) for col in zip(*arm)] for arm in zip(*results)]


def main():
    start = time.perf_counter()
    rows,_,_ = h.inputs()
    b,(l,r) = best(rows,True)
    obs = [v for v,pairs in b]
    out = dict(eye=[dict(value=v,ties=len(pairs),pairs=sorted(pairs),
                         example=[l[min(pairs)[0]],r[min(pairs)[1]]]) for v,pairs in b])
    print([(x['value'],x['ties'],min(x['pairs']),x['example']) for x in out['eye']],flush=True)
    fixed = [set(range(max(ds))) for ds in h.heads(rows)]
    distances = tree.distances(rows)
    for arm in ('N','tree'):
        reference = []
        for i in range(999):
            g = h.rng(arm,i)
            while True:
                q = h.shuffled(rows,g,None if arm=='N' else fixed)
                if arm=='N' or tree.distances(q)==distances:
                    break
            b,_ = best(q,i<8)
            reference.append([v for v,pairs in b[:2]])
        out[arm] = compare(obs,reference)
        out[arm]['hist'] = [Counter(c) for c in zip(*reference)]
        print(arm,out[arm],flush=True)
    out['control'] = calibration(rows)
    out['seconds'] = time.perf_counter()-start
    print(out['control'],out['seconds'])
    (h.OUT/'departures.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__ == '__main__':
    main()
