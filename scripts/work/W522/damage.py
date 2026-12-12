"""Pair and erasure certificates."""
from screen import eye, save, OUT, tags, ties
from itertools import combinations
from functools import lru_cache
import time, json
from collections import Counter

GROUPS = [(0,7),(2,5),(4,8)]
END = tuple(range(9))+tuple(range(28,37))


def lower(g, removed):
    # A complete doublet on one side covers every phase. Retained
    # opposite glyphs cannot both be one sign different from the first:
    # projection onto two members of a cycle must alternate without
    # unobserved intervening cells. Use only interval coverage here.
    for a,b in GROUPS:
        for i,j,u,v in [(a,b,a+28,b+28),(a+28,b+28,a,b)]:
            if i in removed or j in removed:
                continue
            for site in [u,v]:
                if site not in removed and not any(
                        p in removed or g[p]==g[site] for p in range(i,j+1)):
                    return False
    return True


def cover(edges):
    # Exact unweighted vertex cover via branching on one uncovered edge.
    @lru_cache(None)
    def search(es):
        if not es:
            return ()
        degree = Counter(v for e in es for v in e)
        x = max(degree,key=degree.get)
        others = tuple(b if a==x else a for a,b in es if x in (a,b))
        def take(group):
            return group+search(tuple(e for e in es if not set(group).intersection(e)))
        return min(take((x,)),take(others),key=len)
    return sorted(search(tuple(sorted(map(tuple,edges)))))


def assignment(t,g):
    # Unit-capacity min-cost augmenting paths. 0 cost for unpaired tags.
    start,end = 'start','end'
    edges = {}
    for (a,b),weight in Counter(zip(t,g)).items():
        edges[start,a] = edges[b,end] = edges[a,end] = 0
        edges[a,b] = -weight
    cost = 0
    for _ in set(t):
        dist = {start:0}
        prev = {}
        changed = True
        while changed:
            changed = False
            for (u,v),w in edges.items():
                if u in dist and dist.get(v,1000)>dist[u]+w:
                    prev[v] = u
                    dist[v] = dist[u]+w
                    changed = True
        cost += dist[end]
        x = end
        while x != start:
            y = prev[x]
            edges[x,y] = -edges.pop((y,x))
            x = y
    return len(g)+cost


def basic(g):
    bounds = json.loads((OUT/'bounds.json').read_text())
    out = {}
    for key in ['two','three','mixed','free']:
        b = bounds[key]
        deleted = cover(b['error_pairs'])
        out[key] = deleted
    print('upper',out)
    options = {}
    for count in range(7):
        good = [d for d in combinations(END,count) if lower(g,d)]
        print(count,len(good),good[:4])
        options[count] = good
    return options,out



def partition_cost(g, erased, k, nties, cap):
    # Tied endpoints are the same letter even if their signs are erased.
    parts = [{i} for i in END]
    for i,j in combinations(END,2):
        if (j-i==28 and (nties==9 or i in (0,2,4,5,7,8))) or (
                i not in erased and j not in erased and g[i]==g[j]):
            a,b = (next(p for p in parts if x in p) for x in (i,j))
            if a!=b:
                a.update(b)
                parts.remove(b)
    def weight(p):
        return len(set(g[i] for i in p if i not in erased))
    parts.sort(key=weight,reverse=True)
    if weight(parts[0])>k:
        return None
    # Retained signs in different components are disjoint by construction.
    def subsets(ids,left):
        yield ()
        for h,j in enumerate(ids):
            w = weight(parts[j])
            if w<=left:
                for rest in subsets(ids[h+1:],left-w):
                    yield (j,)+rest
    @lru_cache(None)
    def solve(ids):
        if not ids:
            return 0,[]
        a = ids[0]
        best = None
        for others in subsets(ids[1:],k-weight(parts[a])):
            block = sorted(parts[a].union(*(parts[j] for j in others)))
            m = sum(i<9 for i in block)
            for b in range(k):
                seen = {}
                for idx,i in enumerate(block):
                    if i in erased:
                        continue
                    phase = (idx+b*(idx>=m))%k
                    if seen.setdefault(phase,g[i])!=g[i]:
                        break
                else:
                    if len(set(seen.values()))!=len(seen):
                        continue
                    cost = sum((m+j)%k in seen for j in range(b))
                    if cost>cap:
                        continue
                    sub = solve(tuple(i for i in ids[1:] if i not in others))
                    if sub and cost+sub[0]<=cap and (not best or cost+sub[0]<best[0]):
                        best = cost+sub[0],[(block,b)]+sub[1]
                        if best[0]==0:
                            return best
        return best
    return solve(tuple(range(len(parts))))


def construct(g,k,nties,erased,solution):
    cost,parts = solution
    s = list(range(100,137))
    slots = iter(i for i in range(9,28) if i not in (9,10,11,12,13,14,19,25))
    for a,z in [(9,19),(12,25)]:
        for i in [*range(a+1,a+k),z]:
            s[i] = s[a]
    for c,(block,b) in enumerate(parts):
        for i in block:
            s[i] = c
        for _ in range(b):
            s[next(slots)] = c
    assert all(s[i]==s[i+28] for i in (range(9) if nties==9 else [0,2,4,5,7,8]))
    assert len(set(s))*k<=83
    t = tags(s,k)
    errors = ties(t)^ties(g)
    d = cover(errors)
    print("witness",d,erased,cost,assignment(t,g))
    assert len(d)==len(erased)+cost==assignment(t,g)
    assert all(i in d or j in d for i,j in errors)
    return dict(abstract_letters=s,deleted=d,cost=len(d),pairs=sorted(errors))


def universal(g,options,upper,k,nties):
    tried = Counter()
    for total in range(0,upper+1):
        for n in range(0,total+1):
            for d in options[n]:
                tried[total] += 1
                sol = partition_cost(g,d,k,nties,total-n)
                if sol:
                    return dict(tried=tried,**construct(g,k,nties,d,sol))
    raise AssertionError


if __name__ == '__main__':
    start = time.monotonic()
    g = eye()
    options,upper = basic(g)
    out = {}
    for k,key in [(2,'two'),(3,'three')]:
        for n in (6,9):
            result = universal(g,options,len(upper[key]),k,n)
            print(k,n,result,flush=True)
            out[f'{k}-{n}'] = result
    detail = json.loads((OUT/'screen.json').read_text())['detail']
    supplied = []
    for row in detail:
        t = tags(row['text'].replace(' ',''),row['k'])
        d = cover(ties(t)^ties(g))
        assert assignment(t,g)==len(d)
        supplied.append(dict(word=row['text'].split()[0],k=row['k'],cost=len(d),deleted=d))
    print(supplied)
    save('damage.json',dict(abstract=out,supplied=supplied,
         intervals={n:len(d) for n,d in options.items()},seconds=time.monotonic()-start))
