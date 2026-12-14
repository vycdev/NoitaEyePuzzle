"""One damaged letter, arbitrary rank perturbations in its forward cone."""
from collections import defaultdict, Counter
import csv
from itertools import product
import time
from inputs726 import w,OUT,dump
from fragility import schedules,experiment
from check726 import eliminate
from closure import root,join


def blocks(pairs,d):
    labels = {a:n for n,row in enumerate(w.classes(pairs)) for a in row}
    by = defaultdict(list)
    for i,c in labels:
        key = tuple(labels.get((i,t),(i,t)) for t in range(c-d,c+1))
        by[key].append((i,c))
    return list(by.values())


def screen(groups,e,d,mode):
    # Skip singleton right nodes, except that an edited singleton first
    # edge must be recognised as free. Other singles cannot form cycles.
    p = list(range(137+len(groups)))
    touched = []
    for j,g in enumerate(groups,137):
        if len(g)==1:
            continue
        for i,c in g:
            t = c if mode=='T' else 0
            if i==e[0] and e[1]<=c<=e[1]+d:
                touched.append((c,t,j))
            else:
                join(p,t,j)
    loop = any(c==e[1] and root(p,t)==root(p,j) for c,t,j in touched)
    rank = sum(1-join(p,t,j) for c,t,j in touched)
    return loop,rank


def obstruction(groups,e,d,mode):
    # Project onto differences of clocks. A block with n remaining
    # events contributes n-1 total rows. The number of independent
    # differences equals used clocks minus connected components.
    graph = defaultdict(set)
    n = 0
    for g in groups:
        if len(g)<2:
            continue
        uu = [t if mode=='T' else 0 for i,t in g
              if not (i==e[0] and e[1]<=t<=e[1]+d)]
        if len(uu)>1:
            n += len(uu)-1
            a = uu[0]
            graph[a].update(uu)
            for x in uu:
                graph[x].add(a)
    unused = set(graph)
    while unused:
        todo = [unused.pop()]
        for v in todo:
            for a in graph[v]:
                if a in unused:
                    todo.append(a)
                    unused.remove(a)
                    n -= 1
    return n


def tiny():
    count = 0
    groups = [[(0,0),(1,1)],[(0,1),(1,0)],[(0,2),(2,0),(1,2)],[(2,1)],[(2,2)]]
    for e in sum(groups,[]):
        for d in range(3):
            use = [(e[0],j) for j in range(e[1],min(3,e[1]+d+1))]
            for mode in 'CT':
                loop,rank = screen(groups,e,d,mode)
                assert rank==obstruction(groups,(-1,0),d,mode)-obstruction(groups,e,d,mode)
                total = agree = 0
                for vector in product(range(6),repeat=len(use)):
                    if vector[0]==0:
                        continue
                    effects = defaultdict(int,zip(use,vector))
                    constraints = []
                    for g in groups:
                        for a in g[1:]:
                            constraints.append((a[1] if mode=='T' else 0,g[0][1] if mode=='T' else 0,
                                                effects[a]-effects[g[0]]))
                    total += 1
                    agree += all(eliminate(constraints,p) is not None for p in (2,3))
                assert (not agree) if loop else (agree*6**rank==total)
                count += 1
    return count


def main():
    start = time.monotonic()
    toy = tiny()
    predicted = {}
    counts = Counter()
    four = {}
    with (OUT/'fragility.tsv').open() as f:
        marks = {(r['layout'],(int(r['panel']),int(r['c'])),k):int(r['last'+k])
                 for r in csv.DictReader(f,delimiter='\t') for k in 'CT'}
    for name,pairs in schedules():
        for d in range(44):
            groups = blocks(pairs,d)
            for mode in 'CT':
                base = obstruction(groups,(-1,0),d,mode)
                for e in sum(groups,[]):
                    forced,rank = screen(groups,e,d,mode)
                    assert rank==base-obstruction(groups,e,d,mode)
                    assert forced==(marks[name,e,mode]>=d)
                    kind = 'forced' if forced else 'free' if rank==0 else f'rank{rank}'
                    counts[name,mode,d,kind] += 1
                    if d==4:
                        predicted[name,mode,e] = kind
        print(name,round(time.monotonic()-start,2),flush=True)
    t = time.monotonic()
    def observe(name,mode,e,hit,late):
        kind = predicted[name,mode,e]
        row = four.setdefault(name+'_'+mode+'_'+kind,[0,0,0])
        row[0] += 1
        row[1] += int(hit and not late)
        row[2] += int(hit)
        if kind=='forced':
            assert hit and not late
        if kind=='free':
            assert not hit or late
    experiment(callback=observe)
    with (OUT/'visibility.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout mode d kind n'.split())
        for key,value in sorted(counts.items()):
            wr.writerow((*key,value))
    dump('visibility.json',dict(tiny=toy,replayed=four,seconds=round(time.monotonic()-start,3),
                                geometry=round(t-start,3)))


if __name__=='__main__':
    main()
