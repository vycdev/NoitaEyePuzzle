"""Finite bound on independently substituted copies."""
from screen import *
from itertools import product
from functools import lru_cache


def ties(word):
    last = defaultdict(list)
    for k,v in enumerate(word):
        last[v].append(k)
    return frozenset((i,j) for group in last.values() for i,j in combinations(group,2))


def rank(edges):
    # All pair equalities of each equivalence block are present.
    return len(set(j for i,j in edges))


def covers(edges,budget):
    if not edges:
        return True
    if budget<=0:
        return False
    return any(covers([p for p in edges if v not in p],budget-1) for v in edges[0])


def close(a,b,budget):
    # Weighted assignment, processing fixed singleton components for free.
    counts = Counter(zip(a,b))
    rows = defaultdict(list)
    cols = Counter()
    for (x,y),n in counts.items():
        rows[x].append((y,n))
        cols[y]+=1
    todo = [opts for opts in rows.values() if len(opts)>1 or cols[opts[0][0]]>1]
    total = sum(v for opts in todo for _,v in opts)
    todo.sort(key=lambda opts:-max(n for y,n in opts))

    @lru_cache(None)
    def visit(i,used,left):
        if left<0:
            return False
        if i==len(todo):
            return True
        cost = sum(n for y,n in todo[i])
        return (any(not used>>y&1 and visit(i+1,used|1<<y,left-cost+n)
                    for y,n in todo[i]) or visit(i+1,used,left-cost))
    return total==0 or visit(0,0,budget)


def centers(word,r):
    for holes in combinations(range(len(word)),r):
        base = set(word)  # unused old names may also represent new roles
        names = sorted(base)+list(range(max(base)+1,max(base)+1+r))
        for fill in product(names,repeat=r):
            x = bytearray(word)
            for i,v in zip(holes,fill):
                x[i]=v
            if len(x)-len(set(x))>=5:
                yield code(x)


def witness(words,r):
    words = sorted(words,key=lambda x:-len(set(x)))
    tables = [ties(x) for x in words]
    seen = set()
    for key in centers(words[0],r):
        if key in seen:
            continue
        seen.add(key)
        eq = ties(key)
        if all(rank(eq&t)>=5-r and covers(list(eq^t),r) for t in tables):
            for x in words:
                assert close(key,x,r)
                assert any(bij([v for j,v in enumerate(key) if j not in holes],
                               [v for j,v in enumerate(x) if j not in holes])
                           for holes in combinations(range(len(x)),r))
            return list(key)
    return None


def analyze(parts,r):
    counts = Counter()
    examples = []
    eligible = []
    for pos,x in parts:
        if len(x)-len(set(x))>=5-r:
            eligible.append((pos,x,ties(x)))
    counts['vertices']=len(eligible)
    graph = [set() for _ in eligible]
    for i,j in combinations(range(len(eligible)),2):
        (p,s),x,a = eligible[i]
        (q,t),y,b = eligible[j]
        if p==q:
            continue
        counts['pairs']+=1
        common = len(x)-len(set(zip(x,y)))
        assert common==rank(a&b)
        if common<5-2*r:
            continue
        counts['joint']+=1
        ok = close(x,y,2*r)
        assert ok==covers(list(a^b),2*r)
        if ok:
            counts['edges']+=1
            graph[i].add(j)
    for i,adj in enumerate(graph):
        for j in adj:
            mutual = adj&graph[j]
            counts['triangles']+=len(mutual)
            for k in mutual:
                for l in mutual&graph[k]:
                    counts['cliques']+=1
                    members = [eligible[v] for v in (i,j,k,l)]
                    key = witness([x for _,x,_ in members],r)
                    if key is not None:
                        counts['witnesses']+=1
                        if not examples:
                            examples.append(([p for p,x,a in members],key))
    return counts,examples


def checks():
    words = sorted(set(code(x) for x in product(range(4),repeat=5)))
    for a,b in product(words,repeat=2):
        for r in range(5):
            direct = any(bij([v for i,v in enumerate(a) if i not in drop],
                             [v for i,v in enumerate(b) if i not in drop])
                         for drop in combinations(range(5),r))
            assert direct==covers(list(ties(a)^ties(b)),r)==close(a,b,r)
    base = bytes(list(range(13))+list(range(5)))
    for r in range(3):
        parts = []
        for i in range(4):
            x = bytearray(base)
            for j in range(r):
                x[13+(i+j)%5]=13+j
            parts.append(((i,24),bytes(v+17*i for v in x)))
        assert analyze(parts,r)[0]['witnesses']==1
        if r:
            assert not analyze(parts,r-1)[0]['witnesses']
    return len(words)**2*5


def main():
    start = time.perf_counter()
    res = dict(checks=checks())
    rows,_,masks = inputs()
    top = sorted((max([b-a for a,b in free_intervals(len(row),m)]+[0])
                  for row,m in zip(rows,masks[1])),reverse=True)[3]
    for r in range(3):
        data = {}
        total = Counter()
        for w in range(6,top+1):
            parts = [((i,s),rows[i][s:s+w]) for i,s in places(rows,masks[1],w)]
            c,ex = analyze(parts,r)
            total.update(c)
            data[w]=[c,ex]
        res[r]=dict(total=total,widths=data)
        print(r,total,flush=True)
    res['seconds']=time.perf_counter()-start
    (OUT/'typo.json').write_text(json.dumps(res,indent=1)+'\n')
    print(res['seconds'])


if __name__=='__main__':
    main()
