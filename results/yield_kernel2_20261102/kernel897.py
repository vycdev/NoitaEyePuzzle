"""Controlled-history K2; physical probes, sparse logistic table, key mixture."""
from runtime897 import *
import runtime897 as R
from features897 import census,outcomes
import gzip
from scipy.sparse import csr_matrix
from scipy.optimize import minimize,brentq
from scipy.special import expit,ndtr,ndtri
from numpy.polynomial.hermite import hermgauss

NKEY=64
BASETRIAL=897100000
MODEL_NAMES=['intercept','lag4_depth','within4','depth_h8','depth_h16','depth_h32','gap_prev','run_length','lag4_h32','fork']
SIZES=[1,16*25,4,25*6,25*6,25*10,9*7,25,16*10,5]
STARTS=np.cumsum([0]+SIZES[:-1]);NC=sum(SIZES)
def ids(x):
 x=np.asarray(x);d=np.minimum(x[:,1],24);r=np.minimum(x[:,2],24);lag=(x[:,0]-1)//4
 h8=np.digitize(x[:,3],[1,4,7,8,9]);h16=np.digitize(x[:,4],[1,4,8,12,16]);h32=np.digitize(x[:,5],[1,4,8,12,16,20,24,28,32])
 gap=np.digitize(x[:,6],[1,2,3,4,5,9,17,64]);prev=np.digitize(x[:,7],[1,4,8,12,16,24])
 fork=np.searchsorted([2,5,9,20,24],x[:,10])
 vals=[np.zeros(len(x),int),lag*25+d,(x[:,0]-1)%4,d*6+h8,d*6+h16,d*10+h32,gap*7+prev,r,lag*10+h32,fork]
 return np.column_stack([v+o for v,o in zip(vals,STARTS)]).astype(np.int32)
def matrix(ix):
 return csr_matrix((np.ones(ix.size),ix.ravel(),np.arange(0,ix.size+1,ix.shape[1])),shape=(len(ix),NC))
def fit(ix,y,n):
 X=matrix(ix);pen=np.full(NC,4.);pen[0]=.01
 def obj(b):
  z=X@b;p=expit(z)
  return float(np.dot(n,np.logaddexp(0,z))-np.dot(y,z)+.5*np.dot(pen*b,b)),np.asarray(X.T@(n*p-y)).ravel()+pen*b
 init=np.zeros(NC);init[0]=math.log((y.sum()+.5)/(n.sum()-y.sum()+.5))
 result=minimize(obj,init,jac=True,method='L-BFGS-B',options=dict(maxiter=160,ftol=1e-11,gtol=1e-6,maxcor=15))
 return result.x,dict(success=bool(result.success),message=str(result.message),iterations=int(result.nit),objective=float(result.fun),gradient_max=float(abs(result.jac).max()))

def template_rows():
 templates=[];xx=[];bounds=[]
 rng=random.Random(seed('897|templates'))
 for lb in range(16):
  lo,hi=4*lb+1,4*lb+4
  for length in range(min(24,hi)+1):
   for gi,g in enumerate([0,1,2,4,8,16]):
    lag=rng.randint(max(lo,length),hi);start=lag-length+1 if length else lag
    mask=[0]*65
    if length:
     for t in range(start,lag+1):mask[t]=1
    requested=[4,8,11,16,24][(lb+length+gi)%5];prior=min(requested,max(0,start-g-1)) if g else 0
    prior_end=start-g-1
    if prior:
     for t in range(prior_end-prior+1,prior_end+1):mask[t]=1
     # Half of controlled histories include an additional earlier aligned run.
     if (lb+length+gi)%2 and prior_end-prior-g>=1:
      e=prior_end-prior-g;r=min(requested,e)
      for t in range(e-r+1,e+1):mask[t]=1
    a,b,f=rng.choice(TREE)
    fake=[[0]*(f+65),[0]*f+[1]*65]
    for t in range(1,65):fake[1][f+t]=0 if mask[t]else 1
    fake[1][f]=1
    x=census(fake,[(0,1,f)])
    positions=list(range(start,lag+1)) if length else[lag]
    # An immediate post-run mismatch supplies depth0 with the same prior field.
    if length and lag<64:positions.append(lag+1)
    picks=np.array(positions)-1
    # Prefix of the two physical probe bodies is identical strictly before fork.
    idx=len(templates);bounds.append((len(xx),len(xx)+len(picks)));xx.extend(x[picks].tolist())
    templates.append(dict(index=idx,lag=lag,length=length,gap=g,requested_prior=requested,actual_prior=prior,
                          mask=mask,fork=f,positions=positions,bounds=list(bounds[-1])))
 return templates,np.array(xx,np.int16),bounds

def binary_to_gaussian(corr,p):
 # Equal-marginal tetrachoric approximation; deterministic50-node quadrature.
 if corr<=0:return 0.
 nodes,weights=hermgauss(50);nodes=nodes*math.sqrt(2);weights=weights/math.sqrt(math.pi)
 p=float(np.clip(p,.002,.998));q=float(ndtri(p));target=p*p+corr*p*(1-p)
 def covariance(r):
  pp=ndtr((q-math.sqrt(r)*nodes)/math.sqrt(1-r))
  return float(np.dot(weights,pp*pp))-target
 if covariance(.97)<0:return .97
 return float(brentq(covariance,0,.97))

