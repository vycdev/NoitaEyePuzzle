"""CSV-only exhaustive replay and arbitrary-start screen."""
import csv, json, time, math
from collections import Counter, defaultdict
from itertools import permutations, combinations, product, chain
from screen import OUT, LABEL, rng

def read():
    raw = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            v = raw[x['message']]
            assert int(x['index'])==len(v)
            v.append(int(x['digits_base5'],5))
    return [raw[('east' if n[0]=='E' else 'west')+n[1]][2:] for n in LABEL]

def strings(b):
    return ['KOLMISILMÄN'+' '*b+x for x in ['APURI','KOIPI','SILMÄ','SYDÄN']]

def tag(s):
    out = [None]*len(s)
    for c in set(s):
        for k,j in enumerate(i for i,x in enumerate(s) if x==c):
            out[j] = c,k%2
    return out

def replay(w):
    for b in range(2):
        names = [tag(x) for x in strings(b)]
        for k in range(1,5):
            for ids in combinations(range(4),k):
                a = [names[i][j] for j in range(16+b) for i in ids]
                first = [a.index(t) for t in a]
                for d in range(25):
                    for ps in permutations(range(9),k):
                        # Compare current column to every preceding cell until conflict.
                        seen = []
                        for n,m in enumerate(first):
                            x = w[ps[n%k]][d+n//k]
                            if (m==n and x in seen) or (m!=n and x!=seen[m]):
                                break
                            seen.append(x)
                        else:
                            yield b,k,d,ids,ps,None
                            continue
                        yield b,k,d,ids,ps,n//k

def summary(w):
    hist = defaultdict(Counter)
    examples = {}
    counts = Counter()
    best = {}
    expected = set()
    for x in json.loads((OUT/'screen.json').read_text())['groups']:
        for h in x['hits']:
            ids,ps = zip(*h)
            expected.add((x['space'],len(ids),x['start'],ids,ps))
    for b,k,d,ids,ps,j in replay(w):
        key = f'{b}/{k}'
        hist[key][str(j)]+=1
        if j is None:
            expected.remove((b,k,d,ids,ps))
            counts[f'{b}/{ids[0]}']+=1
        elif j>best.get(key,-1):
            best[key]=j
            examples[key]=[d,ids,ps,j,[w[p][d+j] for p in ps]]
    assert not expected
    for b in range(2):
        for k in range(1,5):
            assert sum(hist[f'{b}/{k}'].values())==25*math.comb(4,k)*math.perm(9,k)
    return dict(first=hist,singles=counts,latest=examples)

def sig(v):
    return tuple(tuple(sorted((v[i],v[j]))) for i,j in [(2,7),(3,8),(4,6)])

def index(w):
    g = defaultdict(list)
    for p,v in enumerate(w):
        for d in range(len(v)-15):
            g[sig(v[d:d+11])].append((p,d))
    return g

def test_pairs(w,g):
    expected = {tuple(sorted((a,b))) for bucket in g.values() for a,b in combinations(bucket,2) if a[0]!=b[0]}
    for p,q in combinations(range(9),2):
        for d,e in product(range(len(w[p])-15),range(len(w[q])-15)):
            if all({w[p][d+i],w[p][d+j]}=={w[q][e+i],w[q][e+j]}
                   for i,j in [(4,6),(3,8),(2,7)]):
                expected.remove(((p,d),(q,e)))
    assert not expected

def ok(rows,carried):
    # Test the partitions directly, using no letter values outside a placement.
    used = defaultdict(set)
    owners = defaultdict(set)
    for s,x in rows:
        a = tag(s)
        if len(x)!=len(a) or any((a[i]==a[j])!=(x[i]==x[j]) for i,j in combinations(range(len(x)),2)):
            return False
        for t,y in zip(a,x):
            z = t[0] if carried else t
            used[z].add(y)
            owners[y].add(z)
    return all(len(u)<=1+carried for u in used.values()) and all(len(u)==1 for u in owners.values())

def independent(rows,carried):
    # Scan ranks by character, enforce alternation by looking back two visits.
    allx = [x for s,v in rows for x in v]
    if any(len(s)!=len(v) for s,v in rows):
        return False
    sets = []
    for c in sorted(set(''.join(s for s,v in rows))):
        seqs = [[x for t,x in zip(s,v) if c==t] for s,v in rows]
        if any(a==b for z in seqs for a,b in zip(z,z[1:])):
            return False
        if any(z[:-2]!=z[2:] for z in seqs):
            return False
        vals = set(chain.from_iterable(seqs))
        if len(vals)>2:
            return False
        if not carried and any(len(set(chain.from_iterable(z[i::2] for z in seqs)))>1 for i in (0,1)):
            return False
        sets.append(vals)
    return sum(map(len,sets))==len(set(allx))

def scan(w):
    g = index(w)
    test_pairs(w,g)
    stats = Counter()
    hits = Counter()
    sample = {}
    for bucket in g.values():
        np = len(set(p for p,d in bucket))
        stats[np]+=1
        for k in range(1,min(4,np)+1):
            for locs in permutations(bucket,k):
                if len({p for p,d in locs})!=k:
                    continue
                for ids in combinations(range(4),k):
                    for spaces in product(range(2),repeat=k):
                        rows = [(strings(b)[i],w[p][d:d+16+b]) for (p,d),i,b in zip(locs,ids,spaces)]
                        for carried in (0,1):
                            v = ok(rows,carried)
                            assert v==independent(rows,carried)
                            if v:
                                for m in ['any']+([str(spaces[0])] if len(set(spaces))==1 else []):
                                    key = f'{carried}/{k}/{m}'
                                    hits[key]+=1
                                    sample.setdefault(key,[ids,locs,spaces])
    return dict(groups=stats,hits=hits,sample=sample)

def controls():
    out = Counter()
    for i in range(24):
        r = rng('phase',i)
        symbols = [x for x in range(83) if x!=66]
        r.shuffle(symbols)
        chart = {c:(symbols.pop(),symbols.pop()) for c in sorted(set(''.join(strings(1))))}
        rows = []
        for j in range(4):
            s = strings(r.randrange(2))[j]
            phases = {c:(r.randrange(2) if i%2 else 0) for c in sorted(chart)}
            phases['I'] = (j%2)*(i%2)
            v = [chart[c][t^phases[c]] for c,t in tag(s)]
            assert all(x!=y for x,y in zip(v,v[1:]))
            rows.append((s,v))
        assert len({sig(v) for s,v in rows})==1
        for f in (ok,independent):
            assert f(rows,1) and f(rows,0)==(i%2==0)
        out['pass']+=1
        rows[1][1][-1] = symbols.pop()
        for f in (ok,independent):
            assert not f(rows,1) and not f(rows,0)
        out['reject']+=1
    return out

if __name__=='__main__':
    tic = time.monotonic()
    w = read()
    data = dict(controls=controls(),primary=summary(w),extended=scan(w),seconds=time.monotonic()-tic)
    print(data)
    (OUT/'replay.json').write_text(json.dumps(data,indent=1)+'\n')
