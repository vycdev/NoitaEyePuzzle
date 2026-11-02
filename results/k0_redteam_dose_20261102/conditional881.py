"""Second implementation of THEORY870's integer prefix/completion law.
No producer sampler implementation used to write this file.
"""
from common881 import *
from functools import lru_cache
from bisect import bisect_right

def choose(n,k):return math.comb(n,k)if 0<=k<=n else 0
def fall(n,k):return math.factorial(n)//math.factorial(n-k)if 0<=k<=n else 0
@lru_cache(None)
def completion(a,b,c,cr,cb,cn,l,h):
 if min(a,b,c,cr,cb,cn,l,h)<0 or l>a+b or h>c:return 0
 out=0
 for u in range(max(0,l-b,a-cb),min(a,l)+1):
  out+=choose(a,u)*choose(b,l-u)*choose(c,h)*fall(cn,l)*fall(cb,a-u)*math.factorial(cr+cb-a+u)*math.factorial(c-h)if cr+cb-a+u>=0 and c>=h and cr+cb-a+u==b-l+u+h else 0
 return out

def states(N,F,A,H):
 B=F-A;C=N-F
 for typ,sz in [('R',A),('B',B),('N',C)]:
  if not sz:continue
  rf=typ!='N';rr=typ=='R';rb=typ=='B';rn=typ=='N'
  for r in range(H+1):
   if r<int(rr)or r>A or H-r<int(rb)or H-r>B:continue
   labels=choose(H-int(rf),r-int(rr))*fall(A-int(rr),r-int(rr))*fall(B-int(rb),H-r-int(rb))
   for n in range(int(rn),C+1):
    nl=fall(C-int(rn),n-int(rn));a=A-r;b=F-H+1-a;c=C-n;cr=A-r+int(rr);cb=B-H+r+int(rb);cn=C-n+int(rn)
    for x in range(H):
     binary=choose(H-1,x)*(choose(n-1,x)if rn else (int(n==0)if x==0 else choose(n-1,x-1)))
     if not binary:continue
     path=sz*labels*nl*binary
     for k in range(x+int(rn),min(F,C)+1):
      comp=completion(a,b,c,cr,cb,cn,k-x,k-x-int(rn))
      if comp:yield (typ,r,n,x,k),path*comp
