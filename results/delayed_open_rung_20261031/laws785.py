"""Written-law reconstruction: no imports of plants, truth, or historical encoders."""
from common785 import *
from functools import lru_cache
@lru_cache(None)
def banks(n,a):
 return tuple(tuple(b[s:]+b[:s]) for b in itertools.combinations(range(n),a) if all((x+1)%n not in b for x in b) for s in range(a))
def match(xs,j,r):
 q=r.sample(list(xs),len(xs));return [[q[2*i],q[2*i+1]] for i in range(j)]
def draw(p,r,deck=False):
 n,a,k=p['n'],p['a'],p['k'];S=[(x+1)%n for x in range(n)]
 if p['law']=='R':
  X=list(range(0,n-1,2));Y=[x for x in range(n) if x not in X];B=X;read=[2*x for x in range(a)];jx=math.floor((len(X)//2)*k/(n//2)+.5);jy=k-jx
 else:
  if k%2:raise ValueError('IRREG k odd has no k/2 disjoint-pair law')
  total=n-a-1;cuts=sorted(r.sample(range(total),a-1));marks=[-1]+cuts+[total];gaps=[2+marks[i]-marks[i-1]-1 for i in range(1,len(marks))];at=r.randrange(n);B=[]
  for gap in gaps:B.append(at);at=(at+gap)%n
  read=B.copy();X=B;Y=[x for x in range(n) if x not in B];jx=jy=k//2
 ps=[match(X,jx,r)+match(Y,jy,r) for _ in range(a)];actions=[]
 for pairs in ps:
  T=list(range(n))
  for x,y in pairs:T[x],T[y]=T[y],T[x]
  actions.append([S[x] for x in T])
 return dict(n=n,a=a,k=k,d=p['d'],law=p['law'],S=S,read=read,B=B,actions=actions,pairs=ps,deck=r.sample(range(n),n) if deck else list(range(n)))
def legal(key,p):
 try:
  n,a,k=p['n'],p['a'],p['k'];B=key['B'];R=key['read'];sites=list(range(n));S=[(x+1)%n for x in sites]
  if (key['n'],key['a'],key['k'],key['d'],key['law'])!=(n,a,k,p['d'],p['law']):return False
  if sorted(key['deck'])!=sites or key['S']!=S:return False
  if p['law']=='R':
   if B!=list(range(0,n-1,2)) or R!=[2*x for x in range(a)]:return False
   jx=math.floor((len(B)//2)*k/(n//2)+.5)
  else:
   if k%2 or len(R)!=a or len(set(R))!=a or any((x+1)%n in R for x in R) or B!=R:return False
   if sum((R[(i+1)%a]-R[i])%n for i in range(a))!=n:return False
   jx=k//2
  if len(key['actions'])!=a or len(key['pairs'])!=a:return False
  for ps,U in zip(key['pairs'],key['actions']):
   if len(ps)!=k or len(set(flatten(ps)))!=2*k:return False
   if sum(x in B for x,y in ps)!=jx:return False
   T=sites.copy()
   for x,y in ps:
    if x==y or ((x in B)!=(y in B)):return False
    T[x],T[y]=T[y],T[x]
   if [S[x] for x in T]!=U:return False
  return True
 except (KeyError,ValueError,IndexError):return False
def encode(key,text,states=False):
 out=[];last=[]
 for body in text:
  Dd=key['deck'].copy();q=[-1]*key['d'];row=[]
  for a in body:
   shift=sum(x+1 for x in q if x>=0);site=key['B'][(a+shift)%len(key['B'])] if key['law']=='R' else key['read'][(a+shift)%key['a']]
   row.append(Dd[site]);old=q[0] if q else a;U=key['S'] if old<0 else key['actions'][old];Dd=[Dd[x] for x in U]
   if q:q=q[1:]+[a]
  out.append(row);last.append(dict(deck=Dd,q=q))
 return (out,last) if states else out
def positions(key,text,decode=False):
 # Independent push-location routine; output/update order expressed without gather.
 inverses=[]
 for U in [key['S']]+key['actions']:
  inverses.append([U.index(x) for x in range(key['n'])])
 result=[]
 for body in text:
  loc=[key['deck'].index(x) for x in range(key['n'])];hist=[];out=[]
  for value in body:
   window=hist[-key['d']:] if key['d'] else [];offset=sum(1+x for x in window)
   choices=[key['B'][(j+offset)%len(key['B'])] if key['law']=='R' else key['read'][(j+offset)%key['a']] for j in range(key['a'])]
   if decode:
    if loc[value] not in choices:return None
    j=choices.index(loc[value]);out.append(j)
   else:
    j=value;out.append(loc.index(choices[j]))
   lag=len(hist)-key['d'];commit=(hist[lag] if lag>=0 else -1) if key['d'] else j
   inv=inverses[commit+1];loc=[inv[x] for x in loc];hist.append(j)
  result.append(out)
 return result
def reachable_q(a,d):return [tuple([-1]*(d-l)+list(w)) for l in range(d+1) for w in itertools.product(range(a),repeat=l)]
def zero_double(p):
 # All legal action maps and S take the whole independent read bank B into S(B), disjoint B.
 # Queue changes only which site in B is read. True even during blanks and d=0.
 return p['law'] in ['R','I']
