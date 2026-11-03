"""Literal finite models. Key is (m,q,g); no fitted tables or cribs."""
from m63r955_common import *
IDS=['V1','V2','R1','DG','PN','CB','D1','D2','G1','G2']
RANK=['D1','G1','V1','G2','D2','V2','DG','PN','R1','CB']
DIG=['th','he','in','er','an','re','on','at']
def alphabet(m):return ABC+'.,?'if m=='PN'else ABC
def gs(m):return range(1,83)if m in('D1','D2')else range(125)if m=='G1'else range(25)if m=='G2'else range(1)
def domain(m):return 82*83*len(gs(m))
def permutation(m,g):
 def f(v):
  a,b,c=v//25,(v//5)%5,v%5
  if m=='G1':a,b,c=(a+g//25)%5,(b+(g//5)%5)%5,(c+g%5)%5
  else:
   for k in [g//5,g%5]:a,b,c=b,c,(a+b*c+k)%5
  return 25*a+5*b+c
 if m not in('G1','G2'):return list(range(83))
 out=[]
 for x in range(83):
  y=f(x)
  while y>=83:y=f(y)
  out.append(y)
 assert sorted(out)==list(range(83));return out
def tokens(m,s):
 abc=alphabet(m);out=[];i=0;word=0
 while i<len(s):
  a=abc.index(s[i]);c=s[i]
  if m=='R1'and a<26 and i+1<len(s)and s[i+1]==c:out.append(28+a);i+=2;continue
  if m=='DG'and s[i:i+2]in DIG:out.append(28+DIG.index(s[i:i+2]));i+=2;continue
  out.append(a+1)
  if m=='V1'and c in'aeiou':out.append(28+'aeiou'.index(c))
  if m=='V2':
   if c==' ':out.append(28+word%3);word=0
   else:word+=1
  i+=1
 return out
def untokens(m,seq,complete=True):
 abc=alphabet(m);out='';i=0;word=0
 while i<len(seq):
  z=seq[i]
  if m=='R1'and 28<=z<=53:out+=abc[z-28]*2;i+=1;continue
  if m=='DG'and 28<=z<=35:out+=DIG[z-28];i+=1;continue
  if not 1<=z<=len(abc):return None
  c=abc[z-1];out+=c;i+=1
  wanted=28+'aeiou'.index(c)if m=='V1'and c in'aeiou'else 28+word%3 if m=='V2'and c==' 'else None
  if wanted is not None:
   if i==len(seq):return None if complete else out
   if seq[i]!=wanted:return None
   i+=1
  word=0 if c==' 'else word+1
 if complete and tokens(m,out)!=list(seq):return None
 return out
def rate(m,g,b,t):
 if t<24 or m not in('D1','D2'):return 1
 return pow(g,b*(b+1)//2 if m=='D1'else(b+1)**2,83)
def encode(m,key,pt):
 mult,q,g=key;P=permutation(m,g);out=[];carry=0
 for b,s in enumerate(pt):
  x=carry if m=='CB'else 0;row=[]
  for t,z in enumerate(tokens(m,s)):
   x=(x+rate(m,g,b,t)*z)%83;row.append(P[(mult*x+q)%83])
  carry=x;out.append(row)
 return out
def decode(m,key,ct):
 mult,q,g=key;P=permutation(m,g);I=[P.index(y)for y in range(83)];mi=pow(mult,-1,83);out=[];carry=0
 for b,row in enumerate(ct):
  prev=carry if m=='CB'else 0;zs=[]
  for t,y in enumerate(row):
   x=((I[y]-q)*mi)%83;zs.append((x-prev)*pow(rate(m,g,b,t),-1,83)%83);prev=x
  s=untokens(m,zs)
  if s is None:return None
  carry=prev;out.append(s)
 return out
def drawkey(m,seed):
 r=random.Random(seed);return[r.randrange(1,83),r.randrange(83),r.choice(list(gs(m)))]
