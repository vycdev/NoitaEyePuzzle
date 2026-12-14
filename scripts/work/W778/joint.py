"""Follow-up 2. New W765 draws and fresh Hb2 controls for a monotone joint score."""
import json
import time
from itertools import product

import numpy as np
from common import (X, L, E, DK, SPEC, READ, F, OUT, TMP, LANG, NCLK, SPRE,
                    grid, equal, count, loops, simple_input, score, output, reader, rng)
from own_plants import physically_encode


def gen(*parts):
    return np.random.default_rng(rng('joint',*parts).getrandbits(128))


def sample(g, lang, st, n):
    """Excerpt offsets conditioned on the first-difference tree, no unused homophone draws."""
    book = np.asarray(L.book(lang), np.int16)
    x = np.full((n,9,NCLK), -1, np.int16)
    for j, length in enumerate(X.LENS):
        offset = g.integers(len(book)-length, size=n)
        first = st
        if j:
            parent = max(range(j), key=lambda p:SPRE[p,j])
            first = SPRE[parent,j]+1
            prev = [p for p in range(j) if SPRE[p,j]+1 == first]
            forbidden = x[:,prev,first]
            pending = np.arange(n)
            while len(pending):
                clash = (book[offset[pending]+first,None] == forbidden[pending]).any(1)
                pending = pending[clash]
                offset[pending] = g.integers(len(book)-length,size=len(pending))
            x[:,j,st:first] = x[:,parent,st:first]
        x[:,j,first:length] = book[offset[:,None]+np.arange(first,length)]
    for j, p, runs in L.COPY_RUNS:
        for a,b in runs:
            x[:,j,a:b+1] = x[:,p,a:b+1]
    for (p,q), k in SPRE.items():
        assert (x[:,p,st:k+1] == x[:,q,st:k+1]).all() and (x[:,p,k+1] != x[:,q,k+1]).all()
    return x


def inputs(x, bits, st):
    v = bits[np.arange(len(x))[:,None,None],x]
    hist = np.zeros_like(x)
    hist[:,:,st+1:] = v[:,:,st:-1]
    hist[:,:,st+2:] += 2*v[:,:,st:-2]
    # At common t all panels have the same history length, so omit the marker.
    eq = equal(x + 32*hist)
    f = count(eq)
    for i in range(min(2,len(x))):
        assert loops(simple_input(x[i],bits[i],'Hb2',st)) == f[i].tolist()
    return hist, eq, f


def inject(x, h, nr, g):
    """Deferred sampling of an injection on the observed distinct letters in each (clock, history)."""
    y = g.integers(nr,size=x.shape,dtype=np.int16)
    for j in range(1,9):
        same = (h[:,j:j+1] == h[:,:j])
        tied = same & (x[:,j:j+1] == x[:,:j])
        has = tied.any(1)
        z = np.where(tied,y[:,:j],-1).max(1)
        y[:,j][has] = z[has]
        while True:
            bad = ((y[:,j:j+1] == y[:,:j]) & same & ~tied).any(1)
            assert not (bad & has).any()
            if not bad.any():
                break
            y[:,j][bad] = g.integers(nr,size=int(bad.sum()),dtype=np.int16)
        assert np.array_equal((y[:,j:j+1] == y[:,:j]) & same, tied)
    y[x<0] = -1
    return y


def encode(y, spec):
    dn, fr, st = spec
    v = np.full_like(y,-1)
    v[:,:,:st] = np.asarray([a[:st] for a in E])
    if dn is None:
        v[:,:,st:] = y[:,:,st:]
        return v
    B = np.array(DK[dn], np.int16)
    inv = np.argsort(B)
    top = np.full(len(y)*9, B[0] if st==1 else 5, np.int16)
    tail = np.tile(B[1:],(len(top),1))
    if st == 3 and B[0] != 5:
        tail[:,inv[5]-1] = B[0]
    shift = np.zeros_like(top)
    u = np.arange(len(top))
    for c in range(st,NCLK):
        z = y[:,:,c].ravel()
        if fr.startswith('c'):
            top = B[z + (inv[top]<=z)]
        else:
            slot = (z+shift)%82
            old = top
            top = tail[u,slot]
            tail[u,slot] = old
            if fr.endswith('U1'):
                shift = (slot+1)%82
        v[:,:,c] = top.reshape(-1,9)
    v[y<0] = -1
    v[:,:,:st] = np.asarray([a[:st] for a in E])
    return v


