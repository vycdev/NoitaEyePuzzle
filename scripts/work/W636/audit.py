"""Cross-check secondary minimizations using local incompatibilities."""
from collections import defaultdict
from itertools import combinations, product
from time import perf_counter

from verify import panels, load
from wheels import modular


def prove(rows,expected):
    # Consecutive-pair conflict per label, strengthened with complete
    # context cliques if necessary. Fallback to the modular verifier.
    clusters = defaultdict(list)
    for i,r in enumerate(rows):
        for j,y in enumerate(r):
            clusters[y].append((i,j))
    d = len(clusters)
    lower = d
    if lower>=expected:
        return 0
    for occ in clusters.values():
        if len(occ)<2:
            continue
        def conflict(a,b):
            p,i = a
            q,j = b
            if p==q and abs(i-j)<d:
                return True
            return any(x!=y for x,y in zip(rows[p][i:],rows[q][j:])) or any(
                x!=y for x,y in zip(rows[p][:i][::-1],rows[q][:j][::-1]))
        lower += next(k-1 for k in range(len(occ),0,-1)
                      for c in combinations(occ,k) if all(conflict(a,b) for a,b in combinations(c,2)))
        if lower>=expected:
            return 0
    for k in range(lower,expected):
        assert not modular(rows,k)
    return expected-lower


def spell(rows,w,starts):
    assert len(rows)==len(starts)
    for row,s in zip(rows,starts):
        assert bytes(row)==(bytes(w)*(len(row)+1))[s:s+len(row)]


def break_rows(rows,cuts):
    parts = []
    for p,r in enumerate(rows):
        bounds = [0]+sorted(j for q,j in cuts if p==q)+[len(r)]
        parts += [r[a:b] for a,b in zip(bounds,bounds[1:]) if b>a]
    return parts


def main():
    start = perf_counter()
    for t in (0,1):
        packet = panels()
        variants = load('variants'+str(t))['stats']
        reset = load('resets'+str(t))
        counts = load('counts'+str(t))
        controls = load('controls')
        assert [len(r[t]) for r in controls['N']] == [r[0] for r in counts['controls']['N']]
        trials = checks = orientations = 0
        all_rows = []
        for x in range(83):
            rows = [[p[i+1] for i in range(t,len(p)-1) if p[i]==x] for p in packet]
            all_rows.append(rows)
            d = len(set(sum(rows,[])))
            v = variants[x]
            spell([r[::-1] if i in v['flips'] else r for i,r in enumerate(rows)],v['word'],v['starts'])
            assert len(v['word'])==v['reversible']
            for alternate in product(*[[r] if r==r[::-1] else [r,r[::-1]] for r in rows]):
                checks += prove(alternate,v['reversible'])
                orientations += 1
            r = reset['sources'][x]
            links = [(i,j) for i,a in enumerate(rows) for j in range(1,len(a))]
            for record in r['records']:
                assert len(record['cuts'])==record['budget']
                assert len(record['word'])==d+r['front'][record['budget']]
                spell(break_rows(rows,record['cuts']),record['word'],record['phases'])
            for n,extra in enumerate(r['front']):
                if not extra:
                    break
                for cuts in combinations(links,n):
                    checks += prove(break_rows(rows,cuts),d+extra)
                    trials += 1
        for r in load('withhold'+str(t))['data']:
            if r['category']=='forced':
                rows = all_rows[r['source']]
                row = rows[r['panel']]
                assert any(j!=r['panel'] and a[:len(row)]==row for j,a in enumerate(rows))
        print(t,'cut sets',trials,'orientations',orientations,'modular checks',checks)
    print(perf_counter()-start)


if __name__=='__main__':
    main()
