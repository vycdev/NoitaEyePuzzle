"""Simultaneous letter-only decodings and same-letter aliases."""
import time
from itertools import combinations
from draws import *
import certificate
from collections import Counter

pairs=running.PAIRS
maps=list(certificate.codebooks())
inv=[[audit.chart(*p,t%41) for t in range(1,42)] for p in pairs]


def masks(n,same):
    return [tuple(sum(1<<(82*x+z if same else z) for x,z in enumerate(f[:n]))
                  for f in table) for _,table,_ in maps]


def intersect(m,u):
    row=[]
    for a,b in zip(m,u):
        if not (a&b): return ()
        row.append(a&b)
    return tuple(row)


def validate(n,same,keys,common):
    for t in range(41):
        choices=set()
        for z in range(82):
            xs=[inv[k][t][z] for k in keys]
            if max(xs)<n and (not same or min(xs)==max(xs)):
                choices.add(z)
        if not choices:
            assert not common
            return
        if common:
            assert choices==set(positions(common[t]))
    assert common


def positions(m):
    while m:
        yield ((m&-m).bit_length()-1)%82
        m&=m-1


def construct(n,same,keys,common):
    choices=[[(z,len({inv[k][t][z] for k in keys})) for z in positions(m)]
             for t,m in enumerate(common)]
    for attempt in range(64):
        rng=rng_for('W623','letters',n,same,*keys,attempt)
        wire=[]
        seen={66}
        for size in LENGTHS:
            row=[66]
            for t in range(1,size):
                best=-1
                pool=[]
                for z,spread in choices[(t-1)%41]:
                    v=(z+17*t)%82
                    v+=v>=row[-1]
                    score=(v not in seen)*100+spread
                    if score>best:
                        pool=[]
                        best=score
                    if score==best:
                        pool.append(v)
                v=rng.choice(pool)
                row.append(v)
                seen.add(v)
            wire.append(row)
        if len(seen)!=83: continue
        packet_shape(wire)
        texts=[]
        for k in keys:
            key=(*pairs[k],0)
            x=audit.invert(wire,key)
            assert max(map(max,x))<n
            assert emit(x,key)==wire==audit.forward(x,key)
            texts.append(tuple(map(bytes,x)))
        if same: assert len(set(texts))==1
        dist=min(hamming(u,v) for u,v in combinations(texts,2))
        return dict(keys=keys,attempt=attempt,distinct=len(set(texts)),distance=dist,
                    wire=digest(dumps(wire)))
    return None


def search(n,same):
    ticks=masks(n,same)
    stats=Counter()
    first={}
    proofs=[]
    for i,j in combinations(range(64),2):
        c=intersect(ticks[i],ticks[j])
        validate(n,same,[i,j],c)
        if not c:
            stats['impossible']+=1
            continue
        proof=construct(n,same,[i,j],c)
        kind='unknown' if not proof else 'far' if proof['distance']>20 else 'near'
        stats[kind]+=1
        if proof:
            proofs.append(proof)
            first.setdefault(kind,proof)
    print(n,same,stats,flush=True)
    tested=0
    best=1
    example=None
    def visit(keys,common):
        nonlocal best,example,tested
        if len(keys)>best:
            witness=construct(n,same,keys,common)
            if witness:
                best=len(keys)
                example=witness
        for j in range(keys[-1]+1,64):
            if len(keys)+64-j<=best: break
            tested+=1
            if tested>10000000: raise TimeoutError
            c=intersect(common,ticks[j])
            if c: visit(keys+[j],c)
    # Prove upper bound separately even if a locally feasible packet missed.
    capped=False
    try:
        for i in range(64):
            visit([i],ticks[i])
    except TimeoutError:
        capped=True
    return dict(n=n,same=same,pair_counts=dict(stats),examples=first,
                pair_commit=digest(dumps(proofs)),tested=tested,capped=capped,
                attained=best,example=example)


if __name__=='__main__':
    start=time.process_time()
    results=[]
    for same in (True,False):
        for n in (26,29):
            row=search(n,same)
            print(row,flush=True)
            results.append(row)
    write(OUT/'letters.json',dict(cpu=time.process_time()-start,results=results))
