"""Constrain Euler paths by the necessary unclocked rank bound in forward and reverse order."""
import time
from itertools import product
from collections import Counter, defaultdict
from draws import *

def paths(row,reverse,start=24):
    suffix = row[start:]
    edges = Counter(zip(suffix,suffix[1:]))
    adj = defaultdict(list)
    for a,b in edges:
        adj[b if reverse else a].append(a if reverse else b)
    path = [row[-1] if reverse else row[start]]
    visits = 0
    hits = set()

    def rec():
        nonlocal visits
        visits += 1
        if visits>1000000 or time.process_time()>deadline:
            raise TimeoutError
        if len(path)==len(suffix):
            candidate = tuple(path[::-1] if reverse else path)
            assert candidate[0]==suffix[0] and candidate[-1]==suffix[-1]
            hits.add(candidate)
            return
        prev = path[-1]
        for c in adj[prev]:
            a,b = (c,prev) if reverse else (prev,c)
            if not edges[a,b]:
                continue
            if reverse:
                if (audit.CHART[a].index(b)-17*(len(row)-len(path)))%82>=30:
                    continue
            elif (b-(b>a)-17*(start+len(path)))%82>=30:
                continue
            edges[a,b] -= 1
            path.append(c)
            rec()
            path.pop()
            edges[a,b] += 1
    rec()
    return hits,visits


def tiny():
    groups = defaultdict(list)
    for row in product([0,13,35,70],repeat=6):
        if all(a!=b for a,b in zip(row,row[1:])):
            groups[row[0],tuple(sorted(zip(row,row[1:])))].append(row)
    for rows in groups.values():
        wanted = {r for r in rows if max(running.ranks([r])[0])<30}
        for rev in [False,True]:
            assert paths(rows[0],rev,0)[0]==wanted
    return len(groups)


def admitted(row,size,d):
    ranks = running.ranks([row])[0]
    fast = all(2*(x//2)+ranks[(i+d)%len(ranks)]%2<size for i,x in enumerate(ranks))
    key = ((max(d,0),max(0,-d)),0)
    assert fast==(max(audit.invert([row],key)[0])<size)
    return fast


def options(wire):
    visits = []
    groups = []
    for b in wire:
        f,n = paths(b,False)
        g,m = paths(b,True)
        assert f==g
        visits.append([n,m])
        groups.append([b[:24]+list(x) for x in sorted(f)])
    return groups,visits


def count(wire,groups,size,d):
    totals = Counter({0:1})
    lengths = []
    best = []
    for b,opts in zip(wire,groups):
        allowed = [x for x in opts if admitted(x,size,d)]
        lengths.append(len(allowed))
        if not allowed:
            return dict(trails=lengths,qualified=0,maximum=None)
        dist = lambda x:sum(i!=j for i,j in zip(x,b))
        best.append(max(allowed,key=dist))
        new = Counter()
        for delta,num in Counter(map(dist,allowed)).items():
            for old,freq in totals.items():
                new[old+delta] += num*freq
        totals = new
    assert hamming(best,wire)==max(totals)
    if max(totals)>=199:
        samples.check_null(wire,best)
    return dict(trails=lengths,qualified=sum(n for i,n in totals.items() if i>=199),
                maximum=max(totals),witness=digest(dumps(best)))


if __name__=='__main__':
    start = time.process_time()
    deadline = start+300
    checks = tiny()
    report = []
    for c in generate(samples.load_books(),'development',False):
        try:
            w = c['wire']
            groups,visits = options(w)
            data = {}
            for size in (26,29):
                for d in range(-15,16):
                    if time.process_time()>deadline:
                        raise TimeoutError
                    data[f'{size}/{d}'] = count(w,groups,size,d)
            print(list(map(len,groups)),max(r['qualified'] for r in data.values()),flush=True)
            report.append(dict(visits=visits,sizes=list(map(len,groups)),data=data))
        except TimeoutError:
            report.append(dict(cap=True))
    write(OUT/'trails.json',dict(tiny=checks,cases=report,cpu=time.process_time()-start))
