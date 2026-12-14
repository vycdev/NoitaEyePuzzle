"""Standard-library recheck of all packing certificates and H+R count bounds."""
import csv
from collections import Counter,defaultdict
from itertools import product,combinations
import json
from verify_cover import inputs
from verify_bounds import OUT,labels,passages,rank_streams


def actual_classes(cl):
    groups = defaultdict(list)
    for x,g in cl.items():
        groups[g].append(x)
    return dict(groups)


def verify_packing(name,pairs,traces):
    scale = 10**6
    cl = labels(pairs)
    groups = actual_classes(cl)
    claims = defaultdict(list)
    with (OUT/f'packing-{name}.tsv').open() as f:
        for r in csv.DictReader(f,delimiter='\t'):
            key = r['mode'],int(r['d']),int(r['cost'])
            mult = int(r['weight'])
            assert mult>0
            edges = [[tuple(map(int,e.split('.'))) for e in part.split('-')]
                     for part in r['orientedComparisons'].split()]
            if key[0]=='T':
                assert sorted(a[1] for a,b in edges)==sorted(b[1] for a,b in edges)
            assert all(sum(y[a]-y[b] for a,b in edges)%82 for y in traces.values())
            affected = defaultdict(set)
            for (p,t),(q,u) in edges:
                for i in range(key[1]+1):
                    a,b = (p,t-i),(q,u-i)
                    assert cl[a]==cl[b]
                    affected[cl[a]].add((a,b))
            claims[key].append((mult,affected))

    # Enumerate colour partitions by first appearance (all names anonymous).
    costs = defaultdict(list)
    for g,vertices in groups.items():
        local = [e for e in pairs if cl[e[0]]==g]
        for names in product(*(range(i+1) for i in range(len(vertices)))):
            if any(names[i]>1+max(names[:i]) for i in range(1,len(names))):
                continue
            block = dict(zip(vertices,names))
            pair_errors = sum(block[a]!=block[b] for a,b in local)
            position_errors = len(names)-max(names.count(c) for c in set(names))
            costs[g].append((block,(pair_errors,position_errors)))
    num = 0
    for layout,mode,d,n,err,moves in json.loads((OUT/'errors.json').read_text())['table']:
        if name!=layout:
            continue
        for kind,bound in enumerate((err,moves)):
            entries = claims[mode,d,kind]
            net = sum(z for z,_ in entries)
            for g,options in costs.items():
                affected = [(z,by[g]) for z,by in entries if g in by]
                if not affected:
                    continue
                add = []
                for block,c in options:
                    paid = sum(z for z,group in affected if any(block[a]!=block[b] for a,b in group))
                    add.append(scale*c[kind]-paid)
                net += min(add)
            assert max(0,-(-net//scale))==bound
            num += 1
    print(name,num,'verified lower bounds')


def count(board,edges,z,d):
    # Rebuild prefixes from label sequences rather than the published tree.
    eq = set(edges)
    for a,b in combinations(range(9),2):
        for j in range(z,137):
            if (a,j) not in board or (b,j) not in board or board[a,j]!=board[b,j]:
                break
            eq.add(((a,j),(b,j)))
    tags = labels(eq)
    hist = defaultdict(set)
    for i,c in board:
        if c<z:
            continue
        # Newest first with truncated padding, independent coordinates.
        word = tuple(tags.get((i,u),(i,u)) for u in range(c,max(z,c-d)-1,-1))
        hist[word[1:]].add((word[0],c))
    vertices = {tags.get((i,c),(i,c)) for i,c in board if c>=z}
    avoid = 0
    graph = set()
    for block in hist.values():
        for (u,s),(v,t) in combinations(block,2):
            if u!=v:
                graph.add(frozenset([u,v]))
                avoid += int(s!=t)
    far = 0
    for a,b in combinations(hist,2):
        if len(a)!=len(b):
            continue
        # Explicit independent small graph on the unequal coordinate pairs.
        components = []
        first = None
        for x,y in zip(reversed(a),reversed(b)):
            if x==y:
                continue
            e = frozenset([x,y])
            if not first:
                first = e
            hits = [g for g in components if x in g or y in g]
            for g in hits:
                components.remove(g)
            components.append(e.union(*hits))
            if sum(len(g)-1 for g in components)>=5:
                far += 1
                break
        else:
            assert first
            graph.add(first)
    peak = 0
    while graph:
        degree = Counter(x for pair in graph for x in pair)
        pick = min(degree,key=degree.get)
        peak = max(peak,degree[pick])
        graph = {e for e in graph if pick not in e}
    assert avoid<82
    return len(vertices),len(hist),avoid,peak,far


def main():
    board,tail,raw,repair = inputs()
    traces = dict(rank_streams(board,tail))
    verify_packing('H',raw,traces)
    verify_packing('repair',repair,traces)
    extra = passages()[19]
    n = 0
    with (OUT/'counting.tsv').open() as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if r['group']!='HR':
                continue
            edge = (raw if r['layout']=='raw' else repair)|extra
            v = count(board,edge,int(r['start']),int(r['d']))
            assert v==tuple(int(r[k]) for k in ('classes','h','avoid','degeneracy','r5plus'))
            for q in (27,30,37):
                choices = q-v[3]
                low = choices**v[0]-v[4]*choices**(v[0]-5)
                assert low>=1<<int(r['log'+str(q)])
            n += 1
    assert n==8
    print('H+R finite-alphabet counts checked',n*3)


if __name__=='__main__':
    main()
