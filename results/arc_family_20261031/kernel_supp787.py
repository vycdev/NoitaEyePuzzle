print('787_KERNEL_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from itertools import product
def run():
 checkpoint('kernel_supplement_before');out=[]
 for N in [11,19,23]:
  A=3;bank=[0,2,4];X=set(bank);S=[(x+1)%N for x in range(N)];rng=np.random.default_rng(787050000+N);actions=[]
  for a in range(A):
   P=list(range(N))
   for side in [sorted(X),[p for p in range(N)if p not in X]]:
    v=rng.permutation(side).tolist()
    for j in range(min(3,len(side)//2)):p,q=v[2*j:2*j+2];P[p],P[q]=P[q],P[p]
   actions.append([S[P[p]]for p in range(N)])
  M=np.zeros((N,N))
  for U in actions:M[np.arange(N),U]+=1/A
  b=np.zeros(N);b[bank]=1;v=b.copy();proof=[]
  for gap in [1,2,3]:
   v=M@v;prob=float(b@v/A**2);hits=0;total=0
   for seq in product(range(A),repeat=4+gap):
    p=bank[(sum(seq[:4])+3)%A];q=bank[(sum(seq[gap:gap+4])+3)%A]
    for commit in reversed(seq[:gap]):q=actions[commit][q]
    hits+=p==q;total+=1
   assert abs(prob-hits/total)<1e-14;proof.append(dict(gap=gap,hits=hits,exhaustive_sequences=total,probability=prob))
  out.append(dict(N=N,A=A,checks=proof))
 write(D/'IID_SHORT_GAP_EXACT.json',dict(controls=out,proof='For FIFO3 at gaps1..3 under stationary iid uniform plaintext, condition on the committed letters. At least one shared unread letter remains uniform in the starting reader sum; an independent incoming letter makes the ending reader sum independently uniform. Thus both reader indices are independent uniform conditional on commits, and the exact fixed-key return probability is b^T M^g b/A^2, M=(1/A)sum_a U_a. Repeated action letters are included. From gap4 the starting reader is coupled to the commits, so this factorization is no longer asserted.',scope='Exact word-free full-machine gap1..3 identity, including gap2. Natural source correlations require their own joint distribution. The other kernels in SHORT_GAP_KERNEL are explicitly labelled approximations or counterfactuals.',status='LATE_DESCRIPTIVE',measurement_changes=0))
 # Correct nominal IRREG descriptions for cyclic-order naming (735). Readers
 # follow cycle order with A choices of starting reader, not arbitrary A! names.
 p=read(D/'DESCRIPTION_BITS.json')
 for A in [27,30]:
  for a in ['I_ARC','IRREG']:
   x=p['bits'][f'{a}/A{A}'];x['total']+=math.log2(A)-x['names'];x['names']=math.log2(A);x['qualification']='Nominal legal independent-bank subset plus one of A cyclic starting readers; fixed +1 cycle. Not A! arbitrary naming, not entropy of the finite trial seed, and not recoverable bits.'
 p['descriptive_correction']='Initial nominal bank naming factor A! replaced by A because735 names follow cycle order. No scientific row or verdict value changes.';write(D/'DESCRIPTION_BITS.json',p)
 checkpoint('kernel_supplement_complete',primes=3)
if __name__=='__main__':run()
