import json,sys,numpy as np
from finalize import load
p,t,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);d,_,_,_=load(p,n);tab=json.load(open(t));draws=json.load(open(t+'.draws'));delta=d[:,:,:,1,:].astype(int)-d[:,:,:,0,:].astype(int);b=[]
for a,c in draws:
 assert len(a)==n//2 and len(c)==n//2 and all(v%2==0 for v in a) and all(v%2==1 for v in c)
 b.append((delta[a].mean(axis=0)+delta[c].mean(axis=0))/2)
b=np.array(b)
for i,cell in enumerate(['k0','k1','k2','k3','k4','fixed2','free_text']):
 for j,reader in enumerate(['K0','LF3','LF4']):
  for k,event in enumerate(['any13','return13','mask']):
   assert np.allclose(np.quantile(b[:,i,j,k],[.025,.975]),tab['events'][f'{cell}/{reader}/{event}']['bootstrap95'],atol=0,rtol=0)
print(json.dumps({'whole_replicate_draws':len(draws),'intervals':63,'discrepancies':0}))
