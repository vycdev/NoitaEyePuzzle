"""Known-mean residual bootstrap and simple two-point Gaussian information."""
import math
from statistics import NormalDist
from time import perf_counter
import numpy as np
from sample import SEED,N,save
from profile import inputs,means,batch,H,B,q,best


def oracle(mu,cov,k,rng):
    cov = cov[:k,:k]
    v = mu[:k]
    prec = np.linalg.inv(cov)
    x = N[None,:k]**(-B[:,None])
    a = np.maximum(0,(x@prec@v)/((x@prec)*x).sum(axis=1))
    diff = x*a[:,None]-v
    dsq = ((diff@prec)*diff).sum(axis=1)
    L = np.linalg.cholesky(cov)
    w = np.linalg.solve(L,v)
    u = np.linalg.solve(L,x.T).T
    slopes = np.array([np.linalg.lstsq(r[:,None],w,rcond=None)[0][0] for r in u])
    dist = np.linalg.norm(u*slopes.clip(min=0)[:,None]-w,axis=1)
    np.testing.assert_allclose(dist**2,dsq,rtol=1e-10,atol=1e-11)
    j = dsq.argmin()
    acc = NormalDist().cdf(math.sqrt(24*dsq[j])/2)
    need = math.ceil((2*NormalDist().inv_cdf(.90))**2/dsq[j])
    size = 32768
    truth = rng.integers(2,size=size)
    delta = diff[j]
    obs = rng.normal(size=(size,k))@L.T/math.sqrt(24)+truth[:,None]*delta
    choose = ((obs-delta/2)@prec@delta)>0
    hits = int(sum(choose==truth))
    assert abs(hits-size*acc)<=max(1,6*math.sqrt(size*acc*(1-acc)))
    return dict(a=a[j],b=B[j],distance=dist[j],accuracy=acc,need=need,hits=hits)


def statistics(x,target):
    return dict(q=q(x),median_bias=np.median(x)-target,rmse=np.sqrt(np.mean((x-target)**2)),
                edges=[int(sum(x==r)) for r in (.01,1)])


def calibrate(h,b,errors,cov,rng):
    mu = h+(6-h)*(N/16)**(-b)
    f = batch(mu+errors)
    j = best(f['train'])
    k = int(round(20*h))
    betas = f['b']
    test = f['test']
    mask = test<=test.min(axis=1,keepdims=True)+.05
    widths = 100-mask.argmax(axis=1)-mask[:,::-1].argmax(axis=1)
    out = dict(h=h,b=b,truth=statistics(betas[:,k],b),zero=statistics(betas[:,0],b),
               free=statistics(betas[np.arange(len(j)),j],b),h_q=q(H[j]),
               h_edges=[int(sum(H[j]==r)) for r in (0,5)],
               close=sum(abs(H[j]-h)<=.25000000001),ambiguity=sum(widths>=20),
               covers=sum(mask[:,k]),allows_zero=sum(mask[:,0]))
    lo,_,hi = out['zero']['q']
    out['flag'] = bool(hi-lo<np.ptp(out['free']['q'])-1e-12 and
                       not lo<=b<=hi and out['allows_zero']>=1800)
    if h:
        for dim in [5,7]:
            out[str(dim)] = oracle(mu,cov,dim,rng)
    return out


if __name__=='__main__':
    start = perf_counter()
    draws = np.random.default_rng(SEED)
    gen = np.random.default_rng(SEED+5)
    result = {}
    for lang in ['EN','FI']:
        data = inputs(lang)[:,0]
        pairs = np.column_stack((data[::2,:5],data[1::2,5:]))
        cov = np.cov(pairs.T,ddof=1)
        idx = draws.integers(24,size=(1999,24))
        y = means(data,idx)
        errors = y[1:]-y[0]
        np.testing.assert_allclose(errors,(pairs-pairs.mean(axis=0))[idx].mean(axis=1),atol=1e-12)
        rows = []
        for h in (0,1.25,3):
            for b in (.07,.20,.50):
                z = calibrate(h,b,errors,cov,gen)
                rows.append(z)
                print(lang,h,b,z['zero']['q'],z['free']['q'],z['allows_zero'],z['covers'],
                      z['ambiguity'],z['flag'],[(round(z[k]['accuracy'],4),z[k]['need']) for k in ('5','7') if h])
        result[lang] = dict(covariance=cov,cases=rows)
    save('noise',result)
    print(perf_counter()-start)
