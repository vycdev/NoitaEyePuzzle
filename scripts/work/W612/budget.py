"""Price every W595 column, including single and double versions of strict rows."""
from packing import *
from scipy.sparse import vstack
from catalog import bulk
from common import encode
import ctypes as ct
lib=ct.CDLL(str(bulk/'pricer.dylib'))
lib.price.restype=ct.c_longlong
def ptr(a):return ct.c_void_p(a.ctypes.data) if a is not None else None
W=np.zeros((84,84),dtype=np.int32)
for (x,y),z in weights(list(chain(*C))).items():W[x+1,y+1]=W[y+1,x+1]=z
codes=np.fromfile(bulk/'pools.bin',dtype=np.uint64)
ns=35291
n=ns+13688057
assert len(codes)==n+2 and np.flatnonzero(codes==0).tolist()==[ns,n+1]
assert lib.prepare(ptr(codes),len(codes),ptr(W))==n
codes=np.delete(codes,[ns,n+1])
scale=1000000
def columns(ids):
    ix=np.asarray(ids,dtype=np.int32)
    rows=np.zeros((len(ix),7),dtype=np.int32)
    lib.getrows(len(ix),ptr(ix),ptr(rows))
    return rows

def price(val,gaps=None):
    v=np.array(val,dtype=np.int64)
    assert v.shape==(86,) and v[0]==0 and v[-1]>=0
    selected=np.zeros(500,dtype=np.int32)
    k=ct.c_int()
    mx=lib.price(ptr(v),scale,ct.byref(k),ptr(selected),ptr(gaps))
    return mx,selected[:k.value]

def mat(rows):
    a=rows[:,:5].flatten()
    return vstack([csc_matrix((np.ones(len(a)),(a,np.repeat(np.arange(len(rows)),5))),shape=(84,len(rows)))[1:],
                   np.ones(len(rows)),rows[:,5]],format='csc')

def init():
    examples=S0+[r['cover'] for r in json.loads((OUT/'optimal.json').read_text())]
    required=np.unique([encode(r) for cover in examples for r in cover])
    ids=np.flatnonzero(np.isin(codes,required,kind='sort'))
    return set(ids.tolist())

def dual(q,active):
    best=1e12
    start=time.monotonic()
    for iteration in range(75):
        ids=np.array(sorted(active))
        rows=columns(ids)
        a=mat(rows)
        lp=linprog(-rows[:,6].astype(float),A_eq=a[:84],b_eq=np.r_[np.ones(83),27],
                   A_ub=a[84:],b_ub=[q],method='highs',options={'threads':1})
        assert lp.success
        v=np.rint(np.r_[0,-lp.eqlin.marginals,-lp.ineqlin.marginals]*scale).astype(np.int64)
        mx,extra=price(v)
        v[84]+=mx
        total=int(sum(v)+26*v[84]+(q-1)*v[-1])
        if total<best:best=total;value=v.tolist()
        active.update(extra.tolist())
        if iteration%10==0:print('step',q,iteration,len(active),-lp.fun,best/scale,flush=True)
        if mx<=50 or best/scale<-lp.fun+0.001:break
    assert price(value)[0]<=0
    support=[int(i) for i,x in zip(ids,lp.x) if x>1e-8]
    print('q',q,'upper + 1',best//scale+1,'seconds',time.monotonic()-start,flush=True)
    return dict(v=value,price=best,upper=best//scale+1,steps=iteration+1,support=support)
if __name__=='__main__':
    t=time.monotonic()
    active=init()
    out={}
    for q in [4,3,*range(5,16)]:
        out[q]=dual(q,active)
        save('budgets',out)
    print(time.monotonic()-t)
