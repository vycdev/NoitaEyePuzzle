"""Follow-up 5. Two-sample calibration of a monotone bivariate statistic."""
import time
import json
from itertools import product

import numpy as np
from common import (X, L, LANG, HIST, TMP, OUT, READ, SPEC, F, equal, count, hist,
                    loops, simple_input, grid, score, output, ref_trace, rng)
from joint import gen, sample, inject, encode

FR = F.copy()
FR[0] = 2  # 0=82 c1, 1=82 c3, 2=83 RF c3
TR, CAL = 10000, 20000


def achieve(x,h,st,nr,A):
    """For every visited (clock,history) output a full injection achieving the floor exactly."""
    y = np.full_like(x,-1)
    for c in range(st,x.shape[1]):
        active = [p for p in range(9) if x[p,c]>=0]
        used = {(h[p,c],x[p,c]) for p in active}
        table = {k:i for i,k in enumerate(sorted(used))}
        for key in {v for v,a in used}:
            row = {a:val for (v,a),val in table.items() if v==key}
            spare = iter(sorted(set(range(nr))-set(row.values())))
            for a in range(A):
                if a not in row:
                    row[a] = next(spare)
            assert len(set(row.values()))==A
            for p in active:
                if h[p,c]==key:
                    y[p,c] = row[x[p,c]]
    return y


def control(x,h,bits,ranks,forced,arm,st,nr,A):
    assert count(forced[:1])[0].tolist()==loops(simple_input(x[0],bits[0],arm,st))
    y = achieve(x[0],h[0],st,nr,A)[None]
    assert np.array_equal(equal(y),forced[:1])
    for spec in SPEC.values():
        if spec[2]!=st or (spec[0] is None)!=(nr==83):
            continue
        for seq in (y,ranks[:1]):
            v = encode(seq,spec)
            pack = [row[:n].tolist() for row,n in zip(v[0],X.LENS)]
            result = ref_trace(pack,spec)
            if nr==83:
                result[:,:st] = -1
            assert np.array_equal(result,seq[0])


def generate():
    t0 = time.perf_counter()
    data = np.empty((2,4,2,3,TR+CAL,2),np.int16)
    for li,fi in product(range(2),repeat=2):
        lang,st = LANG[li],1+fi*2
        A = len(L.ALPHA[lang])
        for role,n,offset in [('train',TR,0),('cal',CAL,TR)]:
            g = gen('envelope',role,lang,st)
            for i in range(0,n,250):
                x = sample(g,lang,st,250)
                b = g.integers(2,size=(len(x),A),dtype=np.int16)
                sl = slice(offset+i,offset+i+len(x))
                for hi,arm in enumerate(HIST):
                    h = hist(x,arm,st,b,A)
                    forced = equal(x)&equal(h)
                    f = count(forced)
                    for j in ([0] if fi==0 else [1,2]):
                        nr = 83 if j==2 else 82
                        y = inject(x,h,nr,g)
                        observed = equal(y)
                        assert (~forced|observed).all()
                        data[0,hi,li,j,sl] = f
                        data[1,hi,li,j,sl] = count(observed)
                        if i==0:
                            control(x,h,b,y,forced,arm,st,nr,A)
            print(lang,st,role,round(time.perf_counter()-t0,1),flush=True)
    np.save(TMP/'envelope.npy',data)
    return data


def build(draws):
    """Matrices for the inclusive calibrated tail and uncalibrated pointwise lower bound."""
    dims = tuple(int(i)+1 for i in draws.max(0))
    def cdf(v):
        arr = np.zeros(dims,np.int32)
        np.add.at(arr,tuple(v.T),1)
        return arr.cumsum(0).cumsum(1)
    train = cdf(draws[:TR])
    cal = draws[TR:]
    v = train[tuple(cal.T)]
    bins = np.cumsum(np.bincount(v,minlength=TR+1))
    num = 1+bins[train]
    rectangle = 1+cdf(cal)
    assert (num>=rectangle).all()
    # Independent coordinate scans and scalar sorting check.
    for point in cal[::1999]:
        i,j = point
        t = draws[:TR]
        d = np.count_nonzero((t[:,0]<=i)&(t[:,1]<=j))
        assert np.count_nonzero(v<=d)+1==num[i,j]
        assert np.count_nonzero((cal[:,0]<=i)&(cal[:,1]<=j))+1==rectangle[i,j]
    return np.stack((num,rectangle))


