"""Independent score-level simulation; no imports from historical power implementation."""
import json, math, pathlib, hashlib, sys
from fractions import Fraction
import numpy as np
from scipy.stats import beta
D=pathlib.Path(__file__).parent
ARMS=['BC4','SG4','LR4']; B=4096

def tail(n,k):
 if not (0<=k<=n<=64): raise ValueError('bad sign counts')
 return Fraction(sum(math.comb(n,j) for j in range(k,n+1)),2**n)
LUT=np.array([[float(tail(n,k)) if k<=n else np.nan for k in range(65)] for n in range(65)])
def sign(diff):
 if not np.isfinite(diff).all(): raise ValueError('missing/nonfinite')
 pos=(diff>1e-12).sum(axis=1); neg=(diff< -1e-12).sum(axis=1); return LUT[pos+neg,pos],pos,neg

def holm(p):
 if p.ndim!=2 or p.shape[1]!=3 or not np.isfinite(p).all() or np.any((p<0)|(p>1)): raise ValueError('bad p')
 order=np.argsort(p,axis=1,kind='stable'); sorted_p=np.take_along_axis(p,order,axis=1); adj=np.maximum.accumulate(sorted_p*np.array([3,2,1]),axis=1).clip(max=1); out=np.empty_like(adj); np.put_along_axis(out,order,adj,axis=1); return out

def load():
 data=json.loads((D/'INPUTS.json').read_text())['selected']; z=[]
 for name,ci in [('joint_corner_encoder',1),('joint_corner_encoder',2),('marathon16',1)]:
  groups=data[name]; ordered=[r for lang in ['en','fi'] for r in groups if r[0]['language']==lang]; assert len(ordered)==32
  z.append(np.array([[r[0]['s'],r[0]['e8'],r[ci]['s'],r[ci]['e8'],r[ci]['ecap'],r[ci]['lcap']] for r in ordered],dtype=float))
 return z

def indices(rng,B,n):
 en=rng.integers(0,16,size=(B,n//2)); fi=rng.integers(16,32,size=(B,n//2)); a=np.empty((B,n),dtype=np.int64);a[:,::2]=en;a[:,1::2]=fi;return a

def run(n,seed,B,fixtures=None):
 rng=np.random.default_rng(seed+n); data=fixtures if fixtures is not None else load(); shared=indices(rng,B,n); lr=indices(rng,B,n); results=[]; raw=[]
 for i,base in enumerate(data):
  idx=lr if i==2 else shared; x=base[idx]; sadd=15-np.mean(base[:,2]-base[:,0]); eadd=np.mean(base[:,1]-base[:,3])-.10
  u=rng.random((B,n)); v=rng.random((B,n)); ns=x[:,:,2]+math.floor(sadd)+(u<(sadd-math.floor(sadd))); target=(x[:,:,3]+eadd)*ns; early=np.floor(target)+(v<(target-np.floor(target)))
  bad=(ns<=0)|(early<0)|(early>ns)|(early>x[:,:,4])|((ns-early)>x[:,:,5])|~np.isfinite(target)
  if bad.any():
   loc=np.argwhere(bad); np.savez_compressed(D/'generated'/'FEASIBILITY_FAILURE.npz',indices=idx,locations=loc,new_s2=ns,early=early,target=target); raise ValueError(f'feasibility failure arm {ARMS[i]} count {len(loc)}')
  de=x[:,:,1]-early/ns; ds=ns-x[:,:,0]; raw.append((de,ds,ns,early,idx)); pe,ep,en=sign(de); ps,sp,sn=sign(ds)
  results.append((pe,ps,ep,en,sp,sn,de.mean(axis=1),ds.mean(axis=1),ns))
 p_e=holm(np.stack([r[0] for r in results],axis=1));p_s=holm(np.stack([r[1] for r in results],axis=1))
 counts=[]
 for i,r in enumerate(results):
  ed=(p_e[:,i]<.01)&(r[6]>0); sd=(p_s[:,i]<.01)&(r[7]>0); joint=ed&sd; k=int(joint.sum()); sorted_s=np.sort(r[8],axis=1); lo=math.ceil(.025*n)-1;hi=math.ceil(.975*n)-1
  counts.append(dict(arm=ARMS[i],n=n,B=B,e8_count=int(ed.sum()),s2_count=int(sd.sum()),joint_count=k,joint_power=k/B,lower95=float(beta.ppf(.05,k,B-k+1)) if k else 0.,mean_e8=float(r[6].mean()),mean_s2=float(r[7].mean()),s2_66_containment=int(((sorted_s[:,lo]<=66)&(sorted_s[:,hi]>=66)).sum())))
 export={'p_e':p_e,'p_s':p_s}
 for i,(de,ds,ns,early,idx) in enumerate(raw):
  for key,val in [('de',de),('ds',ds),('ns',ns),('early',early),('idx',idx)]:export[f'{key}_{i}']=val
 return counts,export

def save(n,seed,B,path):
 counts,ex=run(n,seed,B); path.mkdir(parents=True,exist_ok=True); np.savez_compressed(path/f'n{n}.npz',**ex); (path/f'n{n}.json').write_text(json.dumps(counts,indent=2)+'\n'); return counts
if __name__=='__main__':
 seed=int(sys.argv[1]); path=D/'generated'/sys.argv[2]
 for n in (32,64): print(json.dumps(save(n,seed,B,path)))
