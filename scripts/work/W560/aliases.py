"""Count physical tests after sorting panel coordinates, replay injected hits."""
import csv
import itertools as it
import json
from collections import Counter, defaultdict
from time import monotonic
from replay import OUT, W, routes, read
from selection import inject
from screen import menu, NAMES


def patterns():
    return [tuple(form if w=='ALL' else w for w in order)
            for order in it.permutations(W) for form in ('ALl','AL')]


def audit():
    groups = defaultdict(list)
    for ps in routes():
        groups[tuple(sorted(ps))].append(ps)
    tests = Counter()
    supports = Counter()
    for panels,paths in groups.items():
        assert len(paths)==2 and paths[0]==paths[1][::-1]
        # Length identifies the other endpoint. Given lengths, edge/skip
        # are unique since even shortest payload exceeds 2*(12+6).
        by_geometry = defaultdict(list)
        counts = Counter()
        for ps in paths:
            for words in patterns():
                blocks = tuple(words[ps.index(p)] for p in panels)
                support = tuple(map(len,blocks))
                counts[support]+=1
                t = ''.join(blocks)
                pattern = tuple(t.index(c) for c in t)
                by_geometry[support,pattern].append(words)
        for k,orders in by_geometry.items():
            assert len(orders)==2 and orders[0]==orders[1][::-1]
            tests[len(orders)]+=26
        for n in counts.values():
            supports[n]+=26
    rows = {r['order']:r for r in csv.DictReader(open(OUT/'orders.csv'))}
    minima = Counter()
    for s,r in rows.items():
        rev = ' '.join(s.split()[::-1])
        for k in ('placements','hits','minimum','ties_at_minimum'):
            assert r[k]==rows[rev][k]
        if s<rev:
            minima[int(r['minimum'])]+=1
    return tests,supports,minima


def canonical(ps,e,d,words):
    ps = tuple(NAMES[p] for p in ps)
    words = tuple(words)
    if ps[0]>ps[-1]:
        ps,words = ps[::-1],words[::-1]
    return ps,e,d,words


def scan(b):
    ans = set()
    for ps in routes():
        if ps[0]>ps[-1]:
            continue
        for e,d in it.product(('start','end'),range(13)):
            strips = [b[p][1+d:1+d+6] if e=='start' else b[p][::-1][d:d+6] for p in ps]
            for i,a in enumerate(strips):
                if (a[2]!=a[5] if e=='start' else a[3]!=a[0]):
                    continue
                for ws,checks in by_slot[i]:
                    if all((strips[u][j]==strips[v][k])==same for u,j,v,k,same in checks[e]):
                        ans.add((ps,e,d,ws))
    return ans


def compare():
    for ws in patterns():
        checks = {}
        for edge in ('start','end'):
            loc = [(i,j,c) for i,w in enumerate(ws)
                   for j,c in enumerate(w if edge=='start' else w[::-1])]
            pairs = [(u,j,v,k,a==b) for (u,j,a),(v,k,b) in it.combinations(loc,2)]
            checks[edge] = sorted(pairs,key=lambda p:not p[-1])
        by_slot[ws.index('PLEASE')].append((ws,checks))
    b = read()
    packet = [(66,*x) for x in b.values()]
    gs = list(menu())
    sizes = Counter()
    ref = json.loads((OUT/'selection.json').read_text())
    for i,a in enumerate(ref['cases']):
        for key,z in zip(('plant','error'),inject(packet,gs[a['index']],i)):
            seen = scan(dict(zip(b,z)))
            hits = a[key]['hits']
            assert seen==set(canonical(*h) for h in hits)
            assert len(hits)==2*len(seen)
            for ps,e,d,ws in seen:
                assert ws==tuple(W[:4]+[ws[4],W[5]]) or ws[::-1]==tuple(W[:4]+[ws[1],W[5]])
            sizes[key,len(seen)]+=1
    return sizes


if __name__=='__main__':
    start = monotonic()
    by_slot = defaultdict(list)
    tests,supports,minima = audit()
    sizes = compare()
    result = dict(test_multiplicities=tests,support_multiplicities=supports,
                  paired_minima=minima,selection={str(k):v for k,v in sizes.items()},
                  elapsed=monotonic()-start)
    print(result)
    (OUT/'aliases.json').write_text(json.dumps(result,indent=2)+'\n')
