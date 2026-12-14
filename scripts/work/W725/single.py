"""Generate only stable-slot strings at full memory. Omit earlier draws, never join panels."""
from model import *
from independent import Reference, digits
import random
import subprocess
import time


def job(c,ws,limit,other=False):
    if other:
        ref=Reference(c,len(c.B)!=83)
        rows=[list(ref.y(w))[2:] for w in ws]
        tab=ref.tables()
    else:
        rows=[slots(c,w)[2:] for w in ws]
        tab=tables(c)
    data=[len(c.B)-1,limit,CAP,len(ws)]
    for p in tab[4:8]:data.extend(p)
    for row in rows:data.extend([len(row),*row])
    return ' '.join(map(str,data))+'\n'


def native(jobs,other=False):
    raw=subprocess.check_output([str(TMP/('second' if other else 'single'))],
                                input=''.join(jobs),text=True)
    parsed=[list(map(int,s.split())) for s in raw.splitlines()]
    assert len(parsed)==len(jobs)
    return parsed


def controls(other):
    jobs=[]
    # Exhaust both moves and every nonempty three-slot bank with permanent bits.
    # An order-two de Bruijn-style test sequence followed by all rank triples.
    for p,q in it.product(it.permutations(range(3)),repeat=2):
        c=Cell('tiny','g',1,2,bytes(range(4)),(bytes(p),bytes(q)))
        for bits in it.product((-1,0,1),repeat=3):
            key={i:(i,b) for i,b in enumerate(bits) if b!=-1}
            if not key: continue
            wire=[0]
            hist=()
            for a in it.chain.from_iterable(it.product(key,repeat=3)):
                wire.append(physical(c,wire[-1],hist)[a])
                hist=(*hist,bits[a])[-2:]
            jobs.append(job(c,[bytes(wire)],len(key),other))
    rng=random.Random(SEED)
    for c in cells([2]):
        for n in (10,18,24,27,30,37):
            key={i:(r,rng.randrange(2)) for i,r in enumerate(rng.sample(range(82),n))}
            ws=[encode(c,i,[rng.randrange(n) for _ in range(120)],key) for i in range(9)]
            jobs.append(job(c,ws,n,other))
    result=native(jobs,other)
    assert all(r[0]!=0 for r in result)
    return dict(n=len(jobs),caps=sum(r[0]<0 for r in result),max_nodes=max(r[1] for r in result))


def main(other):
    start=time.perf_counter()
    ct=controls(other)
    print(ct,flush=True)
    ws=digits() if other else wires()
    out={}
    keys=[c for c in cells([2])]
    for c in keys:
        line=native([job(c,ws,37,other)],other)[0]
        print(c.name,line,flush=True)
        out[c.name]=line
    save(('second' if other else 'single')+'.json',dict(controls=ct,records=out,seconds=time.perf_counter()-start))


if __name__=='__main__':main('other' in sys.argv)
