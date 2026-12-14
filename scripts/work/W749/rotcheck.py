"""Brute-force the translation grouping, including trailing and forced separator cases."""
from itertools import product
from time import perf_counter
import json
import random
import subprocess
import sys
from common import L, CELLS, TMP, OUT, books, emit, machine, registry, save
from plants749 import trace, enc


def controls():
    t=perf_counter()
    rng=random.Random(749)
    cases=[]
    for m in (3,4,5):
        for i in range(8):
            w=3
            b=rng.sample(range(m+1),m+1)
            c=L.Cell(b,rng.randrange(1,L.P),'c1',('mul','add')[i%2],('sl','gl')[(i//2)%2])
            seqs=[]
            for n in (rng.randint(2,12),rng.randint(1,12),rng.randint(2,8)):
                g=b[0];seq=[]
                for _ in range(n):
                    g=rng.choice(c.lists[g])
                    seq.append(g)
                seqs.append(seq)
            cases.append((c,seqs,b[0],w,[(0,)+tail for tail in product(range(m),repeat=w)]))
    for later in [0,1]:
        c=L.Cell([0,2,1,3],(L.P-1)*pow(16807,-1,L.P)%L.P,'c1','add','gl')
        if later:c.stop=(c.stop-2)*pow(16807,-1,L.P)%L.P
        cases.append((c,[[1,0] if later else [0],[1,2,1]],2,3,
                      [(0,)+tail for tail in product(range(3),repeat=3)]))
    n_tiny=len(cases)
    texts=books()
    pool=[w for w in registry() if 8<=len(w)<=15]
    for i,c in enumerate(CELLS):
        l=i%2; sp=(26,29)[l]
        g=c.B[0] if c.frame=='c1' else 5
        w=rng.choice(pool)
        if i%4>=2:w=w[::-1]
        r=len(w)-1
        k=[(ord(w[(r+j)%len(w)])+79*(((r if i//4%2 else 0)+j)//len(w)))%82 for j in range(33)]
        x=list(range(sp))+[0]*(32-sp)+[sp]
        X=rng.sample(range(82),sp+1)
        panels=[x,x[:-1]]
        for j in range(7):
            while True:
                off=rng.randrange(5000,len(texts[l])-128)
                part=texts[l][off:off+104]
                if texts[l][off-1]==sp and max(map(len,L.render(part,sp+1).split()))<=32:
                    break
            panels.append(part)
        seqs=[enc(c,g,xs,X,k) for xs in panels]
        assert trace(machine(c),seqs,g,k,X[-1],32)[1]==0
        cases.append((c,seqs,g,32,[[(v-k[0])%82 for v in k]]))
    path=TMP/'rotchecks.txt'
    expected=[]
    total=0
    with path.open('w') as f:
        print(len(cases),file=f)
        for c,seqs,g,W,keys in cases:
            emit(f,c,seqs,g,W)
            print(len(keys),file=f)
            order=[4,5,0,1,2,3,6,7,8] if len(seqs)==9 else range(len(seqs))
            tally=[0]*len(seqs)
            m=machine(c)
            for k in keys:
                print(*k,file=f)
                for sp in range(c.NL):
                    total+=1
                    for j,p in enumerate(order):
                        if trace(m,[seqs[p]],g,k,sp,W)[1]: break
                        tally[j]+=1
            if len(seqs)==9:assert tally[-1]>0
            expected.append(tally)
    out=[]
    for mode in ('forward','replay'):
        with path.open() as f:
            data=subprocess.check_output([TMP/'rotsearch',mode,'check'],stdin=f,text=True)
        rows=[json.loads(line)[3:-1] for line in data.splitlines()]
        assert len(rows)==len(cases)
        start=int(mode=='replay')
        for r,want in zip(rows,expected):
            assert [v[0] for v in r[start:]]==want[start:]
        out.append(rows)
    assert all(x[1:]==y[1:] for x,y in zip(*out))
    info=dict(tiny=n_tiny,plants=len(cases)-n_tiny,nominal=total,elapsed=round(perf_counter()-t,4))
    save('rot_checks',info)
    print(info)


def report():
    meta=json.loads((OUT/'rotations.json').read_text())
    gen=json.loads((TMP/'independent.json').read_text())
    assert gen[:-1]==[meta[k] for k in ['nominal_shapes','distinct','old_registry','other_covered','new']]
    a,b=([json.loads(s) for s in (TMP/f'rot_{m}.jsonl').read_text().splitlines()]
         for m in ('forward','replay'))
    assert len(a)==len(b)==16
    cells={}
    for i,(r,s) in enumerate(zip(a,b)):
        assert r[0]==s[0]==i and r[1]==s[1]==meta['new']*82
        assert r[4:-1]==s[4:-1] and r[-1]<1500 and s[-1]<1500
        cells[CELLS[i].name]=dict(counts=[u[0] for u in r[3:-1]],tested=[r[2],s[2]],
                                  digest=[str(u[1]) for u in r[4:-1]])
    info=dict(cells=cells,totals=[sum(r[i][0] for r in a) for i in range(3,12)],
              nominal=meta['nominal_shapes']*82*16,added=meta['new']*82*16,
              opened=[sum(r[2] for r in T) for T in (a,b)],cpu=[gen[-1],a[-1][-1],b[-1][-1]])
    save('rotated',info)
    del info['cells']
    print(info)


if __name__=='__main__':
    if len(sys.argv)>1:report()
    else:controls()
