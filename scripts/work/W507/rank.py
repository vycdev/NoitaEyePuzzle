"""Known source-rate ordering on fresh short-memory packet populations."""
from itertools import combinations
from math import log2
from time import perf_counter
import numpy as np
from sample import SEED,N,L,D,prefix,valid,save,depth
from population import prices
from replay import count
from profile import batch,H,best
from crosscheck import project


def probability(h,shift):
    lo,hi = 0.,1.
    for _ in range(60):
        p = (lo+hi)/2
        a = p+(1-p)/16
        b = (1-p)/16
        if -a*log2(a)-15*b*log2(b)>h:
            lo = p
        else:
            hi = p
    if h==4:
        p = 0.
    matrix = p*np.roll(np.eye(16),shift,axis=1)+(1-p)/16
    assert np.allclose(matrix.sum(axis=0),1) and np.allclose(matrix.sum(axis=1),1)
    assert abs(-(matrix*np.log2(matrix)).sum()/16-h)<1e-12
    return p


def curves(rng,p,shift):
    original,projected = [],[]
    attempts = 0
    for i,n in enumerate(L):
        for _ in range(100000):
            attempts += 1
            first = rng.integers(16)
            steps = np.where(rng.random(n-1)<p,shift,rng.integers(16,size=n-1))
            s = ''.join(map(chr,np.cumsum(np.r_[first,steps])%16))
            w = prefix(projected,i)+s[D[i]:]
            if valid(projected,w):
                original.append(s)
                projected.append(w)
                break
        else:
            raise RuntimeError('fork cap')
    for (i,j),d in depth.items():
        assert next(k for k,(x,y) in enumerate(zip(projected[i],projected[j])) if x!=y)==d
    data = []
    for arm in [projected,original]:
        bits = []
        for s in arm:
            v = np.array(prices(s))[N-1]
            assert list(v)==[count(s[:n])[0] for n in N]
            bits.append(v)
        data.append(np.mean(bits,axis=0)/N)
    return data,attempts


def grade(y):
    f = batch(y)
    j = best(f['train'])
    j2,e,b = project(y,N,5)
    assert np.array_equal(j,j2)
    np.testing.assert_allclose(f['test'],np.sqrt((e**2).mean(axis=-1)),atol=1e-11)
    np.testing.assert_allclose(f['b'],b,atol=1e-12)
    out = {}
    accept = f['test']<=f['test'].min(axis=1,keepdims=True)+.05
    widths = 100-accept.argmax(axis=1)-accept[:,::-1].argmax(axis=1)
    for k,mode in enumerate(('tree','raw')):
        sl = np.arange(k,len(y),2)
        proposed = H[j[sl]].reshape(24,5)
        reference = y[sl,4].reshape(24,5)
        truth = np.tile([25,60,25,60,80],24)
        orders = {}
        for a,b in [(0,1),(0,4),(1,4),(2,3),(2,4),(3,4)]:
            orders[str((a,b))] = [[int(sum(v[:,a]<v[:,b])),int(sum(v[:,a]>v[:,b]))]
                                   for v in (proposed,reference)]
        def totals(mask):
            return mask.reshape(24,5).sum(axis=0)
        out[mode] = dict(h=proposed,reference=reference,orders=orders,median=np.median(proposed,axis=0),
                         cover=totals(accept[sl,truth]),zero=totals(accept[sl,0]),
                         ambiguous=totals(widths[sl]>=20),at0=totals(j[sl]==0),at5=totals(j[sl]==100),
                         b_bounds=totals(np.isin(f['b'][sl,j[sl]],[.01,1.])))
    return out


if __name__=='__main__':
    start = perf_counter()
    rng = np.random.default_rng(SEED+6)
    arms = [(h,d,probability(h,d)) for d in (0,1) for h in (1.25,3)]+[(4,0,probability(4,0))]
    data,tries = [],[]
    for _ in range(24):
        for h,d,p in arms:
            packets,t = zip(*(curves(rng,p,d) for _ in range(48)))
            c = np.array(packets)
            data.extend(np.column_stack((c[::2,:,:5].mean(axis=0),c[1::2,:,5:].mean(axis=0))))
            tries.append(sum(t))
    y = np.array(data)
    scores = grade(y)
    for name,z in scores.items():
        print(name,z['orders'],z['median'],z['cover'],z['zero'],z['ambiguous'])
    save('rank',dict(arms=arms,attempts=tries,y=y,scores=scores))
    print(perf_counter()-start)
