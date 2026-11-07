"""Bigram forward-backward for the scaled additive Z83 puzzle.

q[a,r] is a relaxed successor table, not a legal deterministic key. E[x,g]
is a soft naming permutation. Every hard proposal needs exact certification.
"""
from em1170_common import *
import numpy as np
from scipy.optimize import linear_sum_assignment
N=83;A=27;RR=np.arange(1,57);AA=np.arange(A);XX=np.arange(N)
MINUS=(XX[None,:]-AA[:,None])%N;PLUS=(XX[None,:]+AA[:,None])%N
def normalize(a):return a/np.maximum(a.sum(axis=-1,keepdims=True),1e-300)
def safe_log(a):return np.where(a>0,np.log(np.maximum(a,1e-300)),-1e100)
def naming(key):
 E=np.zeros((N,N));E[(28*np.arange(N))%N,np.array(key['reset'])]=1;return E
def rtable(key):return (28*np.array(key['shifts'])-AA)%N
def transition(q,delta,lm):
 r=delta-AA;valid=(r>=1)&(r<=56);return lm*q[:,np.clip(r-1,0,55)]*valid
def forward_known(ct,q,E,lm,pi,crib,stats=True):
 co=np.argmax(E,axis=0);qc=np.zeros_like(q);ll=0.;posts=[]
 for j,row in enumerate(ct):
  y=co[row];T=len(row);alpha=np.zeros((T,A));sc=np.ones(T);a0=int(y[0]);mask=np.ones((T,A))
  for t,a in enumerate(crib[j]):
   if a is not None:mask[t]=0;mask[t,a]=1
  if a0>=A:return -1e100,qc,None,[]
  alpha[0,a0]=pi[a0]*mask[0,a0];sc[0]=alpha[0].sum()
  if sc[0]<=0:return -1e100,qc,None,[]
  alpha[0]/=sc[0];trans=[]
  for t in range(1,T):
   tr=transition(q,int((y[t]-y[t-1])%N),lm)*mask[t];trans.append(tr);alpha[t]=alpha[t-1]@tr;sc[t]=alpha[t].sum()
   if sc[t]<=1e-280:return -1e100,qc,None,[]
   alpha[t]/=sc[t]
  ll+=np.log(sc).sum();beta=np.ones(A);post=np.empty_like(alpha);post[-1]=alpha[-1]
  for t in range(T-1,0,-1):
   tr=trans[t-1];xi=alpha[t-1,:,None]*tr*beta[None,:]/sc[t];delta=int((y[t]-y[t-1])%N);r=delta-AA;valid=(r>=1)&(r<=56)
   for b in np.flatnonzero(valid):qc[:,r[b]-1]+=xi[:,b]
   beta=tr@beta/sc[t];post[t-1]=alpha[t-1]*beta
  posts.append(post)
 return float(ll),qc,None,posts
def forward_full(ct,q,E,lm,pi,crib,stats=True):
 qr=np.zeros((A,N));qr[:,1:57]=q;qf=np.fft.rfft(qr,axis=1);qc=np.zeros((A,N));ec=np.zeros((N,N));ll=0.;posts=[]
 for j,row in enumerate(ct):
  T=len(row);alpha=np.empty((T,A,N));sc=np.empty(T);mask=np.ones((T,A,1))
  for t,a in enumerate(crib[j]):
   if a is not None:mask[t]=0;mask[t,a]=1
  alpha[0]=0;alpha[0,AA,AA]=pi*E[AA,row[0]];alpha[0]*=mask[0];sc[0]=alpha[0].sum()
  if sc[0]<=1e-280:return -1e100,qc[:,1:57],ec,[]
  alpha[0]/=sc[0]
  for t in range(1,T):
   conv=np.fft.irfft(np.fft.rfft(alpha[t-1],axis=1)*qf,n=N,axis=1);v=lm.T@np.maximum(conv,0);alpha[t]=v[AA[:,None],MINUS]*E[:,row[t]][None,:]*mask[t];sc[t]=alpha[t].sum()
   if sc[t]<=1e-280:return -1e100,qc[:,1:57],ec,[]
   alpha[t]/=sc[t]
  ll+=np.log(sc).sum();beta=np.ones((A,N));post=np.empty((T,A));post[-1]=alpha[-1].sum(axis=1);ec[:,row[-1]]+=alpha[-1].sum(axis=0)
  for t in range(T-1,0,-1):
   eb=beta*E[:,row[t]][None,:]*mask[t];u=lm@eb[AA[:,None],PLUS]
   uf=np.fft.rfft(u,axis=1);corr=np.fft.irfft(np.conj(np.fft.rfft(alpha[t-1],axis=1))*uf,n=N,axis=1)
   qc+=qr*np.maximum(corr,0)/sc[t]
   beta=np.maximum(np.fft.irfft(uf*np.conj(qf),n=N,axis=1),0)/sc[t];gamma=alpha[t-1]*beta;post[t-1]=gamma.sum(axis=1);ec[:,row[t-1]]+=gamma.sum(axis=0)
  posts.append(post)
 return float(ll),qc[:,1:57],ec,posts
def hard_naming(E):
 rows,cols=linear_sum_assignment(-np.log(np.maximum(E,1e-300)));reset=np.empty(N,dtype=int);reset[(3*rows)%N]=cols;return reset.tolist()
