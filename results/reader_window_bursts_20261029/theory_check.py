"""New finite checks; no predecessor outputs or Eye inputs are imported."""
from common import *
from collections import Counter,defaultdict
from itertools import permutations,product
from fractions import Fraction

def inv(d): return tuple(d.index(v) for v in range(len(d)))
def reader(h,a,A,w): return a if w==1 else (sum(h)-a)%A
def pull(st,a,b,A,w,us,guard=True):
 out=[];new=[]
 for deck,h,last,v in ((st[0],st[2],st[4],a),(st[1],st[3],st[5],b)):
  q=reader(h,v,A,w);where=A if guard and deck[q]==last else q
  out.append(deck[where]);new.append(tuple(deck[p] for p in us[v]))
 hs=[(h+(v,))[-(w-1):] if w>1 else () for h,v in ((st[2],a),(st[3],b))]
 return (*new,*hs,*out),out[0]==out[1]
def loc(st,a,b,A,w,us,guard=True):
 out=[];new=[];hs=[]
 for L,h,last,v in ((st[0],st[2],st[4],a),(st[1],st[3],st[5],b)):
  q=reader(h,v,A,w)
  if guard and last>=0 and L[last]==q:q=A
  out.append(L.index(q));iu=inv(us[v]);new.append(tuple(iu[p] for p in L));hs.append((h+(v,))[-(w-1):] if w>1 else ())
 return (*new,*hs,*out),out[0]==out[1]
def pred(st,a,b,A,w,guard=True):
 d,e,hl,hr,ll,rr=st;I=inv(d);delta=tuple(I[v] for v in e);ql=reader(hl,a,A,w);qr=reader(hr,b,A,w)
 vl=I[ll] if ll>=0 else -1;vr=I[rr] if rr>=0 else -1
 l=A if guard and ql==vl else ql;j=delta[A] if guard and delta[qr]==vr else delta[qr]
 return l==j

def fixture(step):
 n=6;A=2;w=4;d=tuple(range(n));h=(0,)*3;states={(d,d,h,h,-1,-1):1};us=[]
 for x,y in ((3,4),(4,5)):
  p=list(d);p[x],p[y]=p[y],p[x];us.append(tuple(p))
 mask=[1]*24+[0]*4+[1]*4+[0]*4+[1]*13;peak=1
 for t,z in enumerate(mask,1):
  nxt=defaultdict(int)
  for s,m in states.items():
   for a in range(2):
    b=1-a if t in (25,33) else a;ns,e=step(s,a,b,A,w,us)
    if e==bool(z):nxt[ns]+=m
  states=nxt;peak=max(peak,len(states))
 return {'numerator':sum(states.values()),'denominator':2**49,'probability':sum(states.values())/2**49,'nonidentity_numerator':sum(v for s,v in states.items() if s[0]!=s[1]),'peak_states':peak}

def main():
 clock('0 before finite checks');counts=Counter();created=erased=0
 for n in (5,6,7):
  for A in (2,3,4):
   for delta in permutations(range(n)):
    for q,r,vl,vr in product(range(A),range(A),(-1,0,n-1),(-1,0,n-1)):
     d=list(range(n));e=list(delta)
     if d[q]==vl:d[q],d[A]=d[A],d[q]
     if e[r]==vr:e[r],e[A]=e[A],e[r]
     want=(A if q==vl else q)==(delta[A] if delta[r]==vr else delta[r])
     assert (d[q]==e[r])==want
     raw=q==delta[r];created+=want and not raw;erased+=raw and not want;counts['guard_predicates']+=1
 # Fully enumerate all A^5 words for each size/reader, with two substitutions,
 # including overlapping windows and independently represented inverse paths.
 for n,A,w in product((5,6,7),(2,3,4),(1,3,4)):
  us=[]
  for a in range(A):
   u=list(range(n));u[a],u[A]=u[A],u[a];u=u[1:]+u[:1];us.append(tuple(u))
  for word in product(range(A),repeat=5):
   d=tuple(range(n));h=(0,)*(w-1);s=(d,d,h,h,-1,-1);L=s;ds=[]
   for t,a in enumerate(word):
    b=(a+1)%A if t in (1,3) else a;want=pred(s,a,b,A,w);s,e=pull(s,a,b,A,w,us);L,f=loc(L,a,b,A,w,us)
    assert e==f==want and (inv(s[0]),inv(s[1]),*s[2:])==L
    counts['enumerated_ticks']+=1
    # Exact modular superposition of edit effects.
    ds.append((b-a)%A);rho=ds[t] if w==1 else (-ds[t]+sum(ds[max(0,t-w+1):t]))%A
    # reader difference computed from pre-tick histories by source slices.
    prevl=word[max(0,t-w+1):t] if w>1 else ()
    prevr=tuple((v+1)%A if j in (1,3) else v for j,v in enumerate(word[:t]))[-(w-1):] if w>1 else ()
    assert (reader(prevr,b,A,w)-reader(prevl,a,A,w))%A==rho
   counts['enumerated_words']+=1
 # Support update/bound for every pair of the finite legal permutations,
 # deterministic small action bank and three distinct edits.
 for n,A,w in product((5,6,7),(2,3,4),(1,3,4)):
  us=[]
  for a in range(A):
   u=list(range(n));u[a],u[-1]=u[-1],u[a];us.append(tuple(u))
  d=tuple(range(n));h=(0,)*(w-1);s=(d,d,h,h,-1,-1)
  for t in range(30):
   a=t%A;b=(a+1)%A if t in (3,4,12) else a
   D,E,*_=s;delta=tuple(inv(D)[v] for v in E);Q=tuple(E[inv(D)[v]] for v in range(n));size=sum(i!=v for i,v in enumerate(delta))
   ns,e=pull(s,a,b,A,w,us);ND,NE,*_=ns;Q2=tuple(NE[inv(ND)[v]] for v in range(n))
   newdelta=tuple(inv(ND)[v] for v in NE)
   formula=tuple(inv(us[a])[delta[us[b][p]]] for p in range(n));assert formula==newdelta
   if a==b:assert Q2==Q and sum(i!=v for i,v in enumerate(newdelta))==size
   else:assert sum(i!=v for i,v in enumerate(newdelta))<=min(n,size+4)
   s=ns;counts['support_update_ticks']+=1
 x=fixture(pull);y=fixture(loc);assert x==y
 assert x['numerator']==916259635200 and x['denominator']==562949953421312 and x['nonidentity_numerator']==458129817600
 save('THEORY_CHECKS.json',{'status':'PASS','mismatches':0,'counts':dict(counts),'guard_created':created,'guard_erased':erased,'fixture':x,'finite_scope':'N5–N7, A2–A4, LF4/LF3/K0; exhaustive five-letter words with two edits; full relative permutations and declared previous-face boundary set; binary full49 DP in two representations'})
 clock('0 theory checkpoint');print(json.dumps(x))
if __name__=='__main__':main()
