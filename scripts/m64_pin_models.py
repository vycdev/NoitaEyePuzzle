"""Eight literal finite cycle-walk geometries. No data-dependent chart or crib."""
from m64_pin_common import *
from m64_pin_basemodels import permutation as g1chart
IDS=['P27','P30','P41','PS','GA','GB','LI','BW']
def alphabet(m):return ABC
def gs(m):return range(625 if m=='BW'else 125)
def domain(m):return 6806*len(gs(m))
def tokens(m,s):return[ABC.index(c)+1 for c in s]
def untokens(m,z):return ''.join(ABC[x-1]for x in z)if all(1<=x<=27 for x in z)else None
def permutation(m,g):
 if m in('LI','BW'):return g1chart('G1',g//5 if m=='BW'else g)
 if m.startswith('P'):
  lengths={'P27':[27,27,29],'P30':[30,30,23],'P41':[41,42],'PS':[5]*16+[3]}[m];a,b,c=g//25,g//5%5,g%5;out=[];o=0
  for j,n in enumerate(lengths):
   shift=([a,b,c][j]if m in('P27','P30')else g//5 if j==0 else g%5)if m!='PS'else(a+b*j+c*j*j)%n
   out.extend(o+(k+shift)%n for k in range(n));o+=n
  return out
 def step(x):
  a,b,c=x//25,x//5%5,x%5;u,v,w=g//25,g//5%5,g%5
  if m=='GA':a=(a+b+u)%5;b=(b+c+v)%5;c=(c+a+w)%5
  else:c=(c+a+w)%5;b=(b+c+v)%5;a=(a+b+u)%5;a,b,c=b,c,a
  return 25*a+5*b+c
 out=[]
 for x in range(83):
  y=step(x)
  while y>=83:y=step(y)
  out.append(y)
 assert sorted(out)==list(range(83));return out
def rate(m,g,b,t):return 1+(g%5+b)%5 if m=='BW'and t>=24 else 1
def increment(m,z):return z*z%83 if m=='LI'else z
def encode(m,key,pt):
 mult,q,g=key;p=permutation(m,g);out=[]
 for b,s in enumerate(pt):
  x=0;row=[]
  for t,z in enumerate(tokens(m,s)):
   x=(x+rate(m,g,b,t)*increment(m,z))%83;row.append(p[(mult*x+q)%83])
  out.append(row)
 return out
def decode(m,key,ct):
 mult,q,g=key;p=permutation(m,g);iv=[p.index(y)for y in range(83)];mi=pow(mult,-1,83);legal={increment(m,z):z for z in range(1,28)};out=[]
 for b,row in enumerate(ct):
  previous=0;zs=[]
  for t,y in enumerate(row):
   x=(iv[y]-q)*mi%83;d=(x-previous)*pow(rate(m,g,b,t),-1,83)%83;previous=x
   if d not in legal:return None
   zs.append(legal[d])
  out.append(untokens(m,zs))
 return out
def drawkey(m,seed):
 rng=random.Random(seed);return[rng.randrange(1,83),rng.randrange(83),rng.choice(list(gs(m)))]
