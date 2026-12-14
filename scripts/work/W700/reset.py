"""Small exhaustive and language controls for the restarting prefix test."""
import itertools
import random
import subprocess
from collections import Counter
from tape import OUT, GEN, ALPHA, D, T, books, save, check_deal, data, from_csv


def possible(tape,d,first,A,line):
    states={tuple(d)}
    for x in line:
        after=set()
        for deck in states:
            u=list(deck)
            r=u.index(x)
            if not 1<=r<=A:
                continue
            if first:
                u[0],u[r]=u[r],u[0]
            for t in range(len(tape)+1):
                q=u[:]
                if not first:
                    i=q.index(x)
                    q[0],q[i]=q[i],q[0]
                after.add(tuple(q))
                if t<len(tape):
                    a,b=tape[t]
                    if not first or (a and b):
                        u[a],u[b]=u[b],u[a]
        states=after
    return bool(states)


def trial(seq,d,first,A,line):
    return [len(d),first,A,len(seq),len(line),*itertools.chain.from_iterable(seq),*d,*line]


def cases():
    for seq in ([(3,1),(2,0),(1,0)],[(1,0),(2,2),(3,2)],[(1,2),(3,2),(2,0)]):
        for first,A in itertools.product((0,1),(1,2,3)):
            for line in itertools.product(range(4),repeat=4):
                d=list(range(4))
                yield trial(seq,d,first,A,line),possible(seq,d,first,A,line)
    rng=random.Random(700)
    prose=books()
    for i in range(32):
        first=i%2
        t=rng.randrange(82)
        seq=[T[(t+(j if i%4<2 else -j))%82] for j in range(82)]
        alpha=list(ALPHA.values())[i//4%4]
        src=prose[i//8%2]
        off=rng.randrange(len(src)-12)
        d=list(D)
        line=[]
        for c in src[off:off+12]:
            r=alpha.index(c)+1
            x=d[r]
            line.append(x)
            if first:
                d[0],d[r]=d[r],d[0]
            for a,b in seq[:rng.randrange(83)]:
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
    expected=list(cases())
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    process=subprocess.run([GEN/'reset'],input=inp,stdout=subprocess.PIPE,text=True,check=True)
    results=[]
    controls=0
    capped=0
    for line in process.stdout.splitlines():
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==controls
            v=int(rest[0])
            if v<0:
                assert controls>=4608
                capped+=1
            else:
                assert v==expected[controls][1]
            controls+=1
        elif name=='controls':
            assert int(key)==controls==len(expected)
        elif name=='case':
            assert int(key)==len(results)
            results.append(list(map(int,rest)))
        else:
            assert name=='elapsed'
            secs=float(key)
    print(controls,capped,len(results),secs)
    print(Counter((z[1],z[5],z[6],z[9] if len(z)>9 else None) for z in results))
    save('reset.json',dict(controls=controls,capped_controls=capped,seconds=secs,
                           columns='dir first t m h A status12 expanded peak [status16 expanded peak]',
                           rows=results))


if __name__=='__main__':
    run()
