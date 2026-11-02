from common879 import *
from functools import lru_cache
class Bank:
 """Exact integer independent-set DP on the undirected cycles of S."""
 def __init__(self,S,A):
  seen=set();order=[];ends=[];self.A=A
  for root in range(len(S)):
   if root in seen:continue
   p=root;start=len(order)
   while p not in seen:seen.add(p);order.append(p);p=S[p]
   ends.append((start,len(order)))
  self.order=order;self.end={s:e for s,e in ends};self.starts={s for s,e in ends};self.stop={e-1 for s,e in ends};self.selfloops={s for s,e in ends if e-s==1}
  @lru_cache(None)
  def count(i,k,prev,first):
   if k<0 or k>len(order)-i:return 0
   if i==len(order):return int(k==0)
   start=i in self.starts;last=i in self.stop
   if start:prev=0;first=0
   v=0
   for x in [0,1]:
    if x and(prev or i in self.selfloops or(last and first)):continue
    v+=count(i+1,k-x,0 if last else x,0 if last else(x if start else first))
   return v
  self.count=count;self.total=count(0,A,0,0)
 def draw(self,rng):
  if not self.total:return None
  i=0;k=self.A;prev=first=0;out=[]
  while i<len(self.order):
   start=i in self.starts;last=i in self.stop
   if start:prev=first=0
   opts=[]
   for x in [0,1]:
    if x and(prev or i in self.selfloops or(last and first)):continue
    p=0 if last else x;f=0 if last else(x if start else first)
    n=self.count(i+1,k-x,p,f)
    if n:opts.append((x,p,f,n))
   r=rng.randrange(sum(v[3]for v in opts))
   for x,p,f,n in opts:
    if r<n:break
    r-=n
   if x:out.append(self.order[i])
   k-=x;prev=p;first=f;i+=1
  # Canonical frame order, uniformly random cyclic starting name.
  z=rng.randrange(len(out));return out[z:]+out[:z]

def order(S):
 seen=set();out=[];cycles=[]
 for root in range(83):
  if root in seen:continue
  p=root;c=[]
  while p not in seen:seen.add(p);c.append(p);out.append(p);p=S[p]
  cycles.append(c)
 return out,cycles

def frame(base,cell,trial):
 B,F,N=map(int,cell);A=len(base['base']['read']);b=copy.deepcopy(base['ir']if F else base['base']);rng=random.Random(int(digest([877,'bank',trial,B,F])[:16],16));price=None
 if B and not F:
  dp=Bank(b['S'],A);price=math.log2(math.comb(83,A)/dp.total)if dp.total else None
  read=dp.draw(rng)
  if read is None:return dict(not_built=True,reason='no independent bank for fixed frame')
  b['read']=read
 elif not B and F:b['read']=rng.sample(range(83),A)
 if (B and not F)or(not B and F):
  extra=[p for p in range(83)if p not in b['read']];rng.shuffle(extra);b['regionF']=b['read']+extra[:41-A];b['regionN']=[p for p in range(83)if p not in b['regionF']]
 b['bank_price_fixed_S']=price;b['factor']=cell;return b
LIB=C.CDLL(str(G/'native879.dylib'));LIB.build877.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int]+[C.c_void_p]*4
LIB.encode879.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*6+[C.c_uint64]+[C.c_void_p]*3

