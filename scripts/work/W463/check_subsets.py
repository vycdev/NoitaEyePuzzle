"""Independent monotone interval classification with symbolic BFS."""
from replay import *
from math import comb
from functools import lru_cache

ALL = (1<<18)-1
num = lambda n: bin(n).count('1')
masks = [sum(1<<k for k,e in enumerate(coords) if j+1 in events[e]) for j in range(18)]
order = sorted(range(18),key=lambda j:-num(masks[j]))
ids = [(k,sum(1<<(w-1) for w in events[e])) for k,e in enumerate(coords)]
size = [0]*(1<<18)
for mask in range(1,len(size)):
    size[mask] = size[mask&(mask-1)]|masks[(mask&-mask).bit_length()-1]


def attainable(components):
    # Discard sums beyond target, growing the smaller components last
    possible = {0}
    for lo,hi in sorted(components,key=sum,reverse=True):
        possible = {x+y for x in possible for y in (lo,hi) if x+y<=41}
        if not possible:
            break
    return 41 in possible


def symbolic(mask,skip=frozenset()):
    # Test arbitrary sign vectors by symbolic differences along paths.
    adj = defaultdict(list)
    for k,tags in ids:
        if k in skip:
            continue
        overlap = tags&mask
        if not overlap:
            continue
        p,q = coords[k]
        a,b = glyph[p],glyph[q]
        while overlap:
            bit = overlap&-overlap
            overlap ^= bit
            adj[a].append((b,bit))
            adj[b].append((a,bit))
    rel = {}
    groups = []
    equations = set()
    for v in range(83):
        if v in rel:
            continue
        rel[v] = 0
        group = [v]
        for a in group:
            for b,d in adj[a]:
                if b not in rel:
                    rel[b] = rel[a]^d
                    group.append(b)
                elif rel[b]!=rel[a]^d:
                    equations.add(rel[b]^rel[a]^d)
        groups.append(group)
    # Construct kernel by successively imposing each cycle equation.
    vectors = [1<<i for i in order if mask>>i&1]
    for r in equations:
        pivot = next((v for v in vectors if num(v&r)%2),0)
        if pivot:
            vectors = [v^pivot if num(v&r)%2 else v for v in vectors if v!=pivot]
    def good():
        if attainable([(0,len(g)) for g in groups]):
            return True
        vals = [0]
        for v in vectors:
            new = [x^v for x in vals]
            for x in new:
                sides = [sum(num(rel[a]&x)%2 for a in g) for g in groups]
                if attainable([(s,len(g)-s) for s,g in zip(sides,groups)]):
                    return True
            vals.extend(new)
        return False
    return len(vectors),len(groups),good()


def classify(arm):
    edges = edges_for(glyph,arm)
    @lru_cache(None)
    def test(mask):
        if arm=='free':
            return True,symbolic(mask)[2]
        ok,groups,c = bfs({k:edges[k] for k,t in ids if t&mask and k in edges})
        if not ok:
            return False,False
        sides = [sum(c[a][1] for a in g) for g in groups]
        return True,attainable([(s,len(g)-s) for s,g in zip(sides,groups)])
    profile = [[0,0] for _ in range(19)]
    best = {}
    def visit(lo,hi,level,balanced):
        if not test(lo)[balanced]:
            return
        if test(hi)[balanced]:
            n = num(lo)
            remaining = num(hi^lo)
            for i in range(remaining+1):
                profile[n+i][balanced]+=comb(remaining,i)
            for metric,score in [('windows',num(hi)),('pairs',num(size[hi]))]:
                key = ('balanced_' if balanced else 'sat_')+metric
                if score>best.get(key,(-1,0))[0]:
                    best[key] = [score,0]
                if score==best[key][0]:
                    # Optional windows can be redundant. Count all ties.
                    if metric=='windows':
                        best[key][1]+=1
                    else:
                        m = hi^lo
                        while True:
                            best[key][1]+=size[lo|m]==size[hi]
                            if not m:
                                break
                            m = (m-1)&(hi^lo)
            return
        bit = 1<<order[level]
        visit(lo|bit,hi,level+1,balanced)
        visit(lo,hi^bit,level+1,balanced)
    for b in (0,1):
        visit(0,ALL,0,b)
    print(arm,test.cache_info(),best,flush=True)
    return dict(profile=profile,best=best)


if __name__=='__main__':
    checked = {a:classify(a) for a in (*arms,'free')}
    expected = json.loads((out/'subsets.json').read_text())
    for arm,report in checked.items():
        assert report['profile']==expected[arm]['profile']
        for k,(s,n) in report['best'].items():
            rec = expected[arm]['best'][k]
            assert (s,n)==(rec['retained'],rec['ways'])
            mask = ALL^sum(1<<(j-1) for j in rec['drop'])
            assert (num(mask) if k.endswith('windows') else num(size[mask]))==s
            if arm=='free':
                assert symbolic(mask)[2] or k.startswith('sat')
            else:
                edges = edges_for(glyph,arm)
                ok,gs,c = bfs({j:r for j,r in edges.items() if size[mask]>>j&1})
                assert ok
                if k.startswith('balanced'):
                    sides = [sum(c[a][1] for a in g) for g in gs]
                    assert attainable([(x,len(g)-x) for x,g in zip(sides,gs)])
    for kind,sets in [('edge',[{k} for k in range(246)]),
                      ('site',[{k for k,e in enumerate(coords) if p in e} for p in sites])]:
        assert Counter(str(symbolic(ALL,s)) for s in sets)==expected['losses'][kind]
    print('All profiles, optima, examples and single losses verified.')
