"""Refinement replay from W427's opening and atlas masks, with independent subsets."""
import hashlib
import json
import random
import time
from collections import defaultdict
from math import comb,prod
import numpy as np
from main import inputs,OUT,dump
from exact import values,rates,raw
from localize import holm


def replay(x,op,end,kind,old):
    import atlas
    from screen import read_eye
    w=read_eye()
    protected,_=atlas.read_masks(w)
    blocks=[]
    for u,g in enumerate(atlas.TRIPLES):
        seen=set(v for j in g for v in w[j][:24])
        keep=set(v for j in g for v in w[j][protected[j]])
        buckets=defaultdict(list)
        for v in sorted(set(range(83))-seen):
            vec=tuple(list(w[j]).count(v) for j in g)
            early=sum(list(t[:24]).count(v) for t in w)
            buckets[(vec if kind!=2 else sum(vec), early if kind!=1 else None)].append(v)
        for pool in buckets.values():
            k=len(keep.intersection(pool))
            if 0<k<len(pool):
                blocks.append((u,pool,k))
    assert prod(comb(len(f),k) for u,f,k in blocks)==old['support']
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W493|replay-{kind}|0'.encode()).digest(),'big'))
    scores=[]
    z=values(x,end[None])[0,2]
    for j in range(0,19999,1000):
        m=np.tile(end,(min(1000,19999-j),1,1))
        for u,f,k in blocks:
            m[:,u,f]=False
            for row in m:
                row[u,rng.sample(f,k)]=True
        a=values(x,m)
        mu,var=raw(x,m[0])
        assert abs(((x.sum(0)**2).sum()-mu)/np.sqrt(var)-a[0,2])<1e-10
        scores.extend(a[:,2])
    stats=rates(np.sum(np.array(scores)<=z+1e-10),len(scores))
    se=(stats['p']-old['p'])/np.sqrt(sum(v['p']*(1-v['p'])/v['n'] for v in (old,stats)))
    assert abs(se)<6
    return dict(**stats,se=se,kind=kind)


if __name__=="__main__":
    t=time.perf_counter()
    x,op,end=inputs()
    original=json.loads((OUT/'refined.json').read_text())
    rows=[replay(x,op,end,k,original[k-1]) for k in range(1,4)]+[dict(kind=4,p=1.)]
    holm(rows)
    dump("replay",rows)
    print(rows,time.perf_counter()-t)
