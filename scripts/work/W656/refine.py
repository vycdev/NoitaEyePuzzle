from time import process_time as cpu
from itertools import permutations
from collections import Counter
from pack import save, rng, rows, verify
from minimum import load, strict
from support import color, complete


def bound(arcs,k):
    degree = Counter(x for pair in arcs for x in pair)
    over = {x:d-k for x,d in degree.items() if d>k}
    successors = {x:{v for u,v in arcs if x==u and v in over} for x in over}
    discount = sum(x in successors[z] for x in over for y in successors[x]
                   for z in successors[y] if min(x,y,z)==x)
    return max(0,sum(over.values())-discount)


def tiny():
    counts = []
    for n in range(3,6):
        forms = [p for p in permutations(range(n)) if sum(x!=v for x,v in enumerate(p))==3
                 and all(p[p[p[x]]]==x for x in range(n))]
        checks = 0
        for p in forms:
            for q in forms:
                if any(a==b for a,b in zip(p,q)):
                    continue
                choices = [[(x,y) for x,y in enumerate(r) if x!=y] for r in (p,q)]
                for m in range(64):
                    arcs = {a for j,a in enumerate(sum(choices,[])) if m>>j&1}
                    assert sum(bool(arcs.intersection(c)) for c in choices)<=len(arcs)-bound(arcs,2)
                    checks+=1
        counts.append(checks)
    return counts


def merge(arcs,k,saving,rand):
    rem = set(arcs)
    used = set()
    groups = []
    degree = Counter(x for e in rem for x in e)
    while saving:
        if k>=31:
            over = {x for x in degree if degree[x]>k}
            if not over:
                return
            x = max(sorted(over),key=degree.get)
            options = []
            for u in range(83):
                if (u,x) not in rem:
                    continue
                for v in range(83):
                    if v==u or (x,v) not in rem or (v,u) in used:
                        continue
                    full = (v,u) in rem
                    if full and (v not in over or u not in over or saving<2):
                        continue
                    options.append((full,(66,5) in ((u,x),(x,v)),rand.random(),(u,x,v)))
        else:
            a,b = max(sorted(rem),key=lambda e:(max(degree[x] for x in e),rand.random()))
            if (66,5) in rem:
                a,b = 66,5
            options = []
            for c in range(83):
                if c in (a,b) or (b,c) in used or (c,a) in used:
                    continue
                left,right = (b,c) in rem,(c,a) in rem
                if not 0<left+right<=saving:
                    continue
                score = sum(1000*max(0,degree[v]-k+1)+degree[v]
                            for v,ok in [(a,right),(b,left),(c,left and right)] if ok)
                options.append((score,rand.random(),(a,b,c)))
        if not options:
            return
        a,b,c = max(options)[-1]
        tri = {(a,b),(b,c),(c,a)}
        degree.subtract(x for e in tri&rem for x in e)
        degree.update((a,b,c))
        saving -= len(tri&rem)-1
        rem -= tri
        used.update(tri)
        groups.append((a,b,c))
    if max(degree.values())>k:
        return
    return groups+sorted(rem),used|rem


def fill_empty(groups,used,rand):
    # Preassign the missing cycles, keeping distinct arcs.
    used = used.copy()
    result = []
    for g in groups:
        ready = [a for a in g if a]
        pool = sorted(set(range(83))-{x for a in g for x in a})
        while len(ready)<27:
            rand.shuffle(pool)
            t = next(((x,y,z) for x in pool for y in pool if x!=y and (x,y) not in used
                      for z in pool if z not in (x,y) and (y,z) not in used and (z,x) not in used),None)
            if t is None:
                return
            x,y,z = t
            used.update(((x,y),(y,z),(z,x)))
            ready.append(t)
            for x in t:
                pool.remove(x)
        result.append(ready)
    return complete(result,used,rand)


def main():
    print(tiny(),flush=True)
    arcs,pay = [set((x,y) for b in load() for x,y in zip(b[t:],b[t+1:])) for t in (0,1)]
    for k in [19]+list(range(31,42)):
        target = [min(27*k,len(e)-bound(e,k)) for e in (arcs,pay)]
        start = cpu()
        fails = Counter()
        for i in range(256):
            if cpu()-start>880:
                break
            rand = rng('refine'+str(k),i)
            b = merge(arcs,k,len(arcs)-target[0],rand)
            if not b:
                fails['merge']+=1
                continue
            units,used = b
            groups,steps = color(units+[()]*(27*k-len(units)),k,rand)
            if not groups:
                fails['color']+=1
                continue
            bank = fill_empty(groups,used,rand)
            if not bank:
                fails['fill']+=1
                continue
            p = rows(bank,83,False)
            strict(p)
            verify(p,arcs,83,k,True)
            support = [sum(bool({(x,y),(y,z),(z,x)}&e) for g in bank for x,y,z in g)
                       for e in (arcs,pay)]
            if support!=target:
                fails['target']+=1
                continue
            save('refine'+str(k),dict(triples=bank,steps=steps,fails=fails,cpu=cpu()-start,target=target))
            break
        print(k,target,dict(fails),cpu()-start,flush=True)


if __name__=='__main__':
    main()
