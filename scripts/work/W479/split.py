from audit_cv import *
from replay import direct
so=ct.CDLL(str(TMP/'split.dylib'))
dbl=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
so.bridge.argtypes=[ct.c_int,ct.c_uint64,ptr,ptr,dbl,ptr,dbl]
so.bridge.restype=None

def reduce3(x):
    return np.stack([x[:,:,0].sum(1)/x[:,:,1].sum(1),x[:,:,2].mean(1)],axis=1)

def bridge(z,arm,i):
    g=rng(arm+'-M',i)
    u=membership(z[0,:6].ravel(),np.arange(K,dtype='h'),g)
    saved=np.empty((96,K),'h')
    out=np.empty((len(z),3,3))
    m=np.empty((len(u),3,3))
    so.bridge(len(z),seeds[6],z,saved,out,u,m)
    s=reduce3(out)
    t=reduce3(m)
    err=max(np.max(abs(np.array(check_one(z[0,j+6],saved))-out[0,j])) for j in range(3))
    assert err<1e-10
    p,q=test(s[0],t,s[1:])
    sizes=counts(saved)[:,:4]
    # Direct reconstruction of one permuted draw at each end.
    for b in [0,len(u)-1]:
        assert np.allclose(t[b],reduce3(np.array([[check_one(z[0,j],saved[:,u[b]]) for j in range(6,9)]]))[0])
    return s,p,q,sizes.min(),err

def leave(z):
    allscores=[]
    smallest=K
    for j in range(9):
        x=np.ascontiguousarray(np.delete(z,j,axis=1).reshape(len(z),-1))
        h=np.empty((len(z),K),'h')
        dll_link.link4(len(x),x.shape[1],x,h)
        smallest=min(smallest,int(np.sort(counts(h[:1])[0])[-4]))
        v=np.full_like(z,-1)
        v[:,6]=z[:,j]
        s=direct(v,h)
        ok=(z[:,j]>=0)&(np.take_along_axis(h,z[:,j],axis=1)>=0)
        edges=(ok[:,1:]&ok[:,:-1]).sum(1)
        allscores.append(np.stack([s[:,0]*edges,edges,3*s[:,1]],axis=1))
    return reduce3(np.stack(allscores,axis=1)),smallest

def entry(s,size):
    assert np.isfinite(s).all()
    return dict(s=s[0].tolist(),minsize=int(size),p=((1+(s[1:]>=s[0]-1e-12).sum(0))/1000).tolist())

def case(r):
    arm,i=r['arm'],r['i']
    d=np.load(TMP/f'{arm}-{i}.npz')
    z=d['z']
    s,p,q,size,err=bridge(z,arm,i)
    a,k=leave(z)
    h,out=compute(z,np.full(K,-1,'h'),1)
    minsize=min(np.bincount(v[v>=0],minlength=4).min() for v in h[0].reshape(-1,K))
    return dict(arm=arm,i=i,link=entry(d['s'],min(r['sizes'])),swap=entry(s,size),
        link9=entry(a,k),swap9=entry(pools(out)[:,0],minsize),p=p,q=q,error=err)

def table(rows):
    for arm in ['positive','negative','eye']:
        sel=[r for r in rows if r['arm']==arm]
        for tag in ('link','swap','link9','swap9'):
            ok=np.array([r[tag]['minsize']>=5 for r in sel])
            s=np.array([r[tag]['s'] for r in sel])
            p=np.array([r[tag]['p'] for r in sel])
            calls=(s>0)&(p<=.025)
            print(arm,tag,ok.sum(),calls.sum(0),calls.all(1).sum(),(calls.all(1)&ok).sum())
        print('full',sum(r['swap']['minsize']>=5 and min(r['swap']['s'])>0 and max(r['q'])<=.05 for r in sel))
    print(rows[0],max(r['error'] for r in rows))

import screen
dll_link=screen.dll
if __name__=='__main__':
    part=int(sys.argv[1])
    if part==2:
        table(sum([json.loads((OUT/f'split{i}.json').read_text())['rows'] for i in [0,1]],[]))
    else:
        start=time.monotonic()
        rows=[]
        for r in sum([json.loads((OUT/f'{tag}.json').read_text())['rows'] for tag in ('eye','controls')],[])[part::2]:
            rows.append(case(r))
            print(r['arm'],r['i'],time.monotonic()-start,flush=True)
        (OUT/f'split{part}.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows))+'\n')
