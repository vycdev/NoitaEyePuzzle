"""Twelve finite paid-key machines in four minor families. No target inputs."""
from m65_common import *
from functools import lru_cache
IDS=['MV2','MV3','MVA','CP9','CS8','CT3','G41','G28','G17','SG6','SG24','SG12']
SURV=IDS
FAMILY={m:('multi-voice'if m.startswith('MV')else'single-83-cycle'if m in['CP9','CS8','CT3']else'small group'if m.startswith('SG')else'generic shuffle')for m in IDS}
def order(u,v):return list(dict.fromkeys([u,v]+list(range(27))))
def deck(u,v):
 rank={a:i for i,a in enumerate(order(u,v))}
 base=sorted(range(83),key=lambda a:(rank[a%27],a//27))
 return[pow(x,3,83)for x in base]
def domain(m):return 27*27*3*83
def drawkey(m,seed):
 r=random.Random(seed);return[r.randrange(27),r.randrange(27),r.randrange(3),r.randrange(83)]
def alphabet(m):return ABC
def tokens(m,s):return[ABC.index(c)+1 for c in s]
def rate(m,g,b,t):return 1
def voices(m):return 2 if m=='MV2'else 3 if m in['MV3','MVA']else 1
def nextvoice(m,h,a):
 if a==26:return 0
 if m=='MV2':return(h+1)%2
 if m=='MV3':return(h+a%3+1)%3
 if m=='MVA':return a%3
 return 0
def compose(a,b):return tuple(a[b[i]]for i in range(len(a)))
def parity(p):return sum(p[i]>p[j]for i in range(len(p))for j in range(i+1,len(p)))%2
def cycleperm(n,seq):
 p=list(range(n))
 for a,b in zip(seq,seq[1:]+seq[:1]):p[a]=b
 return tuple(p)
@lru_cache(None)
def groupdata(m):
 n=3 if m=='SG6'else 4;perms=list(itertools.permutations(range(n)));identity=tuple(range(n))
 if m=='SG6':
  perms=sorted(perms);bank=[6*j+i for j in range(13)for i in [i for i,p in enumerate(perms)if parity(p)==0][:2 if j<12 else 1]]+[78,81]
  gens=[cycleperm(3,[0,1]),cycleperm(3,[0,2])];maps=[]
  for g in gens:maps.append([6*j+perms.index(compose(g,p))for j in range(13)for p in perms]+[78+g[i]for i in range(3)]+[82,81])
  return tuple(bank),tuple(tuple(x)for x in maps)
 if m=='SG24':
  H=[identity,cycleperm(4,[0,1,2]),cycleperm(4,[0,2,1])]
  cosets=sorted(set(min(compose(p,h)for h in H)for p in perms));index={p:j for j,c in enumerate(cosets)for p in[compose(c,h)for h in H]}
  # The three perfect matchings carry S4's quotient action on three objects.
  match=[((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]
  def qm(g,i):return match.index(tuple(sorted(tuple(sorted((g[a],g[b])))for a,b in match[i])))
  gens=[cycleperm(4,list(pair))for pair in itertools.combinations(range(4),2)if qm(cycleperm(4,list(pair)),0)!=0]
  even=[i for i,p in enumerate(cosets)if parity(p)==0];bank=[8*j+i for j in range(10)for i in even[:3 if j<6 else 2]]+[80];maps=[]
  for g in gens:maps.append([8*j+index[compose(g,p)]for j in range(10)for p in cosets]+[80+qm(g,i)for i in range(3)])
  return tuple(bank),tuple(tuple(x)for x in maps)
 perms=[p for p in perms if parity(p)==0];V=[p for p in perms if compose(p,p)==identity];cosets=sorted(set(min(compose(p,h)for h in V)for p in perms));ix={p:j for j,c in enumerate(cosets)for p in[compose(c,h)for h in V]};bank=[12*j+i for j in range(6)for i,p in enumerate(perms)if p in V]+[72,76,80];gens=[cycleperm(4,[0,1,2]),cycleperm(4,[0,1,3])];maps=[]
 for g in gens:maps.append([12*j+perms.index(compose(g,p))for j in range(6)for p in perms]+[72+4*j+g[i]for j in range(2)for i in range(4)]+[80+ix[compose(g,p)]for p in cosets])
 return tuple(bank),tuple(tuple(x)for x in maps)
@lru_cache(None)
def chart(m):
 if m.startswith('SG'):return groupdata(m)[0],tuple(range(83))
 sizes={'G41':[41,42],'G28':[27,28,28],'G17':[13,17,23,30]}.get(m,[83]);s=list(range(83));bank=[];start=0
 # Choose reader positions in alternating cycle coordinates, spread over cycles.
 pools=[]
 for n in sizes:
  for k in range(n):s[start+k]=start+(k+1)%n
  pools.append([start+k for k in range(0,n-1,2)]);start+=n
 while len(bank)<27:
  for p in pools:
   if p and len(bank)<27:bank.append(p.pop(0))
 return tuple(bank),tuple(s)
@lru_cache(None)
def action(m,d,h,r):
 B,S=chart(m)
 if m.startswith('SG'):
  maps=groupdata(m)[1];return maps[(r+d)%len(maps)]
 O=[i for i in range(83)if i not in B];P=list(range(83))
 for group in [list(B),O]:
  n=len(group)
  def move(k):
   if m=='MV2':return(k+(r+1)*(h+1)+d)%n
   if m=='MV3':return(((-1 if h==1 else 1)*k)+(h+1)*(r+1)+d)%n
   if m=='MVA':
    a=(r+7*h+d)%n;b=(a+1+(r//3+h)%(n-1))%n
    return b if k==a else a if k==b else k
   if m=='CP9':return(k+1+(r+1)*(r+1+d))%9 if k<9 else k
   if m=='CS8':return k^1 if k<16 and((r+d)>>(k//2%5))&1 else k
   if m=='CT3':
    a=3*((r+d)%(n//3));return a+(k-a+1+r%2)%3 if a<=k<a+3 else k
   if m=='G41':
    z=2+(r+3*d)%(n-1);return(k+1)%z if k<z else k
   if m=='G28':
    a=(2*r+d)%n;b=(a+1+r//3)%n
    return b if k==a else a if k==b else k
   if m=='G17':return(-k+3*r+d)%n
   raise ValueError(m)
  for k,site in enumerate(group):P[site]=group[move(k)]
 return tuple(P[S[i]]for i in range(83))
def encode(m,key,pt):
 u,v,d,q=key;D0=deck(u,v);A=order(u,v);B,_=chart(m);out=[]
 for text in pt:
  D=D0[q:]+D0[:q];h=d%voices(m);row=[]
  for c in text:
   a=ABC.index(c);r=A.index(a);row.append(D[B[r]]);P=action(m,d,h,r);D=[D[i]for i in P];h=nextvoice(m,h,a)
  out.append(row)
 return out
def decode(m,key,ct):
 u,v,d,q=key;D0=deck(u,v);A=order(u,v);B,_=chart(m);out=[]
 for body in ct:
  D=D0[q:]+D0[:q];h=d%voices(m);row=[]
  for y in body:
   site=D.index(y)
   if site not in B:return None
   r=B.index(site);a=A[r];row.append(ABC[a]);P=action(m,d,h,r);D=[D[i]for i in P];h=nextvoice(m,h,a)
  out.append(''.join(row))
 return out
