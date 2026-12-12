"""Independent wheel and deletion checks plus exhaustive and planted controls."""
from itertools import combinations, permutations, combinations_with_replacement
from collections import Counter
from time import perf_counter
from hashlib import sha256
from random import Random
import json
import sys
from pathlib import Path
from price import OUT, prices, solve
sys.path.insert(0,'scripts')
import corpus

TEETH = (7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9)


def wheel(p, w, n):
    ring = list(range(n))
    for i in range(w):
        yield ring
        turn = TEETH[(p+i)%17] % n
        ring = ring[turn:]+ring[:turn]


def replay(s, p, q, cell, n):
    x,y = cell['X'],cell['Y']
    for leg in x,y:
        assert len(set(leg)) == len(leg) == len(set(s))
        assert set(leg) <= set(range(n))
    edits = []
    for i,(c,l,r) in enumerate(zip(s,wheel(p,len(s),n),wheel(q,len(s),n))):
        source = l.index(x[c])
        target = r.index(y[c])
        if source != target:
            edits.append(i)
        assert l[source]==x[c] and r[target]==y[c]
        assert (r[source]==y[c]) == (i not in cell['edits'])
    assert edits == cell['edits'] and len(edits)==cell['cost']


def audit():
    data = json.loads(Path('data/derived/messages.json').read_text())['messages']
    bodies = {}
    for key in corpus.NAMES:
        t = corpus.triangles(data[key]['rows'])
        assert t==data[key]['trigrams']
        bodies[key[0].upper()+key[-1]] = [z['value'] for z in t[1:]]
    rows = json.loads((OUT/'prices.json').read_text())
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    assert len(rows)==len(atlas)==18
    counts = Counter()
    for row,a in zip(rows,atlas):
        assert (row['id'],row['bodies'])==(a['id'],a['bodies'])
        starts = [u for u,v in a['coordinates']]
        assert starts==row['starts']
        d = starts[1]-starts[0]
        assert d==row['gap']
        legs = [bodies[m][u:v] for m,(u,v) in zip(a['bodies'],a['coordinates'])]
        w = row['width']
        groups = {}
        for leg in legs:
            names = list(dict.fromkeys(leg))
            s = [names.index(v) for v in leg]
            assert len(leg)==w and s==a['core_signature']
        for i,c in enumerate(s):
            groups.setdefault(c,[]).append(i)
        assert len(row['cells'])==17
        for p,cell in enumerate(row['cells']):
            q = (p+d)%17
            assert (p,q)==(cell['p'],cell['q'])
            replay(s,p,q,cell,83)
            # Directly enumerate retained subsets. Each pair of retained
            # visits must travel equally far around the two wheels.
            cost = 0
            for pos in groups.values():
                for drop in range(len(pos)):
                    if any(all(sum(TEETH[(p+t)%17]-TEETH[(q+t)%17] for t in range(i,j))%83==0
                               for i,j in combinations(keep,2))
                           for keep in combinations(pos,len(pos)-drop)):
                        cost += drop
                        break
            assert cost == cell['cost'] == cell['bound']
            counts['phases']+=1
            counts['positions']+=w
            for bad in [dict(cell,X=[cell['X'][1]]+cell['X'][1:]),
                        dict(cell,edits=sorted(set(cell['edits'])^{0}))]:
                try:
                    replay(s,p,q,bad,83)
                except AssertionError:
                    counts['rejected']+=1
                else:
                    raise AssertionError('damaged receipt passed')
        assert row['best']==min(range(17),key=lambda p:row['cells'][p]['cost'])
    return counts


def partitions(s=(0,)):
    if len(s)==7:
        yield s
    else:
        for i in range(max(s)+2):
            yield from partitions(s+(i,))


def tiny():
    # Simultaneously reorder the classes so that X increases. Any
    # assignment of the difference multiset can be restored by relabeling.
    table = {}
    counts = Counter()
    for k in range(1,8):
        reachable = set()
        for x in combinations(range(7), k):
            for y in permutations(range(7), k):
                reachable.add(tuple(sorted((b-a)%7 for a,b in zip(x,y))))
                counts['charts']+=1
        possible = {d for d in combinations_with_replacement(range(7),k)
                    if k<7 or sum(d)%7==0}
        assert reachable == possible
        table[k]=reachable
        counts['multisets']+=len(reachable)
    for p in range(17):
        for q in range(17):
            l = list(wheel(p,7,7))
            r = list(wheel(q,7,7))
            delta = [b[0]-a[0] for a,b in zip(l,r)]
            delta = [v%7 for v in delta]
            for s in partitions():
                cell = solve(s,delta,7)
                replay(s,p,q,cell,7)
                # For each class try every possible pair of sites with
                # X translated to zero. Check extendibility via the table.
                ds = []
                errors = 0
                for c in range(max(s)+1):
                    loss,d = min((sum(r[i][l[i].index(0)]!=y for i,v in enumerate(s) if v==c),y)
                                 for y in range(7))
                    ds.append(d)
                    errors+=loss
                if tuple(sorted(ds)) not in table[len(ds)]:
                    assert len(ds)==7 and errors==0
                    errors+=1  # change one singleton to balance the sum
                    counts['extra']+=1
                assert errors==cell['cost']
                counts['checks']+=1
    assert counts['checks']==877*289
    return counts


def plants():
    counts = Counter()
    for p in range(17):
        for q in range(17):
            for e in (0,1,3):
                rng = Random(int.from_bytes(sha256(f'W512|plant|{p}-{q}-{e}'.encode()).digest(),'big'))
                l,r = list(wheel(p,34,83)),list(wheel(q,34,83))
                # Build a physical copy, choosing reuses where possible.
                # Reserve final positions for genuine substitutions.
                x,y = [],[]
                for i in range(34):
                    options = []
                    for j in range(83):
                        u,v = l[i][j],r[i][j]
                        if i>=34-e:
                            if u not in x:
                                options.append((u,rng.choice([z for z in r[i] if z not in y and z!=v])))
                        elif u not in x and v not in y:
                            options.append((u,v))
                    reuse = [(u,v) for u,v in dict.fromkeys(zip(x,y)) if u!=x[-1] and r[i][l[i].index(u)]==v]
                    u,v = rng.choice(reuse if i<34-e and reuse and rng.random()<.65 else options)
                    x.append(u)
                    y.append(v)
                assert sum(a.index(u)!=b.index(v) for a,b,u,v in zip(l,r,x,y))==e
                s,t = [[list(dict.fromkeys(z)).index(u) for u in z] for z in (x,y)]
                assert s==t
                cells = list(prices(s,q-p))
                chosen = min(cells,key=lambda a:a['cost'])
                for cell in cells[p],chosen:
                    replay(s,cell['p'],cell['q'],cell,83)
                    assert cell['cost']<=e
                counts[f'{e} edits to {chosen["cost"]}']+=1
                counts['repeat positions']+=34-len(set(s))
    return counts


if __name__=='__main__':
    for name in sys.argv[1:]:
        start = perf_counter()
        report = dict(globals()[name]())
        report['seconds']=perf_counter()-start
        print(name,report,flush=True)
        (OUT/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
