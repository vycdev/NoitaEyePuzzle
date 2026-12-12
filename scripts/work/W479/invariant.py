from audit_cv import check_one
from cv import seeds
from screen import *
lib=ct.CDLL(str(TMP/'invariant.dylib'))
dptr=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
iptr=np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS')
uptr=np.ctypeslib.ndpointer(np.uint64,flags='C_CONTIGUOUS')
lib.invariant.argtypes=[ct.c_int,ct.c_int,ptr,uptr,ptr,ptr,dptr]
lib.simulate.argtypes=[ct.c_int,iptr,iptr,ptr,uptr,ptr]
lib.invariant.restype=lib.simulate.restype=None
profiles=[[0]*4,[21,21,21,20],[10,15,25,33],[5,5,5,68]]

def compute(z,audit=0):
    h=np.empty((audit,9,96,K),'h')
    x=np.empty((audit,9,9,136),'h')
    out=np.empty((len(z),9,3))
    lib.invariant(len(z),audit,z,seeds,h,x,out)
    assert np.all(np.isfinite(out))
    if audit:
        for i in range(audit):
            for j in range(9):
                seen={}
                for a in np.delete(z[i],j,axis=0).ravel():
                    if a>=0:seen.setdefault(a,len(seen))
                tab=np.array([seen.get(k,-1) for k in range(K)]+[-1])
                assert np.array_equal(tab[z[i]],x[i,j])
        assert all(np.all(v==v[:1]) for v in (x,out,h))
        err=max(max(abs(np.array(check_one(x[0,j,j],h[0,j]))-out[0,j])) for j in range(9))
        assert err<1e-10
        print('audit',err)
    return out[:,:,0].sum(1)/out[:,:,1].sum(1)

def observed():
    z=np.full((101,9,136),-1,'h')
    for j,x in enumerate(eye()):z[0,j,:len(x)]=x
    z[0,~mask]=-1
    for i in range(100):
        z[i+1]=np.r_[rng('invariant-relabel',i).permutation(K),-1][z[0]]
    return float(compute(z,101)[0])

def generate(arm):
    start=time.monotonic()
    size=profiles[0 if arm=='check' else int(arm)]
    scores=[]
    within=0
    n=4095 if arm=='check' else 8191
    edges=mask[:,1:]&mask[:,:-1]
    for first in range(0,n,256):
        count=min(n-first,256)
        seed=np.array([int.from_bytes(hashlib.sha256(f'W479|invariant-{arm}|{i}'.encode()).digest()[-8:],'big') for i in range(first,first+count)],np.uint64)
        z=np.empty((count,9,136),'h')
        lib.simulate(count,np.array(size,np.int32),lens.astype(np.int32),mask.astype('h'),seed,z)
        assert np.all((z>=0)==mask)
        a,b=z[:,:,:-1][:,edges],z[:,:,1:][:,edges]
        assert np.all(a!=b)
        if size[0]:
            group=np.repeat(np.arange(4),size)
            within+=int((group[a]==group[b]).sum())
        scores.extend(compute(z))
        if first%2048==0:print(arm,first,time.monotonic()-start,flush=True)
    np.savez(TMP/f'invariant-{arm}',s=scores,seconds=time.monotonic()-start,within=within/(n*edges.sum()))

def summary():
    v=observed()
    ref=np.load(TMP/'invariant-check.npz')
    r=np.sort(ref['s'])
    rows=[]
    for i in range(4):
        d=np.load(TMP/f'invariant-{i}.npz')
        s=d['s']
        low=int((s<=v+1e-12).sum())
        hits=int(((s>0)&((4096-np.searchsorted(r,s-1e-12))/4096<=.025)).sum())
        rows.append(dict(size=profiles[i],low=low,p=(1+low)/8192,hits=hits,seconds=float(d['seconds']),
                         within=float(d['within']),q=np.quantile(s,[0,.025,.5,.975,1]).tolist()))
    q=0
    for i,row in enumerate(sorted(rows[1:],key=lambda row:row['p'])):
        q=max(q,min(1,row['p']*(3-i)))
        row['holm']=q
    results=dict(eye=v,check_seconds=float(ref['seconds']),check_quantiles=np.quantile(r,[.025,.5,.975]).tolist(),rows=rows)
    print(results)
    (OUT/'invariant.json').write_text(json.dumps(results)+'\n')

if __name__=='__main__':
    for arm in sys.argv[1:]:
        if arm=='summary':summary()
        else:generate(arm)
