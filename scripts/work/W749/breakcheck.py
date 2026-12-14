"""Brute-force phase census, followed by planted comparisons at full modulus."""
import json
from itertools import product
import random
from time import perf_counter
import subprocess
from common import L,CELLS,TMP,books,emit,machine,save
from plants749 import trace, enc


def brute(c, seqs, prev, W, d, q, reverse):
    counts = [[0,0] for _ in seqs]
    seqs = seqs[:]
    if reverse:
        seqs[:2]=seqs[1::-1]
    m = machine(c)
    for num, b in enumerate(product(range(c.NL),repeat=d)):
        k=[(b[-1-j%d]+q*(j//d))%c.NL for j in range(W+1)]
        for idx,seq in enumerate(seqs):
            if trace(m,[seq], prev, k, 0, W)[1]:
                break
            counts[idx][0] += 1
            counts[idx][1] += num
    return counts


def controls():
    t = perf_counter()
    rng = random.Random(749)
    cases = []
    for m in [2,3,5]:
        for d in range(1,10):
            if m**d>4000:
                continue
            for q in range(m):
                W=rng.choice([2,4,8,11])
                B=rng.sample(range(m+1),m+1)
                c=L.Cell(B,rng.randrange(1,L.P),'c1',rng.choice(['add','mul']),rng.choice(['gl','sl']))
                seqs=[]
                for length in (14,9,13):
                    g=B[0]
                    seq=[]
                    for _ in range(length):
                        g=rng.choice(c.lists[g])
                        seq.append(g)
                    seqs.append(seq)
                cases.append((c,seqs,B[0],W,d,q))
    for f in [0,1]:
        B = [0,2,1,3]
        c = L.Cell(B,(L.P-1)*pow(16807,-1,L.P)%L.P,'c1','add','gl')
        if f:
            c.stop = (c.stop-2)*pow(16807,-1,L.P)%L.P
        cases.append((c,[[1,0] if f else [0], [1,3,0]],2,3,3,1))
    tiny=len(cases)
    texts = books()
    for i,c in enumerate(CELLS):
        d = 2+(i//2)%4
        l=i%2
        sp=(26,29)[l]
        X=rng.sample(range(82),sp+1)
        prev = c.B[0] if c.frame=='c1' else 5
        b=rng.sample(range(82),d)
        q=(79 if (i//8) else 0)
        k=[(b[j%d]+q*(j//d))%82 for j in range(33)]
        panels=[[0]*32+[sp],list(range(sp))]
        for n in (112,109,128,121,90,116,93):
            while True:
                off=rng.randrange(5000,len(texts[l])-n)
                x=texts[l][off:off+n]
                if texts[l][off-1]==sp and max(map(len,L.render(x,sp+1).split()))<=32:
                    break
            panels.append(x)
        seqs=[enc(c,prev,xs,X,k) for xs in panels]
        assert trace(machine(c),seqs,prev,k,X[-1],32)[1]==0
        cases.append((c,seqs,prev,32,d,q))
    # Stress unused phases: short words never see most positions, even at d=9.
    for d in (6,7,8,9):
        c=CELLS[d]
        prev=c.B[0] if c.frame=='c1' else 5
        k=[(34*(j%d)+81*(j//d))%82 for j in range(33)]
        seqs=[enc(c,prev,[0,1,2], [3,67,81],k)]*3
        cases.append((c,seqs,prev,32,d,81))
    path = TMP/'boundary_checks.txt'
    with path.open('w') as f:
        print(len(cases),file=f)
        for c,seqs,prev,W,d,q in cases:
            emit(f,c,seqs,prev,W)
            print(d,q,file=f)
    results = {}
    for method in ('boundary','hits'):
        with path.open('r') as f:
            out = subprocess.check_output([TMP/method,'check'],stdin=f,text=True)
        results[method]=[json.loads(s)[5:-1] for s in out.splitlines()]
        assert len(results[method])==len(cases)
        for i,row in enumerate(results[method]):
            if i<tiny:
                expected=brute(*cases[i],method=='hits')
                assert row==expected,(i,method,row,expected)
            else:
                assert row[-1][0]>0
                if i>=tiny+16:
                    assert row[-1][0]>=82**(cases[i][-2]-3)
    for x,y in zip(*results.values()):
        assert x[1:]==y[1:]
    info=dict(tiny=tiny,tiny_assignments=sum(c.NL**d for c,_,_,_,d,_ in cases[:tiny]),
              plants=[r[-1][0] for r in results['hits'][tiny:]],seconds=round(perf_counter()-t,4))
    print(info)
    save('boundary_checks',info)


if __name__=='__main__':
    controls()
