"""Generate physical source traces for C, stripped of block labels."""
from itertools import product
from time import perf_counter
import subprocess
import csv
from collections import Counter
import json
from pools import STOPS,BASES,DRAWS,STARTS,bank,observations
from physical import csv_data,play
from rows import (UPDATES,GEN,OUT,Key,EN,FI,BOOKS,DEAL,NUM,receipt,save)
from main import header


def families(pool,sources,stop,mode,wires,cut,op,extra):
    # Literal shuffled index vectors (gather direction).
    from physical import prepare,shuffle
    if op=='mix':
        _,s=prepare(stop)
        for _ in NUM:
            s=shuffle(list(range(82)),s,mode)
        if extra:
            s=shuffle(list(NUM),s,mode)
        sequence=[]
        for _ in range(max(map(len,wires))-cut):
            p=list(range(82))
            s=shuffle(p,s,mode)
            sequence.append(p)
    for g in sources:
        visits=[[(j-cut,w[j]) for j in range(cut,len(w)) if w[j-1]==g] for w in wires]
        family=set()
        for row in pool[g]:
            mask=0
            for line in visits:
                active=row.copy()
                for time,x in line:
                    r=active.index(x)
                    mask |= 1<<r
                    if op=='move':
                        active.append(active.pop(r))
                    if op=='swap':
                        active[r],active[-1]=active[-1],active[r]
                    if op=='mix':
                        active=[active[j] for j in sequence[time]]
            family.add(mask)
        yield sorted(family)


def top(wires,cut):
    targets=observations(wires,cut,False)
    return sorted(NUM,key=lambda x:(-len(targets[x]),x))[:8]


def controls():
    n=0
    for stop,base,mode in product(STOPS,BASES,DRAWS):
        pool=bank(stop,base,mode)
        for op in UPDATES:
            for book,text in ((BOOKS['ENlast'],EN),(BOOKS['FIfirst'],FI)):
                k=Key(stop,base,mode,'D','c1',op)
                wires=[play(k,m,header(k,m),bytes(map(book.index,text)))[0] for m in range(9)]
                for fam in families(pool,top(wires,1),stop,mode,wires,1,op,0):
                    assert any(u<1<<len(book) for u in fam)
                n+=1
    return n


def emit():
    wires=csv_data()
    sources={cut:top(wires,cut) for cut in STARTS}
    with (GEN/'families.txt').open('w') as stream:
        for w in wires:
            print(len(w),*w,file=stream)
        for stop,base,mode in product(STOPS,BASES,DRAWS):
            pool=bank(stop,base,mode)
            for cut,op in product(STARTS,UPDATES):
                for extra in ((0,82) if cut==2 and op=='mix' else (0,)):
                    for fam in families(pool,sources[cut],stop,mode,wires,cut,op,extra):
                        print(len(fam),*('%x'%u for u in fam),file=stream)
    return sources


def main():
    before=perf_counter()
    n=controls()
    checks=perf_counter()
    sources=emit()
    then=perf_counter()
    print('physical complete',n,sources,then-before,flush=True)
    with (GEN/'families.txt').open() as f, (OUT/'eight.csv').open('w') as out:
        r=subprocess.run([GEN/'eight'],stdin=f,stdout=out,stderr=subprocess.PIPE,check=True)
    stats=json.loads(r.stderr)
    results=list(csv.DictReader((OUT/'eight.csv').open()))
    assert len(results)==168
    stats.update(prose=n,sources=sources,seconds=[checks-before,then-checks,perf_counter()-then],
                 counts=Counter(r['status'] for r in results),bulk=receipt(GEN/'families.txt'))
    save('eight.json',stats)
    print(stats)


if __name__=='__main__':
    main()
