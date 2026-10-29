import numpy as np
import learn
G=[x for x in range(353020000,353020100) if x%9<3][:16]+[x for x in range(353020000,353020100) if x%9>=3][:16]
g=np.repeat(G,2);y=np.tile([0,1],32);f=learn.folds(g)
for k in range(4):
 tr=f!=k;te=~tr
 assert not set(g[tr])&set(g[te]);assert len(set(g[te]))==8
 inner=learn.folds(g[tr])
 for j in range(4):assert not set(g[tr][inner==j])&set(g[tr][inner!=j])
 X=np.zeros((len(g),40));X[:,0]=np.arange(len(g));m=learn.fit_log(X[tr],y[tr],1.)
 assert m['mean'][0]==X[tr,0].mean() and m['mean'][0]!=X[:,0].mean()
print('Outer/inner group separation and train-only mean: pass')
