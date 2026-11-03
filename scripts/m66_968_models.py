"""Frozen 33.388-bit blocked-naming / four-symbol-action-word machines."""
from m66_968_common import *
from functools import lru_cache
IDS=['CL','PR','GC','JO','ST','HR','BS','RI']
BANK=list(range(0,81,3));OTHER=[i for i in range(83)if i not in BANK]
def tokens(m,s):return[ABC.index(c)+1 for c in s]
def alphabet(m):return ABC
def rate(*args):return 1
def drawkey(seed,dom=DOM):
 rng=random.Random(seed);return[rng.randrange(n)for n in dom]
def deck(k):
 return [base+(p-base+k[g])%n for p in range(83) for g,base,n in [(0,0,28),(1,28,28),(2,56,27)]if base<=p<base+n]
def rankperm(m,n,a,w):
 v=list(range(n));z=a+3*w
 if m=='CL':
  # Ragged five-column sorted rows, then advance in that route.
  route=sorted(v,key=lambda r:((r+z)%5,(r+2*w+a//3)%n))
  return[route[(route.index(r)+1+a%3)%n]for r in v]
 if m=='PR':
  lo=(a+w)%(n-2);hi=lo+2+(a+2*w)%(n-lo-1)
  q=v[:lo]+v[lo:hi][::-1]+v[hi:];cut=1+(2*a+w)%(n-1)
  return q[cut:]+q[:cut]
 if m=='GC':
  route=sorted(v,key=lambda r:(((r+z)%n)^(((r+z)%n)>>1)))
  return[route[(route.index(r)+1+w%5)%n]for r in v]
 if m=='JO':
  pool=v[:];route=[];i=0
  while pool:i=(i+1+(a+w)%11)%len(pool);route.append(pool.pop(i))
  return[route[(route.index(r)+1+(2*a+w)%7)%n]for r in v]
 if m=='ST':
  route=sorted(v,key=lambda r:((r*(1+a%5)+w)%7,(r+a+w)%n))
  return[route[(route.index(r)+1+(a+2*w)%5)%n]for r in v]
 if m=='HR':
  cut=1+(a+w)%(n-1);q=v[:cut][::-1]+v[cut:][::-1];h=1+(a+2*w)%(n-1)
  q[:h]=q[:h][::-1];return q
 if m=='BS':
  q=v[:]
  for turn in range(2+w%3):
   for i in range((a+w+turn)%2,n-1,2):q[i],q[i+1]=q[i+1],q[i]
  cut=(2*a+w)%n;return q[cut:]+q[:cut]
 if m=='RI':
  q=v[:]
  for turn in range(1+w%3):
   cut=1+(a+w+turn)%(n-1);left,right=q[:cut],q[cut:];q=[]
   for i in range(max(len(left),len(right))):
    if i<len(right):q.append(right[i])
    if i<len(left):q.append(left[i])
  return q
 raise ValueError(m)
@lru_cache(None)
def action(m,a,w):
 T=list(range(83))
 for group in [BANK,OTHER]:
  perm=rankperm(m,len(group),a,w);assert sorted(perm)==list(range(len(group)))
  for i,s in enumerate(group):T[s]=group[perm[i]]
 return[T[(i+1)%83]for i in range(83)]
@lru_cache(None)
def move(m,a,w):
 P=action(m,a,w);iv=[0]*83
 for i,p in enumerate(P):iv[p]=i
 return iv

def encode(m,k,pt):
 out=[]
 for text in pt:
  d=deck(k);row=[]
  for c in text:
   a=ABC.index(c);row.append(d[3*a]);P=action(m,a,k[3+a%4]);d=[d[p]for p in P]
  out.append(row)
 return out

def decode(m,k,ct):
 out=[]
 for row in ct:
  pos={y:i for i,y in enumerate(deck(k))};text=''
  for y in row:
   p=pos[y]
   if p%3 or p>78:return None
   a=p//3;text+=ABC[a];P=move(m,a,k[3+a%4]);pos={y:P[p]for y,p in pos.items()}
  out.append(text)
 return out

def physical_encrypt(m,k,pt):
 # Face trajectories: independent direction and direct placement, no deck pulls.
 out=[]
 for text in pt:
  site_to_label={p:base+(p-base+k[g])%n for g,base,n in [(0,0,28),(1,28,28),(2,56,27)]for p in range(base,base+n)};row=[]
  for c in text:
   a=ord(c)-97 if c!=' 'else 26;row.append(site_to_label[3*a]);fwd=action(m,a,k[3+a%4]);new={}
   for destination,source in enumerate(fwd):new[destination]=site_to_label[source]
   site_to_label=new
  out.append(row)
 return out
