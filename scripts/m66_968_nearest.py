"""Marathon64 literal keyword machines; synthetic/target-agnostic."""
from m66_968_common import *
from functools import lru_cache
IDS=['AL','BE','TR','WH','HE','EN','JE','VI','PF','BR','M94','REG','OUT','WD','SC','PAIR']
SURV=IDS[:10]
BANK=list(range(0,81,3));OTHER=[i for i in range(83)if i not in BANK]
def order(u,v):return list(dict.fromkeys([u,v]+list(range(27))))
def deck(u,v):
 rank={a:i for i,a in enumerate(order(u,v))}
 return sorted(range(83),key=lambda a:(rank[a%27],a//27))
def domain(m):return 27*27*3*83
def drawkey(m,seed):
 r=random.Random(seed);return[r.randrange(27),r.randrange(27),r.randrange(3),r.randrange(83)]
def alphabet(m):return ABC
def tokens(m,s):return[ABC.index(c)+1 for c in s]
def rankmove(m,d,r,k,n):
 """P within reader or nonreader group. Every coordinate formula is bijective."""
 if m=='AL':
  w=3 if n==27 else 8;row,col=divmod(k,w)
  if row==(r+d)%(n//w):col=(col+1+d)%w
  return row*w+col
 if m=='BE':
  w=9 if n==27 else 8;row,col=divmod(k,w)
  return row*w+(r+2*d+row-col)%w
 if m=='TR':
  ell=3*(1+r%9)if n==27 else 7*(1+r%8)
  return (k+1+d)%ell if k<ell else k
 if m=='WH':
  j=(k+1+r//3+d)%n;a=(3*r+d)%n;b=(a+1+r%3)%n
  return b if j==a else a if j==b else j
 if m=='HE':
  if n==27:
   xyz=[k//9,k//3%3,k%3];axis=r%3;xyz[axis]=(xyz[axis]+1+(r//3)%2)%3;other=(axis+1)%3;xyz[other]=(xyz[other]+xyz[axis]+d)%3
   return 9*xyz[0]+3*xyz[1]+xyz[2]
  a,b=divmod(k,8);a=(a+b+r+d)%7;b=(b+a+r//3)%8;return 8*a+b
 if m=='EN':
  # Conjugated fixed reflector; keyed irregular rotor is cubic rank ordering.
  p=sorted(range(n),key=lambda x:((x*x*x+7*x+11*d)%97,x));shift=(r+d)%n;j=p[(k+shift)%n];j=n-1-j
  return (p.index(j)-shift)%n
 if m=='JE':
  w=3 if n==27 else 8;row,col=divmod(k,w);col=(col+1+(r+row+d)%(w-1))%w
  row=(row+1+(r//3+d)%(n//w-1))%(n//w)
  return row*w+col
 if m=='VI':
  if n==27:
   a,b,c=k//9,k//3%3,k%3
   for _ in range(2):a,b,c=b,c,(a+b+c+r+d)%3
   return 9*a+3*b+c
  a,b=divmod(k,8);a=(a+b+r+d)%7;b=(b+2*a+r//3+d)%8;return a*8+b
 if m=='PF':
  w=9 if n==27 else 8;h=n//w;ar,ac=divmod(r%n,w);br=(ar+1+d)%h;bc=(ac+1+d)%w;row,col=divmod(k,w)
  if row in(ar,br)and col in(ac,bc):row=br if row==ar else ar;col=bc if col==ac else ac
  return row*w+col
 if m=='BR':
  # A row shift and a column shift fail to commute at their intersection.
  w=9 if n==27 else 8;h=n//w;row,col=divmod(k,w);rr=(r+d)%h;cc=(r//3+d)%w
  if row==rr:col=(col+1)%w
  if col==cc:row=(row+1)%h
  if row==rr:col=(col-1)%w
  if col==cc:row=(row-1)%h
  return row*w+col
 raise ValueError(m)
@lru_cache(None)
def action(m,d,r):
 p=list(range(83))
 for group in [BANK,OTHER]:
  for k,site in enumerate(group):p[site]=group[rankmove(m,d,r,k,len(group))]
 return[p[(i+1)%83]for i in range(83)]
def encode(m,key,pt):
 u,v,d,q=key;D0=deck(u,v);A=order(u,v);out=[]
 for text in pt:
  D=D0[q:]+D0[:q];row=[];prev=0;pos=q
  if m=='PAIR':
   for j in range(0,len(text),2):
    pair=[A.index(ABC.index(c))for c in text[j:j+2]]
    if len(pair)==1:row.append(D[pair[0]]);continue
    a,b=pair;ar,ac=divmod(a,9);br,bc=divmod(b,9)
    if ar==br:ac=(ac+1+d)%9;bc=(bc+1+d)%9
    elif ac==bc:ar=(ar+1)%9;br=(br+1)%9
    else:ac,bc=bc,ac
    row.extend([D[9*ar+ac],D[9*br+bc]])
   out.append(row);continue
  for t,c in enumerate(text):
   r=A.index(ABC.index(c))
   if m in SURV:
    row.append(D[3*r]);P=action(m,d,r);D=[D[i]for i in P]
   elif m=='M94':row.append(D0[(3*r+q+(1+d)*(t//9))%83])
   elif m=='REG':row.append(D0[(3*r+q+(1+d)*t)%83])
   elif m=='OUT':
    y=D[3*r];row.append(y);z=1+(y+d)%82;D=D[z:]+D[:z]
   elif m=='WD':
    distance=(r-prev)%27 or 27;prev=r;pos=(pos+distance+distance//(2+d))%83;row.append(D0[pos])
   elif m=='SC':
    row.append(D[(r+d)%10]);
    if r>=8:row.append(D[(r//10+10+d)%83])
   else:raise ValueError(m)
  out.append(row)
 return out
def decode(m,key,ct):
 assert m in SURV+['WD']
 u,v,d,q=key;D0=deck(u,v);letters=order(u,v);out=[]
 for body in ct:
  if m=='WD':
   pos=q;prev=0;text=[];allowed={z+z//(2+d):z for z in range(1,28)}
   for y in body:
    x=D0.index(y);distance=allowed.get((x-pos)%83)
    if distance is None:return None
    prev=(prev+distance)%27;pos=x;text.append(ABC[letters[prev]])
   out.append(''.join(text));continue
  D=D0[q:]+D0[:q];text=[]
  for y in body:
   site=D.index(y)
   if site not in BANK:return None
   r=site//3;text.append(ABC[letters[r]]);P=action(m,d,r);D=[D[i]for i in P]
  out.append(''.join(text))
 return out

def rate(m,g,b,t):return 1
