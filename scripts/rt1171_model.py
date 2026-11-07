"""Independent literal TC2 puzzle encrypter and certificate checker."""
from rt1171_common import *
def readers(n=83,a=27):return list(range(0,81,3)) if (n,a)==(83,27) else [n*x//a for x in range(a)]
def permutation(tape,n):
 p=list(range(n))
 for u,v in tape:p[u],p[v]=p[v],p[u]
 return p
def tape(p):
 q=list(p);s=[]
 for v in range(len(p)-1,0,-1):
  if q[v]!=v:
   u=q.index(v);assert u<v;s.append([u,v]);q[u],q[v]=q[v],q[u]
 assert q==list(range(len(p)));return s[::-1]
def legal_tape(s,x,n,a,disabled=False):
 if x==0 and s:return False
 if len(s) not in (0,2):return False
 if any(not 0<=u<v<n for u,v in s):return False
 if len(s)==2 and s[0][1]>=s[1][1]:return False
 p=permutation(s,n);r=readers(n,a)
 return disabled or all((p[j]+1)%n!=r[x] for j in r)
def encrypt(pt,tapes,q,n=83,a=27):
 inv=[q.index(j) for j in range(n)];r=readers(n,a);out=[]
 for row in pt:
  deck=inv[:];body=[]
  for x in row:
   body.append(deck[r[x]]);deck=deck[1:]+deck[:1]
   for u,v in tapes[x]:deck[u],deck[v]=deck[v],deck[u]
  out.append(body)
 return out
def decrypt(ct,tapes,q,n=83,a=27):
 inv=[q.index(j) for j in range(n)];r=readers(n,a);out=[]
 for row in ct:
  deck=inv[:];body=[]
  for g in row:
   pos=deck.index(g)
   if pos not in r:return None
   x=r.index(pos);body.append(x);deck=deck[1:]+deck[:1]
   for u,v in tapes[x]:deck[u],deck[v]=deck[v],deck[u]
  out.append(body)
 return out
def certify(req,k):
 n=req.get('n',83);a=req.get('a',27);t=k['tapes'];q=k['q']
 if len(t)!=a or sorted(q)!=list(range(n)) or any(not legal_tape(s,x,n,a,req.get('disabled',False))for x,s in enumerate(t)):return None
 pt=decrypt(req['ciphertext'],t,q,n,a)
 if pt is None or encrypt(pt,t,q,n,a)!=req['ciphertext']:return None
 for row,crib in zip(pt,req.get('crib',[[]for _ in pt])):
  if any(x>=0 and row[j]!=x for j,x in enumerate(crib)):return None
 if 'known_q' in req and req['known_q']!=q:return None
 if 'fixed_tapes'in req and any(t[int(x)]!=s for x,s in req['fixed_tapes'].items()):return None
 return pt

def actions(n,a,x,disabled=False):
 yield from ([[]] if legal_tape([],x,n,a,disabled) else [])
 if x==0:return
 for v in range(1,n):
  for z in range(v+1,n):
   for u in range(v):
    for w in range(z):
     s=[[u,v],[w,z]]
     if legal_tape(s,x,n,a,disabled):yield s
