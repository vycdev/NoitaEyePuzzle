"""Independent finite specification, written before historical CNF access."""
import itertools, math
from fractions import Fraction
NS=(6,7); AS=(2,3); KS=(1,2); DS=(1,3); LAWS=('R','I')
LENGTHS=(5,2); PREFIX=1; EPS=Fraction(3,25)
def cells():
 return [dict(n=n,a=a,k=k,d=d,law=l,lengths=list(LENGTHS),prefix=[PREFIX],f=n//2) for n,a,k,d,l in itertools.product(NS,AS,KS,DS,LAWS)]
def name(p):return f"{p['law']}{p['n']}A{p['a']}K{p['k']}D{p['d']}"
def banks(p):
 n,a=p['n'],p['a']
 if p['law']=='R':return [(tuple(range(0,n-1,2)),tuple(2*x for x in range(a)))]
 if p['k']%2:return []
 return [(b[s:]+b[:s],b[s:]+b[:s]) for b in itertools.combinations(range(n),a) if not any((x+1)%n in b for x in b) for s in range(a)]
def matchings(xs,j):
 if j==0:return [()]
 return [v for v in itertools.combinations(tuple(itertools.combinations(xs,2)),j) if len(set(sum(v,())))==2*j]
def options(p,b):
 n,k=p['n'],p['k'];jx=math.floor((len(b)//2)*k/(n//2)+.5) if p['law']=='R' else k//2
 out=[]
 for x in matchings(tuple(sorted(b)),jx):
  for y in matchings(tuple(t for t in range(n) if t not in b),k-jx):
   T=list(range(n))
   for u,v in x+y:T[u],T[v]=T[v],T[u]
   out.append(tuple((t+1)%n for t in T))
 return out

def support(p,text):
 return len(text)==2 and list(map(len,text))==list(p['lengths']) and all(type(x) is int and 0<=x<p['a'] for row in text for x in row) and text[0][0]==text[1][0] and text[0][1]!=text[1][1]
def likelihood(p,text):
 if not support(p,text):return Fraction(0)
 a=p['a'];q=Fraction(1,a*a*(a-1))
 for t in range(2,max(p['lengths'])):
  obs=[row[t] for row in text if t<len(row)]
  q*=sum((math.prod((1-EPS if v==base else EPS/(a-1)) for v in obs) for base in range(a)),Fraction(0))/a
 return q

def texts(p):
 for v in itertools.product(range(p['a']),repeat=sum(p['lengths'])):
  q=(v[:p['lengths'][0]],v[p['lengths'][0]:])
  if support(p,q):yield q

def counts(p):
 bs=banks(p);o=[len(options(p,b)) for b,r in bs];base=sum(v**p['a'] for v in o)
 return dict(cell=name(p),banks=len(bs),action_options=sorted(set(o)),base_keys=base,labelled_keys=base*math.factorial(p['n']),source_texts=p['a']**5*(p['a']-1),pairs=base*p['a']**5*(p['a']-1),status='DEFINED' if bs else 'NOT_DEFINED_ODD_I')
