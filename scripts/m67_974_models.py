"""Eight globally mixed word namings, the unchanged M66 CL letter actions."""
from m67_974_common import *
IDS=['KF','CT','JS','DW','RS','FY','DG','RF']
DESCRIPTIONS=['keyword-first triplet fill','stable keyword columnar route','keyword-numbered Josephus removal','alternating-end keyed weave','repeated stable residue sort','explicit keyword Fisher-Yates','diagonal two-pass column route','word-driven cut and riffle']
@functools.lru_cache(None)
def words():return (R/'WORDLIST.txt').read_text().splitlines()
def vals(word):return ['abcdefghijklmnopqrstuvwxyzäöå'.index(c)+1 for c in word]
def naming(m,word,n=83):
 v=vals(word);d=list(range(n));h=len(v)
 if m=='KF':
  front=list(dict.fromkeys((3*(a-1)+q)%n for a in v for q in range(3)))
  # A keyword-filled alphabet, then a complete ragged keyword column route.
  d=front+[x for x in d if x not in front];order=sorted(range(h),key=lambda c:(v[c],c));return[d[i]for c in order for i in range(c,n,h)]
 if m=='CT':return[x for c in sorted(range(h),key=lambda c:(v[c],c))for x in range(c,n,h)]
 if m=='JS':
  out=[];p=0;t=0
  while d:p=(p+v[t%h]-1)%len(d);out.append(d.pop(p));t+=1
  return out
 if m=='DW':
  out=[];p=0
  while d:
   a=v[len(out)%h];p=(p+a-1)%len(d)if len(out)%2==0 else(p-a)%len(d);out.append(d.pop(p))
  return out
 if m=='RS':
  for j,a in enumerate(v):d=sorted(d,key=lambda x:((x+a)% (3+a%11),(x+j*a)%n))
  return d
 if m=='FY':
  # No platform PRNG or hidden seed: fold all word symbols then explicit LCG.
  z=0
  for a in v:z=(z*31+a)&0xffffffff
  for i in range(n-1,0,-1):z=(1664525*z+1013904223)&0xffffffff;j=z%(i+1);d[i],d[j]=d[j],d[i]
  return d
 if m=='DG':
  for vv in [v,v[::-1]]:
   order=sorted(range(h),key=lambda c:(vv[c],c));d=[d[r*h+c]for c in order for r in range((n+h-1)//h)if r*h+c<n]
   d=d[sum(vv)%n:]+d[:sum(vv)%n]
  return d
 if m=='RF':
  for a in v:
   cut=1+(3*a)% (n-1);left,right=d[:cut],d[cut:];d=[]
   for i in range(max(len(left),len(right))):
    if i<len(right):d.append(right[i])
    if i<len(left):d.append(left[i])
  return d
 raise ValueError(m)
@functools.lru_cache(None)
def rankperm(n,a,w):
 z=a+3*w;route=sorted(range(n),key=lambda r:((r+z)%5,(r+2*w+a//3)%n));return[route[(route.index(r)+1+a%3)%n]for r in range(n)]
@functools.lru_cache(None)
def action(a,w,n=83,A=27):
 bank=list(range(0,3*A,3));other=[i for i in range(n)if i not in bank];T=list(range(n))
 for group in [bank,other]:
  p=rankperm(len(group),a,w)
  for i,s in enumerate(group):T[s]=group[p[i]]
 return[T[(i+1)%n]for i in range(n)]
@functools.lru_cache(None)
def move(a,w,n=83,A=27):
 P=action(a,w,n,A);iv=[0]*n
 for i,p in enumerate(P):iv[p]=i
 return iv
def drawkey(seed,W=None,A=27):
 rng=random.Random(seed);return[rng.randrange(len(words())if W is None else W)]+[rng.randrange(A)for _ in range(4)]
def encode(m,k,pt,wl=None,n=83,A=27):
 wl=words()if wl is None else wl;out=[]
 for text in pt:
  d=naming(m,wl[k[0]],n);row=[]
  for c in text:
   a=ABC.index(c)if isinstance(c,str)else c;row.append(d[3*a]);P=action(a,k[1+a%4],n,A);d=[d[p]for p in P]
  out.append(row)
 return out
def decode(m,k,ct,wl=None,n=83,A=27,text=True):
 wl=words()if wl is None else wl;out=[]
 for row in ct:
  pos={y:i for i,y in enumerate(naming(m,wl[k[0]],n))};plain=[]
  for y in row:
   p=pos[y]
   if p%3 or p>=3*A:return None
   a=p//3;plain.append(a);P=move(a,k[1+a%4],n,A);pos={y:P[p]for y,p in pos.items()}
  out.append(''.join(ABC[a]for a in plain)if text else plain)
 return out
def physical_encrypt(m,k,pt,wl=None,n=83,A=27):
 # Independently update card positions through each action's inverse.
 wl=words()if wl is None else wl;out=[]
 for body in pt:
  D=naming(m,wl[k[0]],n);pos=[D.index(y)for y in range(n)];row=[]
  for c in body:
   a=ABC.index(c)if isinstance(c,str)else c;p=3*a;row.append(pos.index(p));P=action(a,k[1+a%4],n,A)
   pos=[P.index(s)for s in pos]
  out.append(row)
 return out
