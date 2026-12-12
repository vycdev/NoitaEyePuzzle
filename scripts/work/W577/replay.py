"""Recompute equality sets, slicing gaps and joins without a hit index."""
import csv
from collections import Counter
import json
from itertools import groupby,product
from time import perf_counter
from scan import OUT,ROOT,plant,rng,shuffled,text,WORDS

def raw():
    d = {}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for row in csv.DictReader(f):
            v = d.setdefault(row['message'],[])
            assert len(v)==int(row['index'])
            if len(v)==0:
                v.append(None)
            elif int(row['index']):
                v.append(int(row['digits_base5'],5))
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    values = sorted({c for v in d.values() for c in v[1:]})
    return [bytes(values.index(x) for x in d[name][1:]) for name in names]


def pairset(x):
    return tuple((i,j) for j in range(len(x)) for i in range(j) if x[i]==x[j])


def spelling(words,m,s):
    line = (' '*s).join(w.title() if m else w for w in words)
    return [(c,k%2) for c,g in groupby(line) for k,_ in enumerate(g)]


def replay(packet,words=WORDS,east=False):
    good = {}
    pairs = []
    sizes = Counter()
    for m,s in product(range(2),repeat=2):
        t = spelling(words,m,s)
        pattern = pairset(t)
        good[m,s] = set()
        for j,y in enumerate(packet):
            for i in range(1,len(y)+1-len(t)):
                if pairset(y[i:i+len(t)])==pattern:
                    good[m,s].add((j,i))
    for m,a,b in product(range(2),repeat=3):
        t = spelling(words,m,a)
        u = spelling(words,m,b)
        p,q = pairset(t),pairset(u)
        n,k = len(t),len(u)
        def check(j,i,g,left,right):
            assert len(left)==n and len(right)==k
            sizes[g] += 1
            if pairset(left)==p and pairset(right)==q:
                pairs.append([m,a,b,g,j,i])
        for j,y in enumerate(packet):
            if not east:
                for g in range(2):
                    for i in range(1,len(y)-n-k-g+1):
                        z = y[i:i+n+k+g]
                        check(j,i,g,z[:n],z[-k:])
            if east and (j%2 or j==8) or not east and j==8:
                continue
            check(j,len(y)-n,2,y[-n:],packet[j+1+int(east)][1:k+1])
    return {f'{m}{a}':list(map(list,sorted(v))) for (m,a),v in good.items()}, sorted(pairs),sizes


def pair_index(packet):
    # Each equality pair belongs to exactly those windows that contain its endpoints.
    out = {}
    for j,y in enumerate(packet):
        prev = {}
        pairs = [[] for _ in y]
        for end in range(1,len(y)):
            for start in prev.setdefault(y[end],[]):
                for i in range(max(1,end-24),min(len(y)-22,start)+1):
                    pairs[i].append((start-i,end-i))
            prev[y[end]].append(end)
        for n in (22,25):
            for i in range(1,len(y)-n+1):
                key = n,tuple(z for z in pairs[i] if z[1]<n)
                out.setdefault(key,set()).add((j,i))
    return out


def counts(y,index,words):
    singles = total = 0
    for m in range(2):
        sets = {}
        for s in range(2):
            t = spelling(words,m,s)
            sets[len(t)] = index.get((len(t),pairset(t)),set())
            singles += len(sets[len(t)])
        for n,k in product(sets,repeat=2):
            for j,i in sets[k]:
                total += ((j,i-n) in sets[n])+((j,i-n-1) in sets[n])
                if i==1 and j>0:
                    total += (j-1,len(y[j-1])-n) in sets[n]
    return total,singles


def verify(y,record,arm,n):
    single,hits,sizes = replay(y)
    assert hits==sorted(record['hits']) and single==record['single']
    data = pair_index(y)
    assert counts(y,data,WORDS)==(len(hits),sum(map(len,single.values())))
    for tag in ('text','N1'):
        dist = Counter()
        for r in range(n):
            g = rng(tag+arm,r)
            if tag=='N1':
                z = shuffled(y,g)
                dist[counts(z,pair_index(z),WORDS)] += 1
            else:
                w = text(g)
                assert [len(v) for v in w]==[5,5,8,4] and sorted(''.join(w))==sorted(''.join(WORDS))
                dist[counts(y,data,w)] += 1
        assert sorted([i,j,k] for (i,j),k in dist.items())==record[tag]['pair_single_freq']
    return sizes


def main():
    start = perf_counter()
    y = raw()
    rec = json.loads((OUT/'scan.json').read_text())
    sizes = verify(y,rec['eye'],'',999)
    for r,test in enumerate(rec['calibration']):
        key,p,b,swap = plant(y,r)
        assert list(key)==test['key'] and list(swap)==test['swap']
        assert verify(p,test['pos'],f'-pos-{r}',199)==sizes
        assert verify(b,test['neg'],f'-neg-{r}',199)==sizes
    report = dict(sizes=sizes,singles={n:sum(len(x)-n for x in y) for n in (22,25)},
                  packets=49,draws=2*(999+48*199),seconds=perf_counter()-start)
    print(report)
    (OUT/'replay.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
