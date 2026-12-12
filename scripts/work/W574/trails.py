"""Exact Euler twins subject to pairwise alphabet support, development only."""
from collections import Counter,defaultdict
from itertools import permutations
import time
from draws import *

class Cap(Exception):
    pass


def enumerate_body(row,pair,limit,cut,reverse):
    # Forward uses direct rank and subtraction. Reverse uses explicit lists
    # and the inverse matrix, constructing a path from the required end.
    n = len(row)
    hist = [Counter(),Counter()]
    best = [None,None]
    nodes = 0
    links = defaultdict(Counter)
    path = row[:cut]+[None]*(n-cut)
    path[cut],path[-1] = row[cut],row[-1]
    for x,y in zip(row[cut:],row[cut+1:]):
        if reverse:
            links[y][x]+=1
        else:
            links[x][y]+=1

    def visit(i,dist,large):
        nonlocal nodes
        nodes+=1
        if nodes>10_000_000:
            raise Cap
        if i==(cut if reverse else n-1):
            for m,lim in enumerate([29,limit]):
                if large<lim:
                    hist[m][dist]+=1
                    tag = (dist,tuple(path))
                    best[m] = max(tag,best[m] or tag)
            return
        j = i-1 if reverse else i+1
        edges = links[path[i]]
        for x,multiplicity in edges.items():
            if not multiplicity or j in (cut,n-1) and x!=row[j]:
                continue
            path[j] = x
            end = i if reverse else j
            high = large
            if end==n-1 and end%2:
                p,z = path[end-1:end+1]
                rank = audit.CHART[p].index(z) if reverse else z-int(z>p)
                high = max(high,(rank-17*end)%82)
            elif reverse and end%2:
                t = end
                uv = [(audit.CHART[path[l-1]].index(path[l])-17*l)%82 for l in (t,t+1)]
                high = max(high,*audit.matrix(uv,*pair,True))
            elif not reverse and end%2==0:
                u,v = running.ranks([path[end-2:end+1]])[0]
                high = max(high,*running.restore([(u-17*(end-2))%82,(v-17*(end-2))%82],pair))
            if high<29:
                edges[x]-=1
                visit(j,dist+(x!=row[j]),high)
                edges[x]+=1
    try:
        visit(n-1 if reverse else cut,0,0)
    except Cap:
        return nodes,None,None
    return nodes,hist,best


def check_tiny():
    rng = rng_for('W574','tiny')
    passed = 0
    for _ in range(120):
        n = rng.randint(6,10)
        pair = rng.choice(running.PAIRS)
        row = [66]
        while len(row)<n:
            x = rng.randrange(5)
            if x!=row[-1]:
                row.append(x)
        hist = [Counter(),Counter()]
        for p in set(permutations(row[3:-1])):
            new = row[:3]+list(p)+row[-1:]
            if Counter(zip(new,new[1:]))!=Counter(zip(row,row[1:])):
                continue
            large = max(audit.invert([new],(*pair,0))[0][3:])
            for k,lim in enumerate([29,26]):
                if large<lim:
                    hist[k][hamming([row],[new])]+=1
        for direction in [True,False]:
            assert enumerate_body(row,pair,26,2,direction)[1]==hist
        passed+=bool(hist[0])
    return passed


def convolution(a,b):
    out = Counter()
    for x,f in a.items():
        for y,g in b.items():
            out[x+y]+=f*g
    return out


def main():
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    tiny = check_tiny()
    results = []
    for i,c in enumerate(generate(books,'development',False)):
        wire = c['wire']
        lim = 26 if i<2 else 29
        for pair in running.PAIRS:
            key = [*pair,c['key'][-1]]
            prefix = audit.invert([r[:25] for r in wire],key)
            if max(map(max,prefix))>=29:
                continue
            panels = []
            joint = [Counter({0:1}),Counter({0:1}) if max(map(max,prefix))<lim else Counter()]
            witnesses = [[],[]]
            for row in wire:
                f,h,b = enumerate_body(row,pair,lim,24,False)
                r,h2,b2 = enumerate_body(row,pair,lim,24,True)
                panels.append(dict(nodes=[f,r],hist=h if h2 else None))
                if h is None or h2 is None:
                    continue
                assert h==h2 and b==b2
                for m in range(2):
                    joint[m] = convolution(joint[m],h[m])
                    if b[m]:
                        witnesses[m].append(list(b[m][1]))
            summary = []
            if all(p['hist'] for p in panels):
                for m,curve in enumerate(joint):
                    result = dict(total=sum(curve.values()),maximum=max(curve,default=None),
                                  eligible=sum(f for x,f in curve.items() if x>=199))
                    if curve:
                        w = witnesses[m]
                        decoded = audit.invert(w,key)
                        assert max(map(max,decoded))<(lim if m else 29)
                        assert emit(decoded,key)==w and hamming(wire,w)==max(curve)
                        for x,y in zip(wire,w):
                            assert x[:25]==y[:25] and x[-1]==y[-1]
                            assert Counter(zip(x,x[1:]))==Counter(zip(y,y[1:]))
                        if max(curve)>=199:
                            samples.check_null(wire,w)
                            out = running.solve(w,tables)
                            audit.verify(w,out,replay)
                            result.update(output=out,wire=w)
                    summary.append(result)
            results.append(dict(case=i,key=key,panels=panels,summary=summary))
            print(i,key,[(s['total'],s['maximum']) for s in summary],flush=True)
    write(OUT/'trails.json',dict(tiny_positive=tiny,rows=results,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