class Conditional:
 def __init__(self,A,N=83,F=41,H=14,q=15673386,den=1000000000):
  self.A,self.N,self.F,self.H=A,N,F,H;C=N-F;lc=math.lcm(*(math.comb(C,k)for k in range(min(F,C)+1)));s=0;self.rows=[];self.cum=[];hist=collections.Counter()
  for state,count in states(N,F,A,H):
   k=state[-1];w=count*q**k*(den-q)**(F-k)*(lc//math.comb(C,k));s+=w;self.rows.append(state);self.cum.append(s);hist[state[0],k]+=count
  self.total=s;self.prob=s/(N*den**F*math.factorial(F)*math.factorial(C)*lc);self.hist=hist
 def draw(self,rng):
  A,N,F,H=self.A,self.N,self.F,self.H;typ,r,n,x,k=self.rows[bisect_right(self.cum,rng.randrange(self.total))];C=N-F;B=F-A
  others=list(range(1,N));rng.shuffle(others);R=[];Bs=[];Ns=[]
  for name,count,target in [('R',A,R),('B',B,Bs),('N',C,Ns)]:
   if typ==name:target.append(0);count-=1
   target.extend(others[:count]);del others[:count]
  fpos=list(range(H));fixedR=int(typ=='R');fixedB=int(typ=='B');eligible=list(range(int(typ!='N'),H));rpos=set(rng.sample(eligible,r-fixedR))
  if fixedR:rpos.add(0)
  rr=[p for p in R if p!=0];bb=[p for p in Bs if p!=0];nn=[p for p in Ns if p!=0];rng.shuffle(rr);rng.shuffle(bb);rng.shuffle(nn)
  fs=[]
  for j in range(H):
   if j==0 and typ!='N':fs.append(0)
   elif j in rpos:fs.append(rr.pop())
   else:fs.append(bb.pop())
  ngaps=x+int(typ=='N');lengths=[]
  if ngaps:
   cuts=sorted(rng.sample(range(1,n),ngaps-1));lengths=[v-u for u,v in zip([0,*cuts],[*cuts,n])]
  path=[]
  if typ=='N':path=[0]+[nn.pop()for _ in range(lengths.pop(0)-1)]
  gaps=set(rng.sample(range(H-1),x))
  for j,p in enumerate(fs):
   path.append(p)
   if j in gaps:path.extend(nn.pop()for _ in range(lengths.pop(0)))
  S=[-1]*N
  for p,q in zip(path,path[1:]):S[p]=q
  usedrows=set(path[:-1]);usedcols=set(path[1:]);W=set(fs)
  ar=[p for p in R if p not in usedrows and p not in W];br=[p for p in R+Bs if p not in usedrows and p not in ar];crr=[p for p in Ns if p not in usedrows]
  colsR=[p for p in R if p not in usedcols];colsB=[p for p in Bs if p not in usedcols];colsN=[p for p in Ns if p not in usedcols];l=k-x;h=k-x-int(typ=='N')
  us=[];ww=[]
  for u in range(max(0,l-len(br),len(ar)-len(colsB)),min(len(ar),l)+1):
   w=choose(len(ar),u)*choose(len(br),l-u)*choose(len(crr),h)*fall(len(colsN),l)*fall(len(colsB),len(ar)-u)*math.factorial(len(colsR)+len(colsB)-len(ar)+u)*math.factorial(len(crr)-h)
   if w:us.append(u);ww.append(w)
  pick=rng.randrange(sum(ww));u=next(u for u,w in zip(us,ww)if (pick:=pick-w)<0)
  def subset(v,n):return rng.sample(v,n)
  toN=subset(ar,u)+subset(br,l-u);toF=subset(crr,h);arF=[p for p in ar if p not in toN];otherF=[p for p in br if p not in toN]+toF;otherN=[p for p in crr if p not in toF]
  destN=subset(colsN,l);destB=subset(colsB,len(arF))
  for rows,cols in [(toN,destN),(arF,destB),(otherF,colsR+[p for p in colsB if p not in destB]),(otherN,[p for p in colsN if p not in destN])]:
   rng.shuffle(cols)
   assert len(rows)==len(cols)
   for p,q in zip(rows,cols):S[p]=q
  rng.shuffle(R)
  assert sorted(S)==list(range(N)) and {p for p in R if S[p]in R}<=W
  return dict(S=S,read=R,F=sorted(R+Bs),deck=rng.sample(range(N),N),Q=True,span=len(path)-1)
def finite():
 result=[]
 for N,F,A,H in [(5,3,2,2),(7,4,3,3)]:
  predicted=collections.Counter()
  for state,count in states(N,F,A,H):predicted[state[0],state[-1]]+=count
  actual=collections.Counter();R=set(range(A));B=set(range(A,F))
  for S in itertools.permutations(range(N)):
   k=sum(S[p]>=F for p in range(F));P={p for p in R if S[p]in R}
   for root in range(N):
    seen=set();w=[];p=root
    while p not in seen:
     seen.add(p)
     if p<F:w.append(p)
     if len(w)==H:break
     p=S[p]
    if len(w)==H and P<=set(w):actual['R'if root in R else'B'if root in B else'N',k]+=1
  assert actual==predicted,(N,actual,predicted)
  result.append(dict(N=N,F=F,A=A,H=H,agree=True,total=sum(actual.values()),cells={str(k):v for k,v in actual.items()}))
 return result
if __name__=='__main__':
 clock('A_Q_before');out={'finite':finite(),'full':{}}
 for A in (27,30):
  c=Conditional(A);k=c.draw(random.Random(seed('Qfirst',A)));out['full'][A]=dict(states=len(c.rows),probability=c.prob,frame=k)
 write(D/'FIRST_Q_OUTPUT.json',out);checkpoint('A_Q_first_output')
