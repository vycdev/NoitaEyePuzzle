"""Sensitivity to rate-pair selection, cutoffs and exponent discretization."""
import numpy as np
from time import perf_counter
from sample import SEED,N,save
from profile import batch,means,inputs,H,B,q,best


def continuous(y,n=N,k=5,h=H):
    # For positive scale, maximize correlation with normalized predictor.
    t = np.log(n)
    z = (y[:,None,:k]-h[None,:,None]).reshape(-1,k)
    assert np.all(z>0)
    x = n[None,:k]**(-B[:,None])
    tangent = x*((x*x@t[:k]/(x*x).sum(axis=1))[:,None]-t[:k])
    sign = z@tangent.T>0
    assert not (sign[:,1:] & ~sign[:,:-1]).any()
    j = sign.sum(axis=1)
    lo,hi = B[np.maximum(j-1,0)],B[np.minimum(j,len(B)-1)]
    for _ in range(32):
        mid = (lo+hi)*.5
        v = np.exp(-mid[:,None]*t[:k])
        slope = (v*v@t[:k])*(z*v).sum(axis=1)-(z*v@t[:k])*(v*v).sum(axis=1)
        lo,hi = np.where(slope>0,mid,lo),np.where(slope>0,hi,mid)
    b = ((lo+hi)*.5).reshape(len(y),-1)
    x = np.exp(-b[:,:,None]*t)
    v = x[:,:,:k]
    a = (v*z.reshape(v.shape)).sum(axis=-1)/(v*v).sum(axis=-1)
    pred = h[None,:,None]+a[:,:,None]*x
    err = (pred-y[:,None,:])**2
    return dict(train=err[:,:,:k].sum(axis=-1),test=np.sqrt(err[:,:,k:].mean(axis=-1)),b=b,a=a,pred=pred)


def sensitivity(f):
    train,test = np.sqrt(f['train']/5),f['test']
    dt = test-test.min(axis=1,keepdims=True)
    dr = train-train.min(axis=1,keepdims=True)
    ok = dt<=.05
    both = ok&(dr<=.05)
    def count(u):
        m = u[1:].astype(float)
        return np.triu(m.T@m,20)
    m = count(ok)
    i,j = np.unravel_index(m.argmax(),m.shape)
    fixed = {}
    for u,v in [(0,25),(25,60),(i,j)]:
        fixed[str((int(u),int(v)))] = [H[u],H[v],m[u,v],count(both)[u,v],q(np.maximum(dt[1:,u],dt[1:,v]))]
    def width(u):
        return np.where(u.any(axis=1),100-u.argmax(axis=1)-u[:,::-1].argmax(axis=1),0)
    # Number of consecutive acceptable rates via last failure index.
    starts = np.maximum.accumulate(np.where(ok,-1,np.arange(101)),axis=1)
    longest = (np.arange(101)-starts).max(axis=1)
    mask = ok[0]
    return dict(pairs=fixed,train_h=H[best(train[0]**2*5)],held_h=H[best(test[0])],
        success=sum(width(ok)[1:]>=20),joint=sum(width(both)[1:]>=20),
        connected=sum(longest[1:]>=21),accepted=H[mask],held_b=f['b'][0,mask],
        thresholds={str(t):int(sum(width(dt<=t)[1:]>=20)) for t in [.001,.005,.01,.02,.05]},
        at_zero=q(f['b'][1:,0]),at_three=q(f['b'][1:,60]),
        b_range=[f['b'][0,mask].min(),f['b'][0,mask].max()])


if __name__=='__main__':
    start = perf_counter()
    rng = np.random.default_rng(SEED)
    summary = {}
    for lang in ['EN','FI']:
        idx = rng.integers(24,size=(1999,24))
        for arm,data in zip(['verse','shuffle'],inputs(lang).transpose(1,0,2)):
            y = means(data,idx)
            g = batch(y)
            c = continuous(y)
            assert np.all(c['train']<=g['train']+1e-10)
            for name,f in [('grid',g),('continuous',c)]:
                tag = lang+'_'+arm+'_'+name
                z = sensitivity(f)
                summary[tag] = z
                print(tag,z['joint'],z['connected'],z['thresholds'],z['b_range'],z['pairs'])
    save('strong',summary)
    print(perf_counter()-start)