def calibration(n=20000):
    a = np.empty((2,2,n,2),np.int32)
    for l, fi in product(range(2),repeat=2):
        lang, st = LANG[l], 1+2*fi
        g = gen('calibration',lang,st)
        for i in range(0,n,250):
            x = sample(g,lang,st,250)
            b = g.integers(2,size=(len(x),len(L.ALPHA[lang])),dtype=np.int16)
            a[l,fi,i:i+len(x)] = inputs(x,b,st)[2]
        print('calibrated',lang,st,flush=True)
    return a


def own():
    arr = np.zeros((2,13,500,13,2),np.int16)
    for l, fi in product(range(2),repeat=2):
        lang, st = LANG[l], 1+2*fi
        g = gen('own',lang,st)
        for i in range(0,500,250):
            x = sample(g,lang,st,250)
            b = g.integers(2,size=(len(x),len(L.ALPHA[lang])),dtype=np.int16)
            h, eq, f = inputs(x,b,st)
            for nr in ([82,83] if st==3 else [82]):
                y = inject(x,h,nr,g)
                assert (equal(y) | ~eq).all()
                for j,(name,spec) in enumerate(SPEC.items()):
                    if F[j]!=fi or (name=='RF') != (nr==83):
                        continue
                    v = encode(y,spec)
                    assert np.array_equal(v[:2],grid(physically_encode(name,y[:2])))
                    if nr == 82:
                        read,valid = reader(v,spec)
                        assert valid.all() and np.array_equal(read,y)
                    s = score(v)
                    assert np.array_equal(s[:,j],count(equal(y))) and (s[:,j]>=f).all()
                    arr[l,j,i:i+len(x)] = s
        print('plants',lang,st,flush=True)
    return arr


def summarize(cal, plants, n3, exact, target):
    res = {}
    for mode, weights in [('joint',[1,8]),('K',[1,0]),('R',[0,1])]:
        draws = np.sort(cal@weights,axis=-1)
        def pvals(a):
            k = a.astype(np.int32)@weights
            p = np.zeros_like(k)
            for j,fi in enumerate(F):
                for l in range(2):
                    num = np.searchsorted(draws[l,fi],k[...,j],side='right')+1
                    p[...,j] = np.maximum(p[...,j],num)
            p[k<0] = 0
            return p
        d = (pvals(plants) * 80 <= 20001)
        own_counts = d.all(-1).sum(-1)
        local = np.stack([d[:,j,:,j].sum(1) for j in range(13)],axis=1)
        n3flags, match = [(pvals(x).max(-1)*80<=20001) for x in (n3,exact)]
        r = dict(own=own_counts.tolist(), own_local=local.tolist(), n3=int(n3flags.sum()),
                 exact=int(match.sum()), powered=bool(n3flags.sum()>=160 and own_counts.max()<=25),
                 max_accept_score=(draws[:,:,249].min(0)-1).tolist(),
                 hist=[[np.bincount(v).tolist() for v in group] for group in draws])
        if mode=='joint':
            num = pvals(target)
            r.update(target_score=(target@weights).tolist(), target_num=num.tolist(),
                     flag=bool(num.max()*80<=20001))
        res[mode] = r
    return res


if __name__ == '__main__':
    t0 = time.perf_counter()
    cal = calibration()
    g = rng('joint','n3')
    n3 = score(grid([X.n3_packet(g) for _ in range(200)]),audit=2)
    arr = own()
    np.savez_compressed(TMP/'joint.npz',cal=cal,n3=n3,own=arr)
    exact = np.load(TMP/'exact.npy')
    eye = json.loads((OUT/'target.json').read_text())
    target = np.array([eye['eyes'][k]['counts'] for k in READ])
    res = summarize(cal,arr,n3,exact,target)
    output('joint_followup',dict(tests=res,seconds=time.perf_counter()-t0))
    for key,v in res.items():
        print(key,{k:value for k,value in v.items() if k != 'hist'})
