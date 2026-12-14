"""One exceptional clock. Exhaustive small q,b,e controls and independent registry generation."""
from itertools import product
import hashlib
import json
import random
import subprocess
import sys
import time
from common import L, CELLS, TMP, OUT, books, emit, machine, registry, save
from plants749 import trace, enc
from aliases import shapes


def check():
    t=time.perf_counter()
    rng=random.Random(749)
    cases=[]
    for m in (3,4):
        for d in range(1,5):
            for e in range(6):
                B=rng.sample(range(m+1),m+1)
                c=L.Cell(B,rng.randrange(1,L.P),'c1',rng.choice(['add','mul']),rng.choice(['gl','sl']))
                seqs=[]
                for length in (13,11,8):
                    seq=[]
                    g=B[0]
                    for _ in range(length):
                        g=rng.choice(c.lists[g])
                        seq.append(g)
                    seqs.append(seq)
                cases.append((c,seqs,B[0],5,d,rng.randrange(m) if d<4 else 0,e))
    tiny=len(cases)
    texts=books()
    for i,c in enumerate(CELLS):
        l=i%2; sp=(26,29)[l]
        X=rng.sample(range(82),sp+1)
        g=c.B[0] if c.frame=='c1' else 5
        d=1+i//4
        e=(0,32,1,16,32,0,9,21)[i%8]
        b=rng.sample(range(82),d)
        q=0 if d==4 else 81
        k=[(b[j%d]+q*(j//d))%82 for j in range(33)]
        k[e]=(k[e]+49)%82
        x=list(range(sp))+[0]*(32-sp)+[sp]
        texts_i=[x,x[:-1]]
        for _ in range(7):
            while True:
                off=rng.randrange(5000,len(texts[l])-128)
                part=texts[l][off:off+104]
                if texts[l][off-1]==sp and max(map(len,L.render(part,sp+1).split()))<=32:
                    break
            texts_i.append(part)
        seqs=[enc(c,g,xs,X,k) for xs in texts_i]
        assert trace(machine(c),seqs,g,k,X[-1],32)[1]==0
        cases.append((c,seqs,g,32,d,q,e))
    path=TMP/'edit_checks.txt'
    with path.open('w') as f:
        print(len(cases),file=f)
        for c,seqs,g,W,d,q,e in cases:
            emit(f,c,seqs,g,W)
            print(d,q,e,file=f)
    results=[]
    for mode in ('boundary','hits'):
        with path.open() as inp:
            out=subprocess.check_output([TMP/('edit_'+mode),'check'],stdin=inp,text=True)
        rows=[json.loads(line)[5:-1] for line in out.splitlines()]
        assert len(rows)==len(cases)
        for i,(c,seqs,g,W,d,q,e) in enumerate(cases):
            if i>=tiny:
                assert rows[i][-1][0]>0
                continue
            order=[0,1,2] if mode=='boundary' else [1,0,2]
            expected=[[0,0] for _ in range(3)]
            m=machine(c)
            for num,base in enumerate(product(range(c.NL),repeat=d+1)):
                k=[(base[-1-j%d]+q*(j//d))%c.NL for j in range(W+1)]
                k[e]=base[0]
                for n,p in enumerate(order):
                    if trace(m,[seqs[p]],g,k,0,W)[1]:break
                    expected[n][0]+=1
                    expected[n][1]+=num
            assert expected==rows[i],(mode,i,expected,rows[i])
        results.append(rows)
    assert all(x[1:]==y[1:] for x,y in zip(*results))
    info=dict(tiny=tiny,assignments=sum(c.NL**(d+1) for c,_,_,_,d,_,_ in cases[:tiny]),
              planted_counts=[r[-1][0] for r in results[0][tiny:]],elapsed=round(time.perf_counter()-t,4))
    save('edit_checks',info)
    print(info,flush=True)


def registry_edits():
    t=time.perf_counter()
    menu=set()
    for sig in shapes(registry(),33):
        k=bytes(sig)
        for delta in range(82):
            menu.add(bytes([0])+bytes((x-delta)%82 for x in k[1:]))
        for j in range(1,33):
            for v in range(82):
                menu.add(k[:j]+bytes([v])+k[j+1:])
    digest=hashlib.sha256()
    with (TMP/'edited.bin').open('wb') as f:
        for h in sorted(menu):
            digest.update(h)
            f.write(h)
    info=dict(count=len(menu),bytes=33*len(menu),sha256=digest.hexdigest(),
              elapsed=round(time.perf_counter()-t,4))
    save('edit_registry',info)
    print(info,flush=True)


if __name__=='__main__':
    check()
    registry_edits()
