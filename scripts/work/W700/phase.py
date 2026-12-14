"""Periodic carried hold-first tests. Pass either 1 or -1."""
from itertools import product
import random
import subprocess
import sys
from tape import (D,T,GEN,ALPHA,books,data,from_csv,check_deal,save)
from warm import initial


def tiny():
    # Three nonzero slots. Entire periodic orbit, all legal nonempty arcs,
    # every initial time, every possible pair of inter-event advances.
    count=0
    for tape in ([(3,1),(2,1),(1,0)],[(1,0),(2,1),(3,1)],[(1,1),(2,3),(3,0)]):
        frames=[]
        d=list(range(4))
        while True:
            for a,b in tape:
                frames.append(d[:])
                if b:
                    d[a],d[b]=d[b],d[a]
            if d==list(range(4)):
                break
        P=len(frames)
        for width,lo in product(range(1,4),range(1,4)):
            sites={(lo-1+i)%3+1 for i in range(width)}
            for requests in product(range(1,4),repeat=3):
                ready=set(range(P))
                for x in requests[::-1]:
                    ready={(u-v)%P for u in ready for v in range(4)}
                    ready={t for t in ready if frames[t].index(x) in sites}
                actual=set()
                for t in range(P):
                    for step,step2 in product(range(4),repeat=2):
                        v=[t,(t+step)%P,(t+step+step2)%P]
                        if all(frames[u].index(x) in sites for u,x in zip(v,requests)):
                            actual.add(t)
                assert actual==ready
                count+=1
    return count


def controls(dr):
    rng=random.Random(700)
    prose=books()
    period=4484*82
    for i in range(36):
        f=1 if i%2 else 3
        h=(i//2)%2
        prefix=[D[74+i%9],66,5][:f]
        ab=list(ALPHA.values())[(i//4)%4]
        text=prose[(i//8)%2]
        j=rng.randrange(len(text)-130)
        width=len(ab)
        lo=rng.randrange(1,83)
        clock=period-1 if i<9 else rng.randrange(period)
        offset=(clock*dr)%period
        # Apply the warm-up to D then preload. Zero is fixed, so the two
        # possible orders coincide.
        d=initial(2,offset,prefix if h else [D[0]])
        line=prefix[:]
        t=(offset-(dr<0))%82
        for c in text[j:j+130]:
            r=1+(lo-1+ab.index(c))%82
            line.append(d[r])
            d[r],d[0]=d[0],d[r]
            for _ in range(rng.randrange(83)):
                a,b=T[t]
                if b:
                    d[a],d[b]=d[b],d[a]
                t=(t+dr)%82
        yield [lo,width,f,h,len(line),clock,*line]


def run(dr):
    check_deal()
    wires=from_csv()
    assert data()==wires
    checked=tiny()
    tests=list(controls(dr))
    rows=[[len(x),*x] for x in wires]+[[len(tests)]]+tests
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    process=subprocess.Popen([GEN/'phase',str(dr)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    process.stdin.write(inp)
    process.stdin.close()
    report=[]
    for line in process.stdout:
        print(line.strip(),flush=True)
        report.append(line.strip())
    assert process.wait()==0 and len(report)==26
    save('phase_%s.json'%dr,dict(tiny=checked,full=len(tests),
                                 columns='direction f h width blocks commonPhases best replay',
                                 report=report))


if __name__=='__main__':
    run(int(sys.argv[1]))
