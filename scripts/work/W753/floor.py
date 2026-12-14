"""Follow-up 9. Lower bounds from a conflict graph on possible starting phases."""
import itertools as it
import subprocess
import time
from collections import Counter
import random

import cover as C
import frames as F
import phases as H


def packets():
    wires=F.eyes()
    return {f[0]:F.unmask(f,wires) for f in F.frames(max(map(len,wires))-1)}


def pairs():
    tiny,truth=zip(*H.tiny())
    tests=[(packet,n,a,k,exp[0][1]) for (packet,n,a,k,_),exp in zip(tiny,truth)]
    # Straight equal-phase prose controls.
    rng=random.Random(753)
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for rep in range(12):
            b=rng.sample(range(82),73)
            x=dict(zip(a,rng.sample(range(82),len(a))))
            rows=[]
            for h in range(2):
                t=source.index(" ",rng.randrange(len(source)-150))+1
                text=source[t:t+rng.randint(80,129)]
                if h==0:
                    text=text[:text.rindex(" ")+1]
                row=bytes((x[ch]+b[text[:j].count(" ")])%82 for j,ch in enumerate(text))
                rows.append(row)
            tests.append((rows,82,len(a),32,1))
    return tests


def compare(jobs,label,mode="direct"):
    src=F.BULK/f"{label}.in"
    with src.open("w") as dst:
        for packet,n,a,k,_ in jobs:
            print(n,a,k,len(packet),0,file=dst)
            for row in packet:
                print(len(row),*row,file=dst)
    paths=[]
    procs=[]
    for route in [0,1]:
        path=F.BULK/f"{label}_{route}.out"
        paths.append(path)
        with src.open() as inp,path.open("w") as out:
            procs.append(subprocess.Popen([F.BULK/"phases",str(route),mode],stdin=inp,stdout=out))
    assert [proc.wait() for proc in procs]==[0,0]
    result=[]
    times=[]
    for path in paths:
        parsed=[]
        for line in path.read_text().splitlines():
            ok,nodes,sec=line.split()
            parsed.append([int(ok),int(nodes)])
        assert len(parsed)==len(jobs)
        result.append(parsed)
        times.append(float(sec))
    ans=[]
    for (x,u),(y,v) in zip(*result):
        assert min(x,y)<0 or x==y
        ans.append([min(x,y),u,v])
    return ans,times


def color(decisions):
    edges=[(1<<i)|(1<<j) for (i,j),r in zip(it.combinations(range(9),2),decisions) if r[0]==0]
    allow=[all((s&edge)!=edge for edge in edges) for s in range(512)]
    return C.cover(9,allow)


if __name__=="__main__":
    start=time.process_time()
    tests=pairs()
    got,ct=compare(tests,"floor_controls")
    for record,job in zip(got,tests):
        assert record[0]==job[-1],(record,job[-1])
    print("controls",len(got),ct,flush=True)
    pk=packets()
    jobs=[(pair,82,a,32,None) for a in (37,30,27) for rows in pk.values() for pair in it.combinations(rows,2)]
    ans,elapsed=compare(jobs,"floor")
    print(Counter(r[0] for r in ans),elapsed,flush=True)
    slices=iter(ans)
    out={}
    for a in (37,30,27):
        registry={}
        for name in pk:
            decisions=list(it.islice(slices,36))
            registry[name]=dict(bound=color(decisions),pairs=decisions)
        print(a,Counter(t["bound"] for t in registry.values()),flush=True)
        out[a]=registry
    F.save("floor.json",dict(tiny=len(tests)-24,prose=24,
                             control_cpu=ct,cpu=elapsed,answers=out,python_cpu=time.process_time()-start))
