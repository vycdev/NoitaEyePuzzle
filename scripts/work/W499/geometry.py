"""Rank-free differential constraints on equality patterns."""
import itertools
import json
import time
from collections import defaultdict, Counter
import screen as sc


def compatible(s, a, b, mod):
    delta = {}
    for c,u,v in zip(s,a,b):
        d = (v-u)%mod
        if delta.setdefault(c,d) != d:
            return False
    return True


def witness(s, a, b, mod):
    # Choose one first-output label per class, avoiding duplicates in both copies.
    labels = {}
    used = set()
    for c,u,v in zip(s,a,b):
        if c in labels:
            continue
        t = next(y for y in range(mod) if y not in labels.values() and (y+v-u)%mod not in used)
        labels[c] = t
        used.add((t+v-u)%mod)
    x = [(labels[c]-u)%mod for c,u in zip(s,a)]
    assert sc.shape([(r+u)%mod for r,u in zip(x,a)])==s
    assert sc.shape([(r+v)%mod for r,v in zip(x,b)])==s
    return x


def tiny():
    totals = Counter()
    for mod,gear,w in [(5,[1,3,1],3),(7,[2,3,1,1],4),(9,[2,3,2,1],5)]:
        streams = []
        for p in range(len(gear)):
            streams.append([sum((gear*3)[p:p+i])%mod for i in range(w)])
        shapes = set(map(sc.shape,itertools.product(range(w),repeat=w)))
        for a,b in itertools.combinations(streams,2):
            reachable = set()
            for x in itertools.product(range(mod),repeat=w):
                y = sc.shape([(v+u)%mod for v,u in zip(x,a)])
                z = sc.shape([(v+u)%mod for v,u in zip(x,b)])
                if y==z:
                    reachable.add(y)
                totals['sources'] += 1
            for s in shapes:
                ok = compatible(s,a,b,mod)
                assert ok==(s in reachable)
                if ok:
                    witness(s,a,b,mod)
                totals['pass' if ok else 'fail'] += 1
    assert totals['pass'] and totals['fail']
    return totals


def scan(w):
    wheels = sc.offsets(w)
    zero = [0]*w
    gaps = defaultdict(list)
    for p,row in enumerate(wheels):
        for j in range(1,w):
            if row[j]==0:
                gaps[j].append(p)
    # A repeat in a source that is also preserved must be at one of these gaps.
    a, meta = sc.sample(w,'A')
    source = []
    for s,record in zip(a,meta['sources']):
        repeats = [(j,i) for i in range(w) for j in range(i) if s[j]==s[i]]
        ok = []
        for p,q in sc.PAIRS:
            u,v = wheels[p],wheels[q]
            if compatible(s,u,v,83):
                witness(s,u,v,83)
                ok.append([p,q])
            assert ([p,q] in ok)==all((sum((sc.GEAR*3)[p+j:p+i])-
                                        sum((sc.GEAR*3)[q+j:q+i]))%83==0 for j,i in repeats)
        source.append(dict(repeats=repeats,legs=record['legs'],possible=ok,
                           preserve=[p for p,u in enumerate(wheels) if compatible(s,zero,u,83)]))
    k = {}
    for bank in ('EN','FI'):
        text = b'\x1d'.join(sc.gate.halves(bank))
        tested = possible = 0
        # First repeated pair filters all phases. Check remaining equalities where needed.
        for start in range(len(text)-w+1):
            t = text[start:start+w]
            if len(set(t))>w-4:
                continue
            tested += 1
            seen = {}
            for i,c in enumerate(t):
                if c in seen:
                    j = seen[c]
                    if any(compatible(t,zero,wheels[(p-j)%17],83) for p in gaps.get(i-j,())):
                        possible += 1
                    break
                seen[c] = i
        assert tested==json.loads((sc.OUT/f'{w}-{bank}.json').read_text())['meta']['eligible']
        k[bank] = dict(tested=tested,possible=possible)
    return dict(gaps=gaps,A=source,K=k)


if __name__=='__main__':
    begin = time.perf_counter()
    res = dict(tiny=tiny())
    for w in (24,26):
        g = scan(w)
        print(w, g['gaps'],g['K'],[(len(x['possible']),x['preserve']) for x in g['A']])
        res[w] = g
    res['seconds'] = time.perf_counter()-begin
    (sc.OUT/'geometry.json').write_text(json.dumps(res,indent=1)+'\n')