def test(rows,lookup):
    """Collapse all legal readers and languages, retaining local results."""
    shape = rows.shape[:-1]+(2,8)
    p = np.zeros(shape,np.int32)
    for j,f in enumerate(FR):
        a,b = rows[...,j,0],rows[...,j,1]
        for k in range(8):
            for l in range(2):
                v = lookup[k,l,f]
                x = np.clip(a,0,v.shape[1]-1)
                y = np.clip(b,0,v.shape[2]-1)
                p[...,j,:,k] = np.maximum(p[...,j,:,k],np.moveaxis(v[:,x,y],0,-1))
    p[rows[...,0]<0]=0
    q = p.max(axis=-3)
    # Use exact step-down multipliers. Threshold numerator is floor(20001/20)=1000.
    order = np.argsort(q[...,0,:],axis=-1)
    ranked = np.take_along_axis(q[...,0,:],order,axis=-1)*np.arange(8,0,-1)
    adj = np.minimum(CAL+1,np.take_along_axis(np.maximum.accumulate(ranked,axis=-1),
                                              np.argsort(order,axis=-1),axis=-1))
    ok = 20*adj<=CAL+1
    optimistic = 80*q[...,1,:]<=CAL+1
    return q,adj,ok,optimistic,p


def evaluate(data):
    lookup = {(4*a+h,l,f):build(data[a,h,l,f]) for a,h,l,f in product(range(2),range(4),range(2),range(3))}
    g = rng('envelope','n3')
    n3 = score(grid([X.n3_packet(g) for _ in range(500)]),audit=2)
    result = {}
    for key,rows in [('n3',n3),('matched',np.load(TMP/'exact.npy'))]:
        q,adj,ok,optimistic,p = test(rows,lookup)
        result[key] = dict(n=len(rows),flags=ok.sum(0).tolist(),
                           optimistic=optimistic.sum(0).tolist())
    own = np.load(TMP/'own.npz')['counts']
    fp = np.zeros((8,2,13),int)
    for h in range(4):
        for l in range(2):
            q,adj,ok,_,_ = test(own[h,l],lookup)
            for j in [h,h+4]:
                fp[j,l] = ok[...,j].sum(1)
    result['false'] = fp.tolist()
    result['power'] = ((np.array(result['n3']['flags'])>=400)&(fp.max((1,2))<=25)).tolist()
    eye = json.loads((OUT/'target.json').read_text())
    target = np.array([eye['eyes'][r]['counts'] for r in READ])[None]
    q,adj,ok,_,p = test(target,lookup)
    for k in range(8):
        for j,f in enumerate(FR):
            for l in range(2):
                a,b = target[0,j]
                draws = data[k//4,k%4,l,f].astype(int)
                lower = ((draws[:,0]<=a)&(draws[:,1]<=b))
                d = lower[:TR].sum()
                # For each possible R, find the largest K that does not exceed D.
                train = draws[:TR]
                val = draws[TR:]
                n = 0
                for r in np.unique(val[:,1]):
                    eligible = train[train[:,1]<=r,0]
                    if len(eligible)<=d:
                        n += np.sum(val[:,1]==r)
                    else:
                        boundary = np.partition(eligible,d)[d]
                        n += np.sum((val[:,1]==r)&(val[:,0]<boundary))
                assert n+1==lookup[k,l,f][0,min(a,lookup[k,l,f].shape[1]-1),min(b,lookup[k,l,f].shape[2]-1)]
    result['eye'] = dict(num_bound=q[0].tolist(),holm=adj[0].tolist(),flags=ok[0].tolist(),local=p[0].tolist())
    return result


if __name__ == '__main__':
    t0 = time.perf_counter()
    d = generate()
    res = evaluate(d)
    res['seconds'] = time.perf_counter()-t0
    output('envelope',res)
    print(res['n3'],res['matched'],res['power'],res['eye']['holm'],res['seconds'])