def build():
 checkpoint('stage2_kernel_before')
 R.setup();R.bases(NKEY,BASETRIAL,'kernel_keys')
 ts,x,bounds=template_rows();ix=ids(x);write(G/'templates.json',ts)
 np.save(G/'template_features.npy',x);np.save(G/'template_ids.npy',ix)
 out=dict(recipe='PREDICTION.md',version=2,keys_per_machine=NKEY,features=MODEL_NAMES,sizes=SIZES,
          templates=len(ts),scored_slots_per_key=len(x),machines={},roundtrip_messages={})
 for mi,m in enumerate(MACHINES):
  checkpoint('kernel_machine_before',machine=m)
  ys=np.empty((NKEY,len(x)),np.int8);As=[]
  path=G/f'probes_{m}.jsonl.gz'
  with gzip.open(path,'wt',compresslevel=1)as rf:
   for ki in range(NKEY):
    A=22 if m.endswith('A22') else 27 if ki%2==0 else 30
    k=R.key(BASETRIAL+ki,A,m);As.append(A)
    if ki<16:
     rng=random.Random(seed('897|roundtrip',m,ki));R.cipher([[rng.randrange(A)for _ in range(n)]for n in L],k,True)
    rng=random.Random(seed('897|probe',m,ki))
    for t in ts:
     f=t['fork'];p=[rng.randrange(A)for _ in range(f+65)];q=p[:f]+[(p[j]+rng.randrange(1,A))%A for j in range(f,len(p))]
     for lag in range(1,65):
      if t['mask'][lag]:q[f+lag]=p[f+lag]
     S=R.cipher([p,q],k);lo,hi=t['bounds'];y=[int(S[0][f+j]==S[1][f+j])for j in t['positions']]
     ys[ki,lo:hi]=y
     rf.write(canon(dict(machine=m,key_index=ki,A=A,template=t['index'],fork=f,pt=[p,q],S=S,positions=t['positions']))+'\n')
    if ki%16==15:checkpoint('kernel_keys_progress',machine=m,keys=ki+1)
  np.savez_compressed(G/f'fit_rows_{m}.npz',y=ys,A=As)
  models={}
  for A in sorted(set(As)):
   sel=np.flatnonzero(np.array(As)==A);Y=ys[sel];n=np.full(len(x),len(sel),float)
   beta,diag=fit(ix,Y.sum(axis=0).astype(float),n);z=beta[ix].sum(axis=1)
   bucket=x[:,12]*2+(x[:,1]>=4);offsets=[]
   for y in Y:
    def obj(v):
     zz=z+v[bucket];p=expit(zz)
     return float(np.logaddexp(0,zz).sum()-np.dot(y,zz)+8*np.dot(v,v)),np.bincount(bucket,p-y,minlength=10)+16*v
    r=minimize(obj,np.zeros(10),jac=True,method='L-BFGS-B',options=dict(maxiter=80,ftol=1e-11))
    offsets.append(r.x)
   offsets=np.array(offsets);pred=expit(z[None,:]+offsets[:,bucket]);rho=[];corrs=[]
   for b in range(5):
    ii=np.flatnonzero((x[1:,12]==b)&(x[1:,1]>1)&(x[1:,8]==x[:-1,8])&(x[1:,9]==x[:-1,9])&(x[1:,0]==x[:-1,0]+1))+1
    # The template boundary must never be mistaken for adjacent probe positions.
    boundary=set(e for s,e in bounds);ii=np.array([j for j in ii if j not in boundary],int)
    aa=Y[:,ii]-pred[:,ii];bb=Y[:,ii-1]-pred[:,ii-1]
    den=np.sqrt(pred[:,ii]*(1-pred[:,ii])*pred[:,ii-1]*(1-pred[:,ii-1]))
    corr=float(np.clip(aa.sum()*0+(aa*bb).sum()/max(1e-12,den.sum()),0,.95))
    pp=float((pred[:,ii].mean()+pred[:,ii-1].mean())/2) if len(ii)else .01
    rho.append(binary_to_gaussian(corr,pp));corrs.append(dict(binary=corr,marginal=pp,pairs=int(len(ii)*len(sel))))
   counts=np.zeros((5,6,2),int)
   for b in range(5):
    for d in range(6):
     ii=(x[:,12]==b)&(np.minimum(x[:,1],5)==d)
     counts[b,d]=[int(Y[:,ii].sum()),int(ii.sum()*len(sel))]
   models[str(A)]=dict(beta=np.round(beta,10).tolist(),offsets=np.round(offsets,10).tolist(),key_indices=sel.tolist(),rho=rho,
                       correlation_fit=corrs,fit=diag,counts=counts.tolist())
   checkpoint('kernel_fit_complete',machine=m,A=A,fit=diag,rho=rho)
  out['machines'][m]=models;out['roundtrip_messages'][m]=16*9
  write(D/'KERNELS2.json',out)
  checkpoint('kernel_machine_complete',machine=m,probes=NKEY*len(ts),rows=NKEY*len(x))
 out['sealed_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();out['probe_template_hash']=sha(G/'templates.json')
 # Compact serialization keeps the parameter receipt under the artifact cap.
 (D/'KERNELS2.json').write_text(canon(out)+'\n');write(D/'INPUT_PINS.json',R.PINS)
 checkpoint('stage2_kernel_complete',machines=6,probes=6*NKEY*len(ts),scored_slots=6*NKEY*len(x),kernel_sha=sha(D/'KERNELS2.json'))
 return out
if __name__=='__main__':build()