def hard_key(q,E):return dict(n=N,A=A,model='M1',reset=hard_naming(E),bank=bank(),shifts=(3*(AA+np.argmax(q,axis=1)+1)%N).tolist())
def viterbi_known(ct,q,E,lm,pi,crib):
 co=np.argmax(E,axis=0);out=[];loglm=np.log(lm)
 for j,row in enumerate(ct):
  y=co[row];v=np.full(A,-1e100);bp=[]
  if y[0]<A:v[y[0]]=math.log(pi[y[0]])
  if crib[j] and crib[j][0] is not None:v[AA!=crib[j][0]]=-1e100
  for t in range(1,len(row)):
   tr=transition(q,int((y[t]-y[t-1])%N),lm);z=v[:,None]+safe_log(tr);p=z.argmax(axis=0);v=z[p,AA];v[tr.sum(axis=0)==0]=-1e100
   if t<len(crib[j]) and crib[j][t] is not None:v[AA!=crib[j][t]]=-1e100
   bp.append(p)
  a=int(v.argmax());text=[a]
  for p in reversed(bp):a=int(p[a]);text.append(a)
  out.append(text[::-1])
 return out
def viterbi_full(ct,q,E,lm,pi,crib):
 # Exact max-product factorization, C++ single-thread implementation.
 import ctypes
 lib=ctypes.CDLL(str(G/'viterbi.dylib'));fn=lib.em_viterbi;ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');iptr=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');fn.argtypes=[ctypes.c_int,iptr,ptr,ptr,ptr,ptr,iptr,iptr]
 out=[]
 for j,row in enumerate(ct):
  cr=np.full(len(row),-1,dtype=np.int32)
  for t,a in enumerate(crib[j]):
   if a is not None:cr[t]=a
  result=np.zeros(len(row),np.int32);fn(len(row),np.array(row,np.int32),np.ascontiguousarray(safe_log(q)),np.ascontiguousarray(safe_log(E)),np.ascontiguousarray(np.log(lm)),np.ascontiguousarray(np.log(pi)),cr,result);out.append(result.tolist())
 return out
def fit(spec,tag):
 lmfile=np.load(G/'lm.npz');lm=lmfile['lm'];pi=lmfile['pi']
 if spec.get('uniform_lm'):lm=np.full((A,A),1/A);pi=np.full(A,1/A)
 ct=spec['ciphertext'];crib=spec.get('crib',[[] for _ in ct]);known='supplied_naming' in spec
 Efixed=naming(dict(reset=spec['supplied_naming'])) if known else None
 iterations=spec.get('iterations',40);restarts=spec.get('restarts',4 if known else 3);records=[];candidates=[];start=time.monotonic()
 true=spec.get('diagnostic_truth');trueE=naming(true['key']) if true else None;tr=rtable(true['key']) if true else None
 if true:
  tq=np.zeros((A,56));tq[AA,tr-1]=1;true_ll=(forward_known if known else forward_full)(ct,tq,trueE,lm,pi,crib)[0]
 else:true_ll=None
 for restart in range(restarts):
  rng=np.random.default_rng(spec.get('em_seed',1170000000)+restart);q=normalize(rng.gamma(1.,1.,(A,56)));q=.85*q+.15*np.eye(56)[rng.integers(0,56,A)]
  E=Efixed.copy() if known else normalize(rng.gamma(5.,1.,(N,N)))
  if spec.get('true_start'):
   q=np.zeros((A,56));q[AA,tr-1]=1;E=trueE.copy()
  for iteration in range(iterations):
   ll,qc,ec,posts=(forward_known if known else forward_full)(ct,q,E,lm,pi,crib)
   text=(viterbi_known if known else viterbi_full)(ct,q,E,lm,pi,crib)
   rec=dict(restart=restart,iteration=iteration,log_likelihood=ll,seconds=time.monotonic()-start,q_mean_entropy=float(-np.sum(q*np.log(np.maximum(q,1e-300)),axis=1).mean()),q_mean_max=float(q.max(axis=1).mean()),naming_mean_max=float(E.max(axis=1).mean()),emission_row_sum_error=float(np.max(abs(E.sum(axis=1)-1))))
   if true:rec.update(correct=sum(a==b for a,b in zip(sum(text,[]),sum(true['plaintext'],[]))),r_correct=int(np.sum(q.argmax(axis=1)+1==tr)),naming_correct=int(np.sum(np.argmax(E,axis=1)==np.argmax(trueE,axis=1))),true_log_likelihood=true_ll)
   records.append(rec)
   with (G/f'outputs/{tag}.iterations.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
   if iteration==iterations-1:
    key=hard_key(q,E);candidate=dict(restart=restart,log_likelihood=ll,key=key,plaintext=text,r=(q.argmax(axis=1)+1).tolist(),coord_confidence=E.max(axis=1).tolist(),r_confidence=q.max(axis=1).tolist());candidates.append(candidate);break
   power=1. if iteration<10 else 1.15 if iteration<25 else 1.4
   # Exact zeros are preserved for the true-start controls. Other starts have
   # positive support throughout, including after deterministic annealing.
   if not spec.get('true_start'):qc+=1e-7
   q=normalize(np.maximum(qc,0)**power)
   if not known:
    ec=np.maximum(ec,0)+(0 if spec.get('true_start') else .01);E=ec**power
    for _ in range(20):E=normalize(E);E=normalize(E.T).T
    E=normalize(E)
  print('restart',restart,'ll',ll,'elapsed',time.monotonic()-start,flush=True)
 selected=max(candidates,key=lambda x:(x['log_likelihood'],-x['restart']))
 out=dict(status='PROPOSAL',known_naming=known,seconds=time.monotonic()-start,selected=selected,candidates=candidates,trace=records,true_log_likelihood=true_ll,certified=False)
 write(G/f'outputs/{tag}.proposal.json',out);return out
if __name__=='__main__':fit(read(sys.argv[1]),sys.argv[2])
