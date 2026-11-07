"""Numerical checks independent of the FFT implementation, synthetic only."""
from em1170_hmm import *
def main():
 rng=np.random.default_rng(1170000100);q=normalize(rng.random((27,56)));E=normalize(rng.random((83,83)));lm=normalize(rng.random((27,27)));pi=normalize(rng.random(27));ct=[[1,7,18,82]];crib=[[]]
 ll,qc,ec,posts=forward_full(ct,q,E,lm,pi,crib)
 # Direct dense2241x2241 transition, not cyclic convolution.
 T=np.zeros((2241,2241))
 for a in range(A):
  for x in range(N):
   for b in range(A):T[a*N+x,b*N+(x+RR+b)%N]=lm[a,b]*q[a]
 v=np.zeros((A,N));v[AA,AA]=pi;direct=[];sc=[]
 for t,g in enumerate(ct[0]):
  if t:v=(v.ravel()@T).reshape(A,N)
  v*=E[:,g];sc.append(v.sum());v/=v.sum();direct.append(v.copy())
 assert abs(ll-np.log(sc).sum())<1e-10
 # Finite difference of unnormalized q weight: dLL/dlogq = expected count.
 errors=[]
 for a,r in [(0,3),(14,29),(26,55)]:
  dq=q.copy();dq[a,r]*=math.exp(1e-5);lp=forward_full(ct,dq,E,lm,pi,crib)[0];errors.append(abs((lp-ll)/1e-5-qc[a,r]))
 assert max(errors)<1e-5
 assert abs(qc.sum()-3)<1e-10 and abs(ec.sum()-4)<1e-10
 key=draw(1170000200);pt=[[0,4,26,3,3,2],[1,25,7,1]];cipher=emit(key,pt);EE=naming(key)
 kl,kq,_,kp=forward_known(cipher,q,EE,lm,pi,[[],[]]);fl,fq,fe,fp=forward_full(cipher,q,EE,lm,pi,[[],[]]);assert abs(kl-fl)<1e-9 and np.max(abs(kq-fq))<1e-9
 vk=viterbi_known(cipher,q,EE,lm,pi,[[],[]]);vf=viterbi_full(cipher,q,EE,lm,pi,[[],[]]);assert vk==vf
 # Dense Viterbi for a four-token unknown-naming example.
 v=np.full(2241,-1e100);v[AA*N+AA]=np.log(pi)+np.log(E[AA,ct[0][0]]);back=[]
 for g in ct[0][1:]:
  z=v[:,None]+np.log(np.maximum(T,1e-300));bp=z.argmax(axis=0);v=z[bp,np.arange(2241)]+np.tile(np.log(E[:,g]),A);back.append(bp)
 at=int(v.argmax());text=[at//N]
 for bp in reversed(back):at=int(bp[at]);text.append(at//N)
 assert viterbi_full(ct,q,E,lm,pi,crib)[0]==text[::-1]
 # Known key and direct scaling replay.
 for row,body in zip(pt,cipher):
  co=np.argmax(EE,axis=0);rr=rtable(key);y=[row[0]]
  for a,b in zip(row,row[1:]):y.append((y[-1]+int(rr[a])+b)%83)
  assert y==co[body].tolist()
 write(R/('NUMERICAL_CONTROLS_FINAL1170.json' if os.environ.get('EM1170_CONTROL_PREFIX') else 'NUMERICAL_CONTROLS1170.json'),dict(status='PASS',dense_likelihood_error=abs(ll-np.log(sc).sum()),finite_difference_count_errors=errors,expected_transition_total=float(qc.sum()),expected_emission_total=float(ec.sum()),known_full_likelihood_error=abs(kl-fl),known_full_count_error=float(np.max(abs(kq-fq))),viterbi_known_full_equal=True,viterbi_dense_full_equal=True,scaled_physical_replay=True))
 print('numerical PASS',flush=True)
if __name__=='__main__':main()
