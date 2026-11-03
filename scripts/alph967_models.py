"""Alphabet-parameterized copies of the cheap M63/M956 mechanisms.

Only alphabet size/order and token marker offsets depend on alphabet. Physical
83-face charts, paid keys, reset law and body gears remain historical formulas.
"""
from alph967_common import *
DIG=['th','he','in','er','an','re','on','at']
def gs(m):return range(1,83)if m in('D1','D2')else range(625)if m=='BW'else range(125)if m in('G1','GA','GB','LI','P27','P30','P41','PS')else range(25)if m=='G2'else range(1)
def domain(m):return 6806*len(gs(m))
@functools.lru_cache(None)
def permutation(m,g):
 if m in('V1','V2','R1','DG','PN','D1','D2'):return tuple(range(83))
 if m.startswith('P'):
  ns={'P27':[27,27,29],'P30':[30,30,23],'P41':[41,42],'PS':[5]*16+[3]}[m];out=[];o=0;a,b,c=g//25,g//5%5,g%5
  for j,n in enumerate(ns):
   shift=([a,b,c][j]if m in('P27','P30')else g//5 if j==0 else g%5)if m!='PS'else(a+b*j+c*j*j)%n
   out.extend(o+(k+shift)%n for k in range(n));o+=n
  return tuple(out)
 def step(x):
  a,b,c=x//25,x//5%5,x%5;u,v,w=g//25,g//5%5,g%5
  if m in('G1','LI','BW'):a,b,c=(a+(g//5 if m=='BW'else g)//25)%5,(b+(g//5 if m=='BW'else g)//5%5)%5,(c+(g//5 if m=='BW'else g)%5)%5
  elif m=='G2':
   for k in[g//5,g%5]:a,b,c=b,c,(a+b*c+k)%5
  elif m=='GA':a=(a+b+u)%5;b=(b+c+v)%5;c=(c+a+w)%5
  elif m=='GB':c=(c+a+w)%5;b=(b+c+v)%5;a=(a+b+u)%5;a,b,c=b,c,a
  else:raise ValueError(m)
  return 25*a+5*b+c
 out=[]
 for x in range(83):
  y=step(x)
  while y>=83:y=step(y)
  out.append(y)
 assert sorted(out)==list(range(83));return tuple(out)
def tokens(m,s,alpha):
 abc=ALPH[alpha];A=len(abc);out=[];i=0;word=0
 while i<len(s):
  c=s[i];a=abc.index(c)
  if m=='R1'and c.isalpha()and i+1<len(s)and s[i+1]==c:out.append(A+1+a);i+=2;continue
  if m=='DG'and s[i:i+2]in DIG:out.append(A+1+DIG.index(s[i:i+2]));i+=2;continue
  out.append(a+1)
  if m=='V1'and c in'aeiou':out.append(A+1+'aeiou'.index(c))
  if m=='V2'and c==' ':out.append(A+1+word%3)
  word=0 if c==' 'else word+1;i+=1
 return out
def untokens(m,zs,alpha,complete=True):
 abc=ALPH[alpha];A=len(abc);s='';i=0;word=0
 while i<len(zs):
  z=zs[i]
  if m=='R1'and A+1<=z<=2*A and abc[z-A-1].isalpha():s+=abc[z-A-1]*2;i+=1;continue
  if m=='DG'and A+1<=z<=A+8:s+=DIG[z-A-1];i+=1;continue
  if not 1<=z<=A:return None
  c=abc[z-1];s+=c;i+=1
  wanted=A+1+'aeiou'.index(c)if m=='V1'and c in'aeiou'else A+1+word%3 if m=='V2'and c==' 'else None
  if wanted is not None:
   if i==len(zs):return None if complete else s
   if zs[i]!=wanted:return None
   i+=1
  word=0 if c==' 'else word+1
 return s if not complete or tokens(m,s,alpha)==list(zs)else None
def rate(m,g,b,t):
 if t<24:return 1
 if m in('D1','D2'):return pow(g,b*(b+1)//2 if m=='D1'else(b+1)**2,83)
 if m=='BW':return 1+(g%5+b)%5
 return 1
def drawkey(m,seed):
 r=random.Random(seed);return[r.randrange(1,83),r.randrange(83),r.choice(list(gs(m)))]
def encode(m,key,pt,alpha):
 mult,q,g=key;P=permutation(m,g);out=[]
 for b,s in enumerate(pt):
  x=0;row=[]
  for t,z in enumerate(tokens(m,s,alpha)):
   x=(x+rate(m,g,b,t)*(z*z%83 if m=='LI'else z))%83;row.append(P[(mult*x+q)%83])
  out.append(row)
 return out
def decode(m,key,ct,alpha):
 mult,q,g=key;P=permutation(m,g);I=[P.index(y)for y in range(83)];mi=pow(mult,-1,83);out=[]
 allowed={z*z%83:z for z in range(1,len(ALPH[alpha])+1)}
 for b,row in enumerate(ct):
  prev=0;zs=[]
  for t,y in enumerate(row):
   x=(I[y]-q)*mi%83;z=(x-prev)*pow(rate(m,g,b,t),-1,83)%83;prev=x
   if m=='LI':
    if z not in allowed:return None
    z=allowed[z]
   zs.append(z)
  s=untokens(m,zs,alpha)
  if s is None:return None
  out.append(s)
 return out
