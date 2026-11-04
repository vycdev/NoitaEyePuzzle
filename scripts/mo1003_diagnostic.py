"""Additional finite diagnostics of the explicit copy predicate, not new pilots."""
from mo1003_common import *
from mo1003_controls import extra,signature,verify,tied
from mo1003_physical_cl import encrypt
def main():
 clock('stage2_copy_predicate_diagnostic_begin');cases=[]
 for i,(pt,pairs)in enumerate([([[0],[1]],[[0,0,1,0,1]]),([[0,1,0],[1,0,1]],[[0,1,1,0,2]])]):
  N=6;A=2;w=[0,1,0,1];q=[2,0,4,1,3,5];ct=encrypt(pt,w,q,N,A)
  p=dict(N=N,A=A,ct=ct,crib=[[],[]],domains=[list(range(2))for _ in range(4)],fixed=[-1]*N,cap=30,limit=100000,enum=1)
  ref,rs=call(f'predicate_v2_{i}_reference',p,G/'reference');free,fs=call(f'predicate_v2_{i}_middle_free',p,G/'engine','-',extra=extra(0,0,len(pt[0]),[]));bound,bs=call(f'predicate_v2_{i}_middle_tied',p,G/'engine','-',extra=extra(0,0,len(pt[0]),pairs))
  assert rs['exhaustive']and fs['exhaustive']and bs['exhaustive'];assert signature(ref)==signature(free)
  wanted=[h for h in ref if tied(h,pairs)];assert signature(bound)==signature(wanted)
  if i==0:assert ref and not bound
  else:assert bound
  for hs in [ref,free,bound]:verify(hs,p)
  cases.append(dict(case=i,nominal_keys=16*math.factorial(N),reference=len(ref),unconditioned_middle=len(free),equality_conditioned=len(bound),all_sets_agree=True,premise='deliberately false at a common reset'if i==0 else'true displaced two-letter copy'))
 write(R/'COPY_PREDICATE_DIAGNOSTIC1003.json',dict(passed=True,post_pilot_implementation_validation=True,engine_unchanged=True,cases=cases,claim='Explicit equality predicates can remove otherwise legal model witnesses. They cannot be silently inferred from ciphertext isomorphism.'))
 clock('stage2_copy_predicate_diagnostic_complete')
if __name__=='__main__':main()
