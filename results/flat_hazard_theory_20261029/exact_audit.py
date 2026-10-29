"""Independent finite checks of two-sided moments and support-length counting."""
from model import *
from validate import clock,save
from analytic import even_length_possible
import itertools,math

def length(p):
 seen=set();cycles=0
 for q in range(len(p)):
  if q in seen:continue
  cycles+=1
  while q not in seen:seen.add(q);q=p[q]
 return len(p)-cycles

def main():
 clock('before_independent_finite_audit');rows=[]
 for z,kind in enumerate(['uniform','tc']):
  for m in MS:
   k=key(m,kind,122000000+z*100000+m);d=delta(k);H=Hdelta(d);U=k['U'];direct=np.zeros((N,N));ret=0
   for a in range(A):
    for b in range(A):
     if a==b:continue
     D=U[a];E=d[U[b]]
     rel=np.argsort(D)[E];direct[rel,ID]+=1/(A*(A-1))
     ret+=int(ID[k['read'][a]]==d[k['read'][b]])
   err=float(np.max(abs(direct-step(H,k,True))));reterr=abs(ret/(A*(A-1))-reward(H,k,True));assert err<1e-12 and reterr<1e-12
   rows.append({'kind':kind,'m':m,'physical_one_step_distinct_letter_pairs':A*(A-1),'max_H_error':err,'cross_read_return_error':reterr})
 # Full independent permutation enumeration, including parity and transposition distance.
 globalchecks=[]
 perms=list(itertools.permutations(range(7)))
 for lim in [0,2,4,6]:
  actual={sum(1<<i for i,v in enumerate(p) if i!=v) for p in perms if length(p)<=lim and length(p)%2==0}
  expected={mask for mask in range(1<<7) if even_length_possible(mask.bit_count(),0,lim)}
  assert actual==expected
  globalchecks.append({'n':7,'even_transposition_budget':lim,'support_sets':len(actual),'permutations_enumerated':len(perms)})
 classchecks=[]
 for lim in [0,2,4,6]:
  actual=set()
  for p in itertools.permutations(range(3)):
   for q in itertools.permutations(range(3,7)):
    v=p+q
    if length(v)<=lim and length(v)%2==0:actual.add(sum(1<<i for i,x in enumerate(v) if i!=x))
  expected={mask for mask in range(1<<7) if even_length_possible((mask&7).bit_count(),(mask>>3).bit_count(),lim)}
  assert actual==expected
  classchecks.append({'classes':[3,4],'even_transposition_budget':lim,'support_sets':len(actual),'permutations_enumerated':144})
 save('INDEPENDENT_FINITE_AUDIT.json',{'two_sided_physical_oracles':rows,'global_support_oracles':globalchecks,'closed_class_support_oracles':classchecks,'all_pass':True})
 clock('independent_finite_audit_complete')
if __name__=='__main__':main()
