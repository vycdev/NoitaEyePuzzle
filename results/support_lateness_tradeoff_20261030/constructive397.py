from common397 import *
from triangle397 import triangle_audit
from stage1 import returns,repeats
import itertools

def tape(target):
 p=list(range(len(target)));out=[]
 for i,x in enumerate(target):
  if p[i]!=x:
   j=p.index(x);p[i],p[j]=p[j],p[i];out.append([i,j])
 assert p==target
 return out

def make(N,A,m):
 assert N>=2*A+1 and m%2==0 and m>=6 and m<=N
 Q=[(j+1)%N for j in range(N)];R=[2*a for a in range(A)];Ts=[];tapes=[]
 for a in range(A):
  T=list(range(N));shift=2*a if a in [1,2] else 0
  if shift:
   for j in range(m):T[j]=(j+shift)%m
  ps=tape(T)
  assert len(ps)<=8 and len(ps)%2==0
  while len(ps)<8:ps.extend([[0,2],[0,2]])
  check=list(range(N))
  for x,y in ps:check[x],check[y]=check[y],check[x]
  assert check==T and len(ps)==8
  Ts.append(T);tapes.append(ps)
 U=[[Q[j] for j in T] for T in Ts]
 # Stronger than current-letter ejection: every action sends the entire read bank away from it.
 assert all(not (set(u[j] for j in R)&set(R)) for u in U)
 return dict(N=N,A=A,m=m,Q=Q,read=R,tapes=tapes,actions=U)

def codec(k,p):
 D=list(range(k['N']));out=[]
 for a in p:
  out.append(D[k['read'][a]]);D=[D[j] for j in k['actions'][a]]
 assert all(x!=y for x,y in zip(out,out[1:]))
 return out

def codec_inverse(k,p):
 pos=list(range(k['N']));out=[]
 for a in p:
  out.append(pos.index(k['read'][a]));u=k['actions'][a];iv=[u.index(j) for j in range(k['N'])];pos=[iv[j] for j in pos]
 return out

def main():
 clock('Stage2 constructive proof control; before Stage3 arm test')
 cases=[]
 for N,A,m in [(9,3,6),(83,27,10),(83,30,10)]:
  k=make(N,A,m);L=32 if N==83 else 8
  pt=[[0,a]+[0]*L for a in range(3)];S=[codec(k,p) for p in pt]
  assert S==[codec_inverse(k,p) for p in pt]
  H=[]
  for i,j in itertools.combinations(range(3),2):
   x,y=S[i][2:],S[j][2:];assert len(set(x))==len(set(y))==L
   H.append(dict(i=i,j=j,start=2,end=2+L,other_start=2,other_end=2+L,offset=0,length=L,arrows=sorted(dict(zip(x,y)).items())))
  audit=triangle_audit(dict(S=S,H=H));s,e=returns(S)
  toy_early=sum(S[i][2+t]==S[j][2+t] for i,j in itertools.combinations(range(3),2) for t in range(2))
  toy_total=sum(S[i][2+t]==S[j][2+t] for i,j in itertools.combinations(range(3),2) for t in range(8))
  toy_e=toy_early/toy_total if toy_total else None
  assert audit['best']==L and audit['bad']==0 and (e==0 if N==83 else toy_e==0)
  assert all(x==0 for x in repeats([v[2:] for v in S]))
  cases.append(dict(N=N,A=A,m=m,L=L,key=k,plaintext=pt,outputs=S,triangle_support=audit['best'],triangle_conflicts=0,E2of8=toy_e if N==9 else None,E8=e,S2_three_body=s,aligned_rho1to16=repeats([v[2:] for v in S]),own_body_rho8=repeats(S)[7],independent_physical=True,universally_no_doubles=True,scope='explicit legal witness only; not a nine-body source model'))
 save('CONSTRUCTIVE.json',dict(status='PASS',cases=cases,claim='No mandatory support cost follows from late equality returns, even at fixed eight-swap action length after a common shuffle. Source repetition on a long read orbit is an escape.'))
 clock('Stage2 final checkpoint')
if __name__=='__main__':main()
