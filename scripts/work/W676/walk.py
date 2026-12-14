"""Necessary alphabet bounds for the W676 forward-skip family."""
from collections import Counter
import hashlib
from itertools import product
import json
from random import Random
from time import perf_counter
from programs import draw_source, ROOT, OUT
from replay import csv_rows, slots


def heights(events, n):
    h = [1]*n
    t = 0
    for d in events:
        if not d:
            t = 0
            continue
        t = (t+d)%n
        if d > h[t]:
            h[t] = d
    return h


def certificate(h):
    n = len(h)
    graph = [set() for _ in h]
    for i,hi in enumerate(h):
        for j in range(i+1, min(n,i+n-hi+1)):
            if j-i >= h[j]:
                graph[i].add(j)
                graph[j].add(i)
    alive = [True]*n
    while True:
        worst = max(range(n),key=lambda i: len(graph[i]))
        if not graph[worst]:
            break
        for j in graph[worst]:
            graph[j].remove(worst)
        graph[worst].clear()
        alive[worst] = False
    clique = [i for i in range(n) if alive[i]]
    long = [i for i in range(n) if 2*h[i]>n]
    if len(long)>len(clique):
        clique = long
    gap = (sum(h)+n-1)//n
    return max(gap,len(clique)), clique, gap


def verify(h, cert, paths):
    # Directly mark every intervening slot, avoiding reverse-distance math.
    # An extra copy of the slot list handles every wrap.
    n = len(h)
    masks = [0]*n
    for events in paths:
        t = 0
        for d in events:
            if d == 0:
                t = 0
                continue
            start = t+1
            arc = ((1 << (d-1))-1)<<start
            t = (t+d)%n
            masks[t] |= (arc & ((1<<n)-1)) | (arc>>n)
    independent = [bin(m).count('1')+1 for m in masks]
    assert independent == h
    result, clique, gap = cert
    assert (gap-1)*n < sum(independent) <= gap*n
    assert len(set(clique)) == len(clique)
    for k,i in enumerate(clique):
        for j in clique[:k]:
            assert ((masks[i]>>j) | (masks[j]>>i)) & 1
    assert result == max(len(clique),gap)


def controls():
    checked = 0
    def trial(key, desired):
        nonlocal checked
        t = 0
        path = []
        n = len(key)
        for c in desired:
            if c is None:
                t = 0
                path.append(0)
            else:
                d = 1
                while key[(t+d)%n] != c:
                    d += 1
                t = (t+d)%n
                path.append(d)
        h = heights(path,n)
        cert = certificate(h)
        verify(h,cert,[path])
        assert cert[0] <= len(set(key))
        assert len(set(key[i] for i in cert[1])) == len(cert[1])
        checked += 1
    for n in range(2,6):
        for key in product(range(3),repeat=n):
            for word in product([None]+sorted(set(key)),repeat=3):
                trial(key,word)
    tiny = checked
    r = Random(67602)
    for size in (2,27,30,41,74,83):
        for _ in range(64):
            key = [i%size for i in range(83)]
            r.shuffle(key)
            trial(key,[r.choice([None]+list(range(size))) for _ in range(140)])
    # Full conflict and one-letter extremes.
    for n in (3,4,5,83):
        assert certificate(heights([n-1]*n,n))[0] == n
        assert certificate(heights([1]*n,n))[0] == 1
    return dict(tiny=tiny, full=checked-tiny, extremes=8)


def menu():
    # Primary numeric coordinates come from the physical deck.
    d = draw_source()[0]
    loc = [d.index(i) for i in range(83)]
    for name,f in zip(['numeric','slot','card'], [list(range(83)),loc,d]):
        for a in range(1,83):
            yield name,f,'relative',a,0
            for b in range(83):
                yield name,f,'direct',a,b
                yield name,f,'reset',a,b


def distances(row, f, rule, a, b):
    if rule == 'relative':
        return [(a*(f[y]-f[x]))%83 or 83 for x,y in zip(row[2:], row[3:])]
    zero = 83 if rule == 'direct' else 0
    return [(a*f[y]+b)%83 or zero for y in row[3:]]


def run():
    t0 = perf_counter()
    good = controls()
    print('controls',good,flush=True)
    records = {}
    raw = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    rows = [raw[name]['values'] for name in names]
    ref = csv_rows()
    inv = slots()[0]
    check_coords = dict(numeric=list(range(83)),slot=inv,card=[inv.index(x) for x in range(83)])
    body_count = 0
    digest = hashlib.sha256()
    for name,f,rule,a,b in menu():
        group = records.setdefault(name+' '+rule,dict(joint=Counter(),separate=Counter()))
        events = [distances(row,f,rule,a,b) for row in rows]
        # Independent check of the event code, including phase and reset zeros.
        g = check_coords[name]
        for row,path in zip(ref,events):
            assert len(path) == len(row)-3
            prev = 5
            for label,d in zip(row[3:],path):
                assert (a*g[label]+b-d-(a*g[prev] if rule=='relative' else 0))%83 == 0
                assert (0 <= d < 83 if rule == 'reset' else 1 <= d <= 83)
                prev = label
        hs = [heights(path,83) for path in events]
        joint = list(map(max,zip(*hs)))
        certs = []
        for h,paths in zip(hs+[joint],[[path] for path in events]+[events]):
            c = certificate(h)
            verify(h,c,paths)
            certs.append(c)
            digest.update(bytes(h+[c[0],c[2],len(c[1])]+c[1]))
        sep = max(c[0] for c in certs[:-1])
        both = certs[-1][0]
        group['joint'][both] += 1
        group['separate'][sep] += 1
        if name == 'numeric' and rule == 'relative' and a == 1:
            original = dict(heights=joint, joint=certs[-1], separate=certs[:-1])
        body_count += 1
        if body_count%5000 == 0:
            print('verified',body_count,'elapsed',round(perf_counter()-t0,2),flush=True)
    assert body_count == 41082
    out = dict(controls=good, declarations=body_count, certificates=body_count*10,
               certificate_sha256=digest.hexdigest(), H=original, groups=records,
               seconds=perf_counter()-t0)
    (OUT/'walk.json').write_text(json.dumps(out,indent=2)+'\n')
    print('H',original['joint'],[c[0] for c in original['separate']])
    for key,v in records.items():
        print(key,[(min(hist),max(hist),[sum(w for b,w in hist.items() if b>r) for r in (27,30,41,74)]) for hist in v.values()])
    print(out['seconds'])


if __name__ == '__main__':
    run()
