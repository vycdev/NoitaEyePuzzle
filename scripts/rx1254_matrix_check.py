"""Independent soft-matrix orientation audit on ten fresh complete packets."""
from rx1254_puzzle import *
import numpy as np
from rx1254_soft import initialise
clock('stage1_matrix_orientation');rows=[]
for i in range(10):
 p,a=plant('EN' if i<5 else 'FI',1254000001000+i,0,30);n=83;P,u,m=initialise(p,1254);assert not u;out=[];rs=model.banks()
 for text,ct in zip(p['crib'],p['ciphertext']):
  F=np.eye(n)[p['fixed_q']];em=[]
  for x in text:
   em.append(int(np.argmax(F[:,rs[x]])));F=F@P[x].T;assert np.array_equal(F.sum(axis=0),np.ones(n)) and np.array_equal(F.sum(axis=1),np.ones(n))
  out.append(em)
 assert out==p['ciphertext'];rows.append(dict(seed=a['seed'],characters=sum(map(len,out)),same_as_physical=True))
dump('MATRIX_ORIENTATION1254',dict(status='PASS',rows=rows,characters=10270,convention='F[card,pos], P[new,old]=1 iff old=(T[new]+1)%N; Fnext=F@P.T; emit before update.'))
print('PASS 10270 numeric-matrix emissions')
