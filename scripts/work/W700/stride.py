"""Periodic carried hold-first tests. Pass either 1 or -1."""
from itertools import product
import random
import subprocess
import sys
from tape import (D,T,GEN,ALPHA,books,data,from_csv,check_deal,save)
from warm import initial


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
        stride=rng.randrange(1,41)
        clock=period-1 if i<9 else rng.randrange(period)
        offset=(clock*dr)%period
        # Apply the warm-up to D then preload. Zero is fixed, so the two
        # possible orders coincide.
        d=initial(2,offset,prefix if h else [D[0]])
        line=prefix[:]
        t=(offset-(dr<0))%82
        for c in text[j:j+130]:
            r=1+(lo-1+stride*ab.index(c))%82
            line.append(d[r])
            d[r],d[0]=d[0],d[r]
            for _ in range(rng.randrange(83)):
                a,b=T[t]
                if b:
                    d[a],d[b]=d[b],d[a]
                t=(t+dr)%82
        yield [lo,stride,width,f,h,len(line),clock,*line]


def run(dr):
    check_deal()
    wires=from_csv()
    assert data()==wires

    tests=list(controls(dr))
    rows=[[len(x),*x] for x in wires]+[[len(tests)]]+tests
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    process=subprocess.Popen([GEN/'stride',str(dr)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    process.stdin.write(inp)
    process.stdin.close()
    report=[]
    for line in process.stdout:
        if not line.startswith("step"): print(line.strip(),flush=True)
        report.append(line.strip())
    assert process.wait()==0 and len(report)==482
    import json
    from tape import OUT
    prior=json.loads((OUT/('phase_%s.json'%dr)).read_text())['report']
    for row in report[1:13]:
        _,_,f,h,width,n,p,q=row.split()
        assert any(z.split()[:7]==['sweep',str(dr),f,h,width,p,q] for z in prior)
    save('stride_%s.json'%dr,dict(full=len(tests),
                                columns='stride f h width tested passed blockPhases',
                                report=report))


if __name__=='__main__':
    run(int(sys.argv[1]))
