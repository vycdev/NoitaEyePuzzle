import json,math
import numpy as np
import pilot
x=np.array([[1.,np.nan,np.inf,-np.inf],[1.,1.,-np.inf,0.],[1.,1.,0.,np.inf],[1.,2.,1.,1.]])
cut=pilot.cuts(x);z=pilot.bins(x,cut)
assert np.all(z[:,0]==0) and z[0,1]==4 and z[1,1]==0
assert z[0,2]==3 and z[1,2]==0 and z[0,3]==0 and z[2,3]==3
# The 19-feature test is invariant to relabeling rows and agrees with a direct Pearson count.
rng=np.random.default_rng(9); x=rng.normal(size=(36,19));y=np.repeat([0,1],18);z=pilot.encode(pilot.bins(x,pilot.cuts(x))); perms=[rng.permutation(36) for _ in range(9)]
a,m=pilot.statistics(z,y,perms)
for j in range(len(pilot.MENU)):
 cells=5 if len(pilot.MENU[j])==1 else 25
 table=np.array([np.bincount(z[y==c,j],minlength=cells) for c in (0,1)])
 expected=table.sum(axis=0)/2
 val=sum((table[c,k]-expected[k])**2/expected[k] for c in (0,1) for k in range(cells) if expected[k])
 assert abs(a[j]-val)<1e-9
order=rng.permutation(36);inverse=np.argsort(order)
a2,m2=pilot.statistics(z[order],y[order],[inverse[p[order]] for p in perms]);assert np.allclose(a,a2) and np.allclose(m,m2)
# Recompute first pilot selection and test predictions by deliberately slow LOO counts.
rng=np.random.default_rng(211000000);x=rng.standard_normal((512,19))
for j in range(1,19):x[:,j]=.3*x[:,j-1]+math.sqrt(.91)*x[:,j]
y=np.tile(np.repeat([0,1],128),2);z=pilot.encode(pilot.bins(x,pilot.cuts(x[:256])))
scores=[]
for j,menu in enumerate(pilot.MENU):
 k=5 if len(menu)==1 else 25; predicted=[]
 for i in range(256):
  mask=np.arange(256)!=i
  p=[(np.count_nonzero((y[:256]==c)&mask&(z[:256,j]==z[i,j]))+1)/(np.count_nonzero((y[:256]==c)&mask)+k) for c in (0,1)]
  predicted.append(p[1]>=p[0])
 pred=np.array(predicted);scores.append((pred[y[:256]==1].mean()+(~pred[y[:256]==0]).mean())/2)
actual=pilot.choose(z[:256],y[:256]); assert abs(actual[0]-max(scores))<1e-12 and actual[1]==scores.index(max(scores))
record=json.load(open('results/tb3_o3_heldout_separation_20261029/PILOT.json'))['cases'][0];assert list(pilot.MENU[actual[1]])==record['selected']
print('PASS: ties, constant/missing/infinite bins, direct Pearson, permutation row invariance, brute-force LOO selection')
