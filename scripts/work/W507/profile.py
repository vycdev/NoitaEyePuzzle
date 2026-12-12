"""Profile h with training-only nuisance fits and an even-packet scoring set."""
import json
from time import perf_counter
import numpy as np
from sample import N, OUT, SEED, save

H = np.arange(101)/20
B = np.arange(1,101)/100
TOL = 1e-12


def best(x):
    return (x <= x.min(axis=-1,keepdims=True)+TOL).argmax(axis=-1)


def fit(y,n=N,k=5,h=H,b=B):
    x = n[None,:]**(-b[:,None])
    v = x[:,:k]
    z = y[:,None,:k]-h[None,:,None]
    proj = z@v.T
    squares = (v*v).sum(axis=1)
    a = np.maximum(0,proj)/squares
    rss = (z*z).sum(axis=2)[:,:,None]-a*proj
    idx = best(rss)
    scale = np.take_along_axis(a,idx[:,:,None],axis=-1)[:,:,0]
    pred = h[None,:,None]+scale[:,:,None]*x[idx]
    errors = (pred-y[:,None,:])**2
    train = errors[:,:,:k].sum(axis=-1)
    test = np.sqrt(errors[:,:,k:].mean(axis=-1))
    return dict(train=train,test=test,a=scale,b=b[idx],pred=pred)


def batch(y,**kw):
    parts = [fit(y[i:i+100],**kw) for i in range(0,len(y),100)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}


def checks():
    cases = [(h,a,b) for h in [0,1.25,3,5] for a in [2,8] for b in [.01,.21,.65,1.0]]
    curves = np.array([h+a*N**(-b) for h,a,b in cases])
    f = fit(curves)
    for i,(h,a,b) in enumerate(cases):
        j = best(f['train'][i])
        assert H[j]==h and b==f['b'][i,j] and abs(a-f['a'][i,j])<1e-10
        assert f['test'][i,j]<1e-12
    f = fit(np.full((1,7),3.0))
    assert best(f['train'][0])==60 and np.all(f['a'][0,60:]==0) and np.all(f['b'][0,60:]==.01)


def inputs(lang):
    c = np.array(json.loads((OUT/(lang+'.json')).read_text())['counts'])
    return c[:,:,:,:,0].mean(axis=2)/N


def means(data,idx,k=5):
    pairs = np.concatenate((data[::2,:k],data[1::2,k:]),axis=1)
    return np.vstack((pairs.mean(axis=0),pairs[idx].mean(axis=1)))


def q(x):
    return np.quantile(x,[.025,.5,.975])


def summarize(y,f,h=H,b=B):
    train,test = f['train'],f['test']
    held,learn = best(test),best(train)
    ok = test<=test.min(axis=1,keepdims=True)+.05
    low,high = ok.argmax(axis=1),len(h)-1-ok[:,::-1].argmax(axis=1)
    width = h[high]-h[low]
    # Minimum extra held RMSE needed for a pair at least one bit apart.
    right = np.minimum.accumulate(test[:,::-1],axis=1)[:,::-1]
    inds = np.searchsorted(h,h+1-1e-10)
    r = inds[inds<len(h)]
    gap = np.maximum(test[:,:len(r)],right[:,r]).min(axis=1)-test.min(axis=1)
    assert np.array_equal(width>=1-1e-10,gap<=.05)
    out = dict(y=y[0],width=width[0],low=h[low[0]],high=h[high[0]],gap=gap[0],
               accepted=int(ok[0].sum()),success=int(sum(gap[1:]<=.05)),zero=int(sum(ok[1:,0])),
               width_q=q(width[1:]),gap_q=q(gap[1:]),
               disconnected=int(sum((np.diff(ok.astype(int))==1).sum(axis=1)+ok[:,0]>1)))
    for name,j in [('zero',np.zeros(len(y),int)),('train',learn),('held',held)]:
        ii = (np.arange(len(y)),j)
        v = f['b'][ii]
        excess = test[ii]-test.min(axis=1)
        out[name+'_fit'] = dict(h=h[j[0]],a=f['a'][ii][0],b=v[0],train_rmse=np.sqrt(train[ii][0]/5),
            held_rmse=test[ii][0],excess=excess[0],pred=f['pred'][ii][0],h_q=q(h[j[1:]]),
            b_q=q(v[1:]),excess_q=q(excess[1:]),bounds=[int(sum(u[1:]==val)) for u,val in
            [(j,0),(j,len(h)-1),(v,b[0]),(v,b[-1]),(f['a'][ii],0)]])
    return out


def main():
    start = perf_counter()
    checks()
    rng = np.random.default_rng(SEED)
    summary = {}
    for lang in ['EN','FI']:
        idx = rng.integers(24,size=(1999,24))
        for arm,data in zip(['verse','shuffle'],inputs(lang).transpose(1,0,2)):
            tag = lang+'_'+arm
            y = means(data,idx)
            f = batch(y)
            result = summarize(y,f)
            save(tag,dict(h=H,**{k:v[0] for k,v in f.items()}))
            summary[tag] = result
            print(tag, y[0],result['success'],result['zero'],result['low'],result['high'],result['gap_q'])
            for name in ['zero','train','held']:
                z = result[name+'_fit']
                print(name,*[z[key] for key in ['h','b','held_rmse','bounds','b_q']])
    save('summary',summary)
    print(perf_counter()-start)


if __name__=='__main__':
    main()
