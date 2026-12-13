"""Exact Euler twins subject to pairwise alphabet support, development only."""
from collections import Counter,defaultdict
from itertools import permutations
import time
from draws import *

import subprocess,resource
worker=subprocess.Popen([BULK/'fast'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)

def enumerate_body(row,pair,limit,cut,reverse):
    print(len(row),cut,limit,int(reverse),*row,file=worker.stdin,flush=True)
    data=iter(map(int,worker.stdout.readline().split()))
    nodes=next(data)
    if nodes>10000000:return nodes,None,None
    hist=[]
    best=[]
    for i in range(2):
        counter=Counter()
        for _ in range(next(data)):
            d,count=next(data),next(data)
            counter[d]=count
        hist.append(counter)
        best.append((max(counter),tuple(next(data) for _ in row)) if counter else None)
    assert next(data,None)==None
    return nodes,hist,best


def check_tiny():
    rng = rng_for('W608','tiny')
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
        lim = 26 if i<2 else 29
        for pair in running.PAIRS:
            key = [*pair,c['key'][-1]]
            wire=emit(c['plain'],key)
            if not samples.full(wire):continue
            prefix = audit.invert([r[:25] for r in wire],key)
            if max(map(max,prefix))>=29:
                continue
            panels = []
            joint = [Counter({0:1}),Counter({0:1}) if max(map(max,prefix))<lim else Counter()]
            witnesses = [[],[]]
            for row in wire:
                f,h,b = enumerate_body(row,pair,lim,24,False)
                r,h2,b2 = enumerate_body(row,pair,lim,24,True)
                panels.append(dict(nodes=[f,r],hist=[dict(t) for t in h] if h and h2 else None))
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
                        if max(curve)>=199 and key==c['key'] and (not m or lim!=29):
                            samples.check_null(wire,w)
                            out = running.solve(w,tables)
                            audit.verify(w,out,replay)
                            result.update(output=out,wire=w)
                    summary.append(result)
            results.append(dict(case=i,key=key,panels=panels,summary=summary))
        print(i,len(results),flush=True)
    worker.stdin.close()
    assert worker.wait()==0
    write(OUT/'fast.json',dict(native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,tiny_positive=tiny,rows=results,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
