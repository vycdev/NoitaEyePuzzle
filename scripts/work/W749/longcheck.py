"""Unlimited word length. Explicit positions, planted registry translations and two period checks."""
from collections import Counter
import json
import random
import subprocess
from time import perf_counter
from common import I,L,CELLS,TMP,books,emit,machine,save
from plants749 import enc


def free(c,seq,prev,k,space):
    m=machine(c)
    points=set()
    s,j=c.stop,0
    for g in seq:
        u=I.step(s)
        a=(m.index_of(prev,g)-I.rounded(82,u))%82
        x=(a-k[j%len(k)])%82
        if x==space:
            s,j=c.stop,0
        else:
            s,j=m.advance(u,g),j+1
            if s==0:
                return 82
            points.add(x)
        prev=g
    return len(points)


def controls():
    t=perf_counter()
    rng=random.Random(749)
    texts=books()
    cases=[]
    words=[]
    for i,c in enumerate(CELLS):
        l=i%2
        a=(27,30)[l]
        sp=a-1
        g=c.B[0] if c.frame=='c1' else 5
        X=rng.sample(range(82),a)
        # Repeated resets, 65 consecutive letters and a natural excerpt.
        xs=[sp,sp]+[j%sp for j in range(65)]+[sp,sp]+texts[l][22000:22045]
        k=[rng.randrange(82) for _ in range((1,2,41,113)[i%4])]
        words.append(k)
        seq=enc(c,g,xs,X,(k*120)[:120])
        assert free(c,seq,g,k,X[-1])==sp
        cases.append((c,seq,g))
    # First letter, then a later position where the same update is forbidden.
    for later in (False,True):
        c=L.Cell(list(range(83)),(L.P-1)*pow(16807,-1,L.P)%L.P,'c1','add','gl')
        if later:
            c.stop=(c.stop-2)*pow(16807,-1,L.P)%L.P
        cases.append((c,[1,0] if later else [0],2))
    # Force later clocks on the two largest primary classes.
    for i in [0,1]:
        c=CELLS[4+i]
        g=5
        d=3+i
        q=81 if d==3 else 0
        key=[(37*(j%d)+q*(j//d))%82 for j in range(141)]
        words.append(key)
        X=[71,55,47,19]
        xs=[0,1,2]*44+[3,3]
        seq=enc(c,g,xs,X,key)
        assert free(c,seq,g,key,X[-1])==3
        cases.append((c,seq,g))
    path=TMP/'long_controls.txt'
    with path.open('w') as f:
        print(len(cases),len(words),file=f)
        for k in words:print(len(k),*k,file=f)
        for c,seq,g in cases:emit(f,c,[seq],g)
    runs={}
    for name in ('longsets','longscan'):
        with path.open() as inp:
            out=subprocess.check_output([TMP/name,'check'],stdin=inp,text=True)
        runs[name]=[json.loads(s) for s in out.splitlines()]
    x,y=runs.values()
    assert len(x)==len(y) and all(a[:-1]==b[:-1] for a,b in zip(x,y))
    expected=0
    for n,p,d,total,hashval,*rest in x:
        c,seq,g=cases[n]
        if d==0:
            counts=Counter(free(c,seq,g,w,sp) for w in words for sp in range(82))
            assert counts==dict(rest[:-1])
            expected+=total
        if d==1:
            counts=Counter(free(c,seq,g,[(q*j)%82 for j in range(len(seq))],sp)
                           for q in range(82) for sp in range(82))
            assert counts==dict(rest[:-1])
            expected+=total
        if n>=len(cases)-2 and d==3+n-(len(cases)-2):
            assert dict(rest[:-1]).get(3,0)>0
    assert len(x)==len(cases)*3+4
    info=dict(packets=len(cases),compared=sum(r[3] for r in x),
              explicit=expected,per_native=[x[-1][-1],y[-1][-1]],elapsed=round(perf_counter()-t,4))
    print(info)
    save('long_checks',info)


if __name__=='__main__': controls()
