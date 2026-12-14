"""Interleaving coincidence bound and descriptive calibration on unspaced sources."""
import itertools as it
import json
import random
from time import perf_counter
from collections import Counter
import subprocess
import numpy as np
from frequency import sample,copy_packet
from interleave import TILES,TRIPLES,DIGITS
from icc import score
import packing as p


def check(groups,tail):
    codes=np.asarray(groups)
    raw=str(tail)+'\n'+''.join(' '.join(map(str,g))+'\n' for g in groups)
    other=subprocess.check_output([p.TEMP/'icc_partition'],input=raw,text=True)
    ref=list(map(int,other.split()))
    actual=[]
    for dup in range(81):
        arr=DIGITS[np.where(codes==81,dup,codes)].reshape(-1,12)
        i,j,k=TRIPLES.T
        idx=(9*arr.T[i]+3*arr.T[j]+arr.T[k])+27*np.arange(220)[:,None]
        raw_counts=np.bincount(idx.ravel(),minlength=220*27).reshape(220,27)
        f=np.sort(raw_counts,axis=1).astype(np.int32)
        h=f[TILES[:,0]]+f[TILES[:,1]]+f[TILES[:,2]]+f[TILES[:,3]]
        h[:,-1]+=tail
        actual.append(int((h*(h-1)).sum(axis=1).max()))
    assert ref==actual
    return max(actual)


def controls(wires):
    rng=random.Random(p.SEED)
    for count in range(100):
        h=[[rng.randrange(10) for _ in range(3)] for i in range(3)]
        tail=rng.randrange(5)
        best=max(sum((sum(col)+z)*(sum(col)+z-1) for col,z in zip(zip(*a),[tail,0,0]))
                 for a in it.product(*(it.permutations(f) for f in h)))
        sorted_counts=list(map(sum,zip(*(sorted(f) for f in h))))
        sorted_counts[-1]+=tail
        assert best==sum(z*(z-1) for z in sorted_counts)
    tests=0
    for book,start in it.product(p.books(),[1,3]):
        text=book.replace(' ','')
        lengths=[4*(len(m)-start)//3 for m in wires]
        packet=sample(rng,text,lengths)
        abc=sorted(set(text))
        orders=[rng.sample(abc,len(abc)) for _ in range(4)]
        perm=rng.sample(range(12),12)
        blocks=[]
        for s in packet:
            for part in zip(*[iter(s)]*4):
                t=[d for names,c in zip(orders,part) for d in p.trits(names.index(c),3,False)]
                u=[t[k] for k in perm]
                block=[p.value(u[i:i+4],False) for i in range(0,12,4)]
                blocks.append([81 if x==40 and rng.randrange(2) else x for x in block])
        assert score(Counter(''.join(packet)))<=check(blocks,sum(n%4 for n in lengths))
        tests+=1
    return dict(small=100*216,plants=tests)


def run(wires,decks,maps):
    out={}
    rng=random.Random(p.SEED)
    cycle=json.loads((p.OUT/'icc.json').read_text())['results']
    for start in [1,3]:
        lengths=[4*(len(m)-start)//3 for m in wires]
        pairs=sum(lengths)*(sum(lengths)-1)
        full=max(result[1] for key,result in cycle.items() if f'c{start}' in key)
        perms={}
        for k,frame,inv in p.CELLS:
            if frame!=start:continue
            y=p.ranks(decks[k],start,wires)
            groups=[g for r in y for g in zip(*[iter(p.apply(r,maps[k][not inv]))]*3)]
            perms[k+('I' if inv else 'Q')]=check(groups,sum(z%4 for z in lengths))
        ceiling=max(perms.values())
        print(start,pairs,full,ceiling,full/pairs,ceiling/pairs,flush=True)
        results={}
        for lang,text,alphabet in zip(['EN','FI'],p.books(),p.ALPHA):
            data=[[],[]]
            book=text.replace(' ','')
            for _ in range(9999):
                packet=sample(rng,book,lengths)
                for i,ss in enumerate([packet,copy_packet(packet,start)]):
                    pooled=''.join(ss)
                    observed=score(Counter(pooled))
                    # Direct per-letter counts as a second check.
                    assert observed==sum(z*(z-1) for z in (pooled.count(ch) for ch in alphabet))
                    data[i].append(observed)
            for tag,z in zip([lang,lang+'_copy'],data):
                results[tag]=dict(low=min(z),middle=sorted(z)[4999],high=max(z),
                                  cycle=sum(x<=full for x in z),permuted=sum(x<=ceiling for x in z))
                print(tag,results[tag],flush=True)
        out[start]=dict(denominator=pairs,cycle=full,interleaved=perms,books=results)
    return out


if __name__=='__main__':
    t=perf_counter()
    wires,decks,maps=p.inputs()
    out=dict(controls=controls(wires))
    print(out,flush=True)
    out.update(run(wires,decks,maps))
    out['seconds']=round(perf_counter()-t,3)
    p.save('unspaced.json',out)
    print(out['seconds'])
