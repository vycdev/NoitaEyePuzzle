"""Recheck the restarting prefixes and test free timings on entire lines."""
import json
import random
import subprocess
from collections import Counter
from tape import OUT, GEN, save, check_deal, data, from_csv, books, ALPHA, D, T
from reset import cases, trial


def plants():
    rng=random.Random(700)
    prose=books()
    for i in range(16):
        first=i%2
        t=rng.randrange(82)
        seq=[T[(t+(j if i%4<2 else -j))%82] for j in range(82)]
        alpha=list(ALPHA.values())[i//4]
        src=prose[i//8]
        off=rng.randrange(len(src)-118)
        d=list(D)
        line=[]
        for c in src[off:off+118]:
            r=alpha.index(c)+1
            x=d[r]
            line.append(x)
            if first:
                d[0],d[r]=d[r],d[0]
            for a,b in seq:
                if b or not first:
                    d[a],d[b]=d[b],d[a]
            if not first:
                u=d.index(x)
                d[0],d[u]=d[u],d[0]
        yield trial(seq,D,first,len(alpha),line),True


def run():
    check_deal()
    wires=from_csv()
    assert data()==wires
    expected=[(x,y) for x,y in cases() if x[0]==4]+list(plants())
    prior=json.loads((OUT/'depth.json').read_text())
    menu=sorted([[t,m,h,A,d,first,min(row[::2])] for d,first,t,m,h,A,*row in prior['rows']
                 if min(row[::2])>=0])
    todo=[z[:-1] for z in menu if z[-1]]
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]+[[len(menu)]]+menu
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    task=subprocess.run([GEN/'long'],input=inp,text=True,stdout=subprocess.PIPE,check=True)
    controls=0
    results=[]
    for line in task.stdout.splitlines():
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==controls and all(int(v)==expected[controls][1] for v in rest)
            controls+=1
        elif name=='case':
            assert int(key)==len(results)
            results.append([*todo[int(key)],*map(int,rest)])
        else:
            assert name=='elapsed'
            secs=float(key)
            checked=int(rest[0])
    print(controls,checked,len(todo),len(results),secs)
    print(Counter((z[3],z[6],z[8]) for z in results))
    save('long.json',dict(controls=controls,short=checked,planned=len(todo),seconds=secs,
                          columns='t m h A dir first status expanded replay',rows=results))


if __name__=='__main__':
    run()
