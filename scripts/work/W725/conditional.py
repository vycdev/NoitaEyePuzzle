"""Capacity 37 given both copies. Compile necessary constraints, no path output."""
import itertools as it
import json
import random
import subprocess
import sys
import time
from automata import compile_rows, job
from decision import brute
from model import (ALPHA, CAP, COPY, SEED, TMP, Cell, books, cells, encode, literal,
                   KEYWORDS, save, wires)
from independent import Reference, digits


def native(jobs,other=False,timeout=240):
    path=TMP/('copy_audit' if other else 'copy')
    raw=subprocess.check_output([str(path)],text=True,input=''.join(jobs),timeout=timeout)
    out=[list(map(int,s.split())) for s in raw.splitlines()]
    assert len(out)==len(jobs)
    return out


def controls(other):
    jobs=[]
    exact=[]
    for p,q in it.product(it.permutations(range(3)),repeat=2):
        for m in (1,2):
            c=Cell('tiny','g',1,m,bytes(range(4)),(bytes(p),bytes(q)))
            ref=Reference(c,True)
            # Fixed first fork at c1 and second at c4. Vary both fork glyphs.
            w=bytes([0,1,3,2,1,3,2])
            for i,j in it.product(range(1,4),repeat=2):
                v=[0,i]
                for y in (1,0,j-1,2,1):
                    v.append(y+(y>=v[-1]))
                for u in (bytes(v),bytes([0,i,0,2,j,0,3]) if j!=2 else w):
                    ws=[w,u]
                    machine=compile_rows(c,ws,other,split=1,gap=1,length=2,end=7)
                    for n in (1,2,3):
                        exact.append(brute(ref,ws,n,(2,3,5,6))[0])
                        jobs.append(job(machine,n,1,1))
    results=native(jobs,other)
    assert 0<sum(exact)<len(exact) and all(v[0]>=t for v,t in zip(results,exact))
    tiny=dict(n=len(exact),true=sum(exact),live=sum(v[0] for v in results))
    # Positive copies, including different ciphertexts. Test bounded engines on
    # a projected 9-letter alphabet, as well as forced paths through 37 ranks.
    rng=random.Random(SEED)
    jobs=[]
    counts=[0,0]
    for lang,book,_ in books():
        for c in cells([4,3]):
            offset=rng.randrange(len(book)-130)
            excerpt=book[offset:offset+110]
            key=literal(lang,KEYWORDS[lang],rng.randrange(82))
            letters='AIMNOSTU '
            s=''.join(letters[ALPHA[lang].index(ch)%len(letters)] for ch in excerpt)
            right=list(s)
            for k in (*range(25,29),*range(33,37)):
                t=k-c.start
                right[t]=rng.choice([x for x in letters if x!=s[t] and
                                     key[x][1]^key[s[t]][1]==lang])
            ws=[encode(c,i,text,key) for i,text in enumerate((s,right))]
            counts[int(any(ws[0][k]!=ws[1][k] for k in COPY))]+=1
            machine=compile_rows(c,ws,other)
            jobs.append(job(machine,9,5,3))
    assert all(v[0]==1 for v in native(jobs,other))
    full=[]
    for c in cells([4,3]):
        key={i:(r,int(other) if i<19 else rng.randrange(2))
             for i,r in enumerate(rng.sample(range(82),37))}
        s=list(range(19))+[rng.randrange(19) for _ in range(30)]+list(range(19,37))+[rng.randrange(37) for _ in range(32)]
        right=s[:]
        for k in (*range(25,29),*range(33,37)):
            i=k-c.start
            right[i]=(s[i]+1)%19
        ws=[encode(c,i,text,key) for i,text in enumerate((s,right))]
        machine=compile_rows(c,ws,other)
        full.append(job(machine,37,19,7,20))
    outputs=native(full,other)
    assert all(v[6]==1 and v[2]==1 for v in outputs),outputs
    return dict(tiny=tiny,small=counts,full=len(full))


def pilot(other):
    rng=random.Random(SEED)
    print(controls(other),flush=True)
    for c in list(cells([4,3]))[::1]:
        if c.stop not in ('D9','D') or c.direction!='g' or c.start!=1:continue
        # Simulate the published equality mask over no-double wires, without key choices.
        ws=[bytearray(c.frame(i)) for i in range(2)]
        for k in range(c.start,99):
            for i in range(2):
                choices=[x for x in c.B if x!=(ws[i][-1] if k>c.start else c.previous())]
                if not i and k in (29,37):
                    a,b=sorted(c.B.index(w[-1]) for w in ws)
                    choices=[x for x in choices if c.B.index(x)<a or c.B.index(x)>b]
                if i and (k<25 or k in COPY):
                    x=ws[0][-1]
                    assert x in choices
                else:
                    if i and k<50:choices.remove(ws[0][-1])
                    x=rng.choice(choices)
                ws[i].append(x)
        machine=compile_rows(c,ws,other)
        print(c.name,'max width',max(map(len,machine),default=0),flush=True)
        for bits in (8,10):
            begin=time.perf_counter()
            line=native([job(machine,37,19,bits,500)],other)[0]
            print(c.name,bits,line,round(time.perf_counter()-begin,4),flush=True)


def run(other,base,seconds):
    start=time.perf_counter()
    name='conditional_audit.json' if other else 'conditional.json'
    stats=dict(controls=controls(other),base=base,limit_seconds=seconds,records={})
    print(stats,flush=True)
    ws=(digits() if other else wires())[:2]
    for m in (4,3):
        for c in cells([m]):
            machine=compile_rows(c,ws,other)
            begin=time.perf_counter()
            try:
                line=native([job(machine,37,19,base,CAP)],other,seconds)[0]
                assert line[1]<=CAP
            except subprocess.TimeoutExpired:
                line=None
            stats['records'][c.name]=dict(queries=len(machine),width=max(map(len,machine),default=0),
                                           seconds=time.perf_counter()-begin,counts=line)
            stats['seconds']=time.perf_counter()-start
            save(name,stats)
            print(c.name,stats['records'][c.name],flush=True)


if __name__=='__main__':
    other='other' in sys.argv
    if 'pilot' in sys.argv:pilot(other)
    else:run(other,int(sys.argv[1]),int(sys.argv[2]))