def ints(v):return(C.c_int*len(v))(*v)
def build(b,seed,cell,route='W'):
 if b.get('not_built'):return b
 B,F,N=map(int,cell);R=set(b['read']);of,cycles=order(b['S']);P=[p for p in of if p in R and b['S'][p]in R];take=set(P)
 for p in of:
  if p in b['regionF']and len(take)<max(len(P),14):take.add(p)
 wf=[p for p in of if p in take];wn=[p for p in of if p in b['regionN']][:13];A=len(R)
 actions=(C.c_int*(83*A))();pairs=(C.c_int*(16*A))();cs=(C.c_int*(8*A))();attempts=(C.c_int*A)()
 fail=LIB.build877(ints(b['S']),ints(b['read']),A,ints(wf),len(wf),ints(wn),len(wn),seed,int(N and route=='W'),actions,pairs,cs,attempts)
 if fail:return dict(not_built=True,reason='100000 proposal cap',letter=fail-1,cell=cell,route=route,attempts=list(attempts)[:fail])
 z=copy.deepcopy(b);z.update(id=cell,kind='IRREG'if N else'K0',d=3,guard=True,spare=next(p for p in range(83)if p not in R),actions=[list(actions[83*a:83*(a+1)])for a in range(A)],tapes=[[[pairs[16*a+2*j],pairs[16*a+2*j+1]]for j in range(8)]for a in range(A)],core_attempts=list(attempts),route=route if N else'K0',naming=N,dial=dict(WF=wf,WN=wn,P=P,cycles=cycles,crosses=[list(cs[8*a:8*(a+1)])for a in range(A)]))
 return z

def encode(k,body):
 A=len(k['read']);out=(C.c_int*len(body))();ng=C.c_int();ns=C.c_int()
 status=LIB.encode879(ints(body),len(body),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),A,k['d'],k['window'],k.get('form',0),int(k['guard']),k['spare'],k.get('table_seed',0),out,C.byref(ng),C.byref(ns))
 assert status==0,('encode',status)
 return list(out),ng.value,ns.value

def audit(k):
 assert not k.get('not_built'),'NOT_BUILT';R=set(k['read']);B,F,N=map(int,k['factor']);o,cycles=order(k['S']);P={p for p in R if k['S'][p]in R}
 if F:assert k['S']==[(p+1)%83 for p in range(83)],'wrong frame'
 if B:assert not P,'wrong bank'
 assert R<=set(k['regionF'])and set(k['regionF']).isdisjoint(k['regionN'])
 W=set(k['dial']['WF']+k['dial']['WN']);assert P<=set(k['dial']['WF'])
 for a,(ps,U)in enumerate(zip(k['tapes'],k['actions'])):
  assert len(ps)==8;T=list(range(83))
  for x,y in ps:assert x!=y and x in W and y in W;T[x],T[y]=T[y],T[x]
  assert U==[k['S'][p]for p in T]
  assert not any(U[p]in R for p in R)if N and k['route']=='W'else not any(U[p]==k['read'][a]for p in R)
 return True

def keybatch(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);src=folder/'jobs.json';dst=folder/'bases.jsonl';write(src,jobs)
 with(folder/'node.log').open('w')as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys879.cjs'),str(src),str(dst)],stdout=log,stderr=subprocess.STDOUT,check=True)
 return list(lines(dst))

def prices():
 from fractions import Fraction
 out={}
 for A in [27,30]:
  p=Fraction(math.factorial(83-A)**2,math.factorial(83)*math.factorial(83-2*A));c=Fraction(83*math.comb(83-A,A),(83-A)*math.comb(83,A))
  out[str(A)]=dict(uniform_S_no_bank_edge=dict(numerator=str(p.numerator),denominator=str(p.denominator),bits=-math.log2(p)),single83_cycle=dict(probability='1/83',bits=math.log2(83)),no_bank_edge_given_single83=dict(numerator=str(c.numerator),denominator=str(c.denominator),bits=-math.log2(c)),joint_cycle_and_no_bank_edge_bits=math.log2(83)-math.log2(c))
 return out

def tape(base,F,route):
 c='1'+str(F)+('1'if route=='W'else'0')
 k=build(frame(base,c,base['trial']),base['seed'],c,'W')
 if k.get('not_built'):return k
 k['tape_route']=route;k['tape_hash']=digest([k['S'],k['read'],k['actions'],k['tapes']]);return k

def configure(k,delay,window,form=0):
 k=copy.deepcopy(k);k.update(d=delay,window=window,form=form,naming=int(window>0 or form>0),table_seed=int(digest([879,'table',k['tape_hash']])[:16],16));return k
