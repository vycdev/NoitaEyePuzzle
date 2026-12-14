"""Sensitivity of the deal to integer, floating-point, and removal implementations."""
import json
import time
import numpy as np
from count import A, S, P, R, required, save, deal, native

T=json.loads((R/'deck.json').read_text())['c0_by_id']


def digit(s,i,nearest,mode):
    n=i if nearest else i+1
    if mode=='exact':
        return (n*s+(P//2 if nearest else 0))//P
    if mode=='scale':
        v=(s*native.SCALE)*n
    elif mode=='float_input':
        v=(s/P).astype(np.float32).astype(np.float64)*n
    elif mode=='float_product':
        v=((s/P).astype(np.float32)*np.float32(n)).astype(np.float64)
    else:
        raise ValueError(mode)
    return np.floor(v+(.5 if nearest else 0)).astype(np.int64)


def forced(removal,reverse):
    if not removal:
        return required(T)
    cards=list(range(83))
    indices=[]
    for x in (T[::-1] if reverse else T):
        indices.append(cards.index(x))
        cards.remove(x)
    return indices


def full(seed,near,mode,removal):
    deck=list(range(83))
    retired=[]
    js=[]
    for i in range(82,-1 if removal else 0,-1):
        seed=seed*A%P
        j=int(digit(np.array([seed],dtype=np.int64),i,near,mode)[0])
        js.append(j)
        if j>i:
            return None,js
        if removal:
            retired.append(deck.pop(j))
        else:
            deck[i],deck[j]=deck[j],deck[i]
    return retired or deck,js


def lower(x,near,mode):
    lo,hi=1,P
    while lo<hi:
        mid=(lo+hi)//2
        if digit(np.array([mid]),82,near,mode)[0]<x: lo=mid+1
        else: hi=mid
    return lo


def scan(near,mode,removal=False,reverse=False):
    # All choices are monotone in state, including the floating conversions.
    js=forced(removal,reverse)
    start=lower(js[0],near,mode)
    stop=lower(js[0]+1,near,mode)
    counts=[stop-start]+[0]*8
    hits=[]
    for b in range(start,stop,1<<19):
        s=np.arange(b,min(stop,b+(1<<19)),dtype=np.int64)
        for k in range(1,9):
            s=(s*A)%P
            s=s[digit(s,82-k,near,mode)==js[k]]
            counts[k]+=len(s)
            if not len(s): break
        for state in s.tolist():
            seed=state*pow(A,-9,P)%P
            d,_=full(seed,near,mode,removal)
            assert d and (d[:9]==(T[::-1] if reverse else T) if removal else d[74:]==T)
            hits.append(seed)
    d,swaps=full(S,near,mode,removal)
    reference=deal(S)[2]
    return dict(nearest=near,arithmetic=mode,removal=removal,reverse=reverse,
             required=js,counts=counts,hits=hits,posted_head=d[:9],posted_tail=d[74:],
             posted_index_changes=[k+1 for k,(a,b) in enumerate(zip(swaps,reference)) if a!=b],
             first_out_of_range=lower(83,near,mode),out_of_range_first_states=P-lower(83,near,mode))


if __name__=='__main__':
    start=time.monotonic()
    rows=[scan(n,m) for n in (True,False) for m in ('exact','scale','float_input','float_product')]
    rows += [scan(False,m,True,r) for m in ('exact','scale') for r in (False,True)]
    save('adapters.json',dict(rows=rows,elapsed_s=time.monotonic()-start))
    for row in rows:
        print(row['nearest'],row['arithmetic'],row['removal'],row['reverse'],row['counts'],row['hits'])
