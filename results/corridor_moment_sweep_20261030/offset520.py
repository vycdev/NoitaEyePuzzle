"""Exact reader-fixed conjugacy of the two offset action tables."""
from sweep520 import *
def verify():
 checked=0
 for w in range(16,42):
  for m in (1,2,3,5,8,13):
   Q=list(range(83))
   for j in range(w):Q[2*j+1]=2*((j-1)%w)+1
   inv=[0]*83
   for i,x in enumerate(Q):inv[x]=i
   for A in (27,30):
    z=key(w,m,0,A);one=key(w,m,1,A)
    assert all(Q[r]==r for r in z['read'])
    for u,v in zip(z['actions'],one['actions']):
     assert all(v[i]==inv[u[Q[i]]] for i in range(83));checked+=83
 return dict(nominal_tables=312,alphabet_action_entries=checked,conjugator='Q fixes even and site82; on odd rail j<w maps j to j-1 modulo w, fixes remaining odd sites',identity='U_(w,m,1),a = Q^-1 o U_(w,m,0),a o Q; Q fixes every reader',consequence='Every equality path and moment is equal for paired offsets; the action tables themselves remain distinct.')
if __name__=='__main__':save(D/'OFFSET_EQUIVALENCE.json',verify())
