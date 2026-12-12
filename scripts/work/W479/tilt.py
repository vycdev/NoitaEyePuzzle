from audit_cv import *
import itertools
from math import comb
lib=ct.CDLL(str(TMP/'tilt.dylib'))
ints=np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS')
lib.tilt.argtypes=[ct.c_int,ct.c_double,ptr,ptr,np.ctypeslib.ndpointer(np.uint64,flags='C_CONTIGUOUS'),ptr,ptr,ints]
lib.tiny.argtypes=[ct.c_int,ints,ints,ct.c_double,ints]
lib.tiny.restype=ct.c_double
ratios=[1]+[(p/20)/((1-p)/62) for p in (.45,.55,.65,.75,.85)]

def tiny():
    errors=[]
    for multiset in [(0,0,1,1,2,3),(0,0,0,2,3),(2,2,2)]:
        words=np.array(sorted(set(itertools.permutations(multiset))),np.int32)
        tot=np.bincount(multiset,minlength=4).astype(np.int32)
        for r in ratios:
            for links in itertools.product(range(2),repeat=len(multiset)-1):
                link=np.array((0,)+links,np.int32)
                m=((words[:,1:]==words[:,:-1])*link[1:]).sum(1)
                w=r**m
                pred=np.array([lib.tiny(len(seq),tot,link,r,seq) for seq in words])
                errors.extend(abs(pred-w/w.sum()))
    assert max(errors)<1e-12
    return dict(words=len(errors),error=max(errors))

def sample(orig,arm,first,n):
    seed=np.array([int.from_bytes(hashlib.sha256(f'W479|tilt-{arm}|{i}'.encode()).digest()[-8:],'big') for i in range(first,first+n)],np.uint64)
    z=np.empty((n,9,136),'h')
    t=np.empty((n,83),'h')
    attempts=np.empty((n,9),np.int32)
    error=lib.tilt(n,ratios[arm],orig,mask.astype('h'),seed,z,t,attempts)
    if error!=-1:raise RuntimeError((arm,first,error))
    assert np.all(np.sort(z,axis=-1)==np.sort(orig,axis=-1))
    assert np.all(z[:,~mask]==orig[~mask])
    assert not np.any((z[:,:,1:]==z[:,:,:-1])&(z[:,:,1:]>=0))
    assert np.all(np.sort(t,axis=1)==np.arange(K)//21)
    z[:,~mask]=-1
    edges=mask[:,1:]&mask[:,:-1]
    a=t[np.arange(n)[:,None],z[:,:,:-1][:,edges]]
    b=t[np.arange(n)[:,None],z[:,:,1:][:,edges]]
    return z,(a==b).mean(1),attempts

def study(arm):
    start=time.monotonic()
    orig=np.full((9,136),-1,'h')
    for j,x in enumerate(eye()):orig[j,:len(x)]=x
    ref=pools(np.load(TMP/'cv-fixed-0.npz')['out'])[:,0,0]
    scores=[];rates=[];trials=[]
    for first in range(0,4095,128):
        z,r,c=sample(orig,arm,first,min(128,4095-first))
        _,out=compute(z,np.full(K,-1,'h'),0)
        scores.extend(pools(out)[:,0,0])
        rates.extend(r)
        trials.extend(c)
        if first%512==0:print(arm,first,time.monotonic()-start,flush=True)
    scores=np.array(scores)
    np.savez(TMP/f'dist-{arm}',scores=scores,rates=rates,trials=trials)
    upper=((ref[None,1:]>=scores[:,None]-1e-12).sum(1)+1)/1000
    hits=(upper<=.025)&(scores>0)
    lower=(scores<=ref[0]+1e-12).sum()
    def stats(x):return np.quantile(x,[0,.025,.5,.975,1]).tolist()
    row=dict(arm=arm,r=ratios[arm],hits=int(hits.sum()),lower=int(lower),p=(lower+1)/4096,
             same=stats(rates),s=stats(scores),attempts=stats(trials),eye=ref[0])
    if arm in (0,3):
        case=0 if arm==0 else int(np.argmin(scores))
        z,_,_=sample(orig,arm,case,1)
        h,out=compute(z,np.full(K,-1,'h'),1)
        assert pools(out)[0,0,0]==scores[case]
        row['case']=case
        row['replay']=float(max(np.max(abs(np.array(check_one(z[0,j],h[0,j]))-out[0,j,0])) for j in range(9)))
        assert row['replay']<1e-10
    row['seconds']=time.monotonic()-start
    print(row,flush=True)
    (OUT/f'tilt{arm}.json').write_text(json.dumps(row,default=float)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='tiny':
        d=tiny()
        print(d)
        (OUT/'tiny.json').write_text(json.dumps(d)+'\n')
    else:
        for i in sys.argv[1:]:study(int(i))
