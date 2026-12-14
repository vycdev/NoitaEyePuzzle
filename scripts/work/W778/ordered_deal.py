"""Follow-up 6. Matched independent PM starts and dependence on individual swaps."""
import time
from collections import defaultdict

import numpy as np
from common import E, X, L, DK, rng, output, ref_trace, SPEC
from geometry import physical, tail


def lineage():
    # Name each post-header tail slot by the card initially there.
    rows = []
    for msg in E:
        wire = {v:v for v in range(83) if v!=5}
        prev = 5
        row = [-1]*3
        for g in msg[3:]:
            tag = wire.pop(g)
            row.append(tag)
            wire[prev] = tag
            prev = g
        rows.append(row)
    starts = defaultdict(list)
    cells = set(X.OTHER)
    for p,q,c in X.OTHER:
        if c<=3 or (p,q,c+1) not in cells:
            continue
        a,b = sorted(tuple(rows[j][c-1:c+2]) for j in (p,q))
        starts[c,a,b].append((p,q))
    return starts


def evaluate(cards, starts):
    # Work in positions 1..82. Distinct card tags evolve by top-swap alone.
    inv = np.argsort(cards,axis=1).astype(np.int16)
    z = np.arange(len(cards))
    result = []
    left,right = [np.array([k[j] for k in starts]).T for j in (1,2)]
    mult = np.array(list(map(len,starts.values())),np.int16)
    for f in (2,3):
        loc = inv.copy()
        for v in ([5] if f==2 else [66,5]):
            top = np.argmin(loc,axis=1)
            loc[z,top] = loc[:,v]
            loc[:,v] = 0
        loc = loc.T.copy()
        # Two stages to avoid evaluating every third slot.
        d0 = loc[left[0]]-loc[right[0]]
        d1 = loc[left[1]]-loc[right[1]]
        ii,jj = np.nonzero((d0-d1)%82==0)
        d2 = loc[left[2,ii],jj]-loc[right[2,ii],jj]
        keep = (d0[ii,jj]-d2)%82==0
        ii,jj = ii[keep],jj[keep]
        raw = np.bincount(jj,weights=mult[ii],minlength=len(cards)).astype(int)
        uniq = np.bincount(jj,minlength=len(cards))
        if f==3:
            raw[cards[:,0]==66] = -1
            uniq[cards[:,0]==66] = -1
        result.append((np.stack((raw,uniq),axis=1),ii,jj))
    return result


def pm(s):
    cards = np.tile(np.arange(83,dtype=np.int16),(len(s),1))
    u = np.arange(len(s))
    for i in reversed(range(1,83)):
        s = 16807*s % 2147483647
        j = (i*s+1073741823)//2147483647
        cards[u,i],cards[u,j] = cards[u,j],cards[u,i]
        if i==74:
            d9 = cards.copy()
    return np.stack((d9,cards),axis=1)


def main():
    t0 = time.perf_counter()
    starts = lineage()
    u = ref_trace(E,SPEC['D9.F2U0'])
    basis = tail(DK['D9'],2)
    cards = np.array([L.shuffle(n)[0] for n in range(83)])
    assert np.array_equal(pm(np.array([234899046]))[0],cards[[9,82]])
    by_prefix = evaluate(cards,starts)
    eye = np.stack([r[0][[9,82]] for r in by_prefix],axis=1)
    assert eye.tolist()==[[[5,2],[0,0]],[[0,0],[0,0]]]
    threshold = eye.max((0,1))
    ids = by_prefix[0][1][by_prefix[0][2]==9]
    trace = []
    for i in ids:
        c,a,b = list(starts)[i]
        trace.append(dict(c=c,tags=[list(a),list(b)],panels=starts[c,a,b],
                          prefixes={str(f):jj[ii==i].tolist() for f,(_,ii,jj) in zip([2,3],by_prefix)}))
    for i,b in enumerate(cards):
        for f,(r,_,_) in zip([2,3],by_prefix):
            if r[i,0]>=0:
                assert physical(b,f,u,basis)==tuple(r[i])
    print(trace,flush=True)
    g = np.random.default_rng(rng('ordered').getrandbits(128))
    done = reject = 0
    null = []
    while done < 99999:
        seed = g.integers(1,2147483647,size=min(256,99999-done),dtype=np.int64)
        pair = pm(seed)
        valid = np.all(pair[:,:,0]!=66,axis=1)
        reject += int((~valid).sum())
        if not valid.any():
            continue
        b = pair[valid].reshape(-1,83)
        a = evaluate(b,starts)
        if done==0:
            for i,deck in enumerate(b[:64]):
                assert np.array_equal(deck,L.shuffle(9 if i%2==0 else 82,int(seed[valid][i//2]))[0])
                for f,(r,_,_) in zip([2,3],a):
                    assert tuple(r[i])==physical(deck,f,u,basis)
        null.append(np.stack([v[0] for v in a],axis=1).reshape(-1,4,2).max(1))
        done += int(valid.sum())
    samples = np.concatenate(null)
    ge = (samples>=threshold).sum(0)
    p = (1+ge)/(len(samples)+1)
    out = dict(groups=len(starts),eye=eye.tolist(),trace=trace,
               prefix_raw_unique=[v[0].tolist() for v in by_prefix], n=done,rejected=reject,
               ge=ge.tolist(),plus_one=p.tolist(),bonf=np.minimum(1,p*2).tolist(),
               hist=[np.bincount(v).tolist() for v in samples.T],seconds=time.perf_counter()-t0)
    print(ge,p,out['seconds'])
    output('ordered_deal',out)


if __name__ == '__main__':
    main()
