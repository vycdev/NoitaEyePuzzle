"""Alphabet-parametric four M62 cumulative keyword-deck rules."""
from alph969_common import *
import numpy as np
@functools.lru_cache(None)
def deck(m,A,u,v):
 order=list(dict.fromkeys([u,v]+list(range(A))));rank={a:i for i,a in enumerate(order)};d=sorted(range(83),key=lambda a:(rank[a%A],a//A))
 if m=='K2':d=d[::2]+d[1::2][::-1]
 elif m=='R1':d=d[::3]+d[1::3][::-1]+d[2::3]
 elif m=='R2':d=[d[pow(i,3,83)]for i in range(83)]
 return d
@functools.lru_cache(None)
def increments(m,A,u,v):
 order=list(dict.fromkeys([u,v]+list(range(A))));rank={a:i for i,a in enumerate(order)}
 return [(rank[a]+1 if m=='K1'else 3*rank[a]+1 if m=='K2'else (rank[a]+1)**(2 if m=='R1'else 3))%83 for a in range(A)]
def drawkey(m,A,seed):
 r=random.Random(seed);return[r.randrange(A),r.randrange(A),r.randrange(83)]
def encode(m,A,key,pt):
 u,v,q=key;D=deck(m,A,u,v);inc=increments(m,A,u,v);out=[]
 for b in pt:
  row=[];x=q
  for a in b:x=(x+inc[a])%83;row.append(D[x])
  out.append(row)
 return out
TABLES={};LIB=None
def arr(x,d=np.int32):return np.ascontiguousarray(x,dtype=d)
def tables(m,A):
 if(m,A)not in TABLES:
  pp=[];ii=[]
  for u in range(A):
   for v in range(A):
    D=deck(m,A,u,v);p=[D.index(y)for y in range(83)];inv=[-1]*83
    for a,z in enumerate(increments(m,A,u,v)):inv[z]=a
    pp.append(p);ii.append(inv)
  TABLES[m,A]=(arr(pp),arr(ii))
 return TABLES[m,A]
def solve(inp,reverse=False,cap=120):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'ring969.dylib'));LIB.census969.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p]
 A=len(ALPH[inp['alphabet']]);m=inp['model'];ct=arr(flatten(inp['ciphertext']));pp,ii=tables(m,A);limit=10000;keys=arr(np.empty((limit,3),np.int32));texts=arr(np.empty((limit,1027),np.int32));st=arr([0]*4,np.uint64);ds=arr([0]*(9*1028),np.uint64);t=time.monotonic()
 n=LIB.census969(ct.ctypes.data,A,RING.index(m),pp.ctypes.data,ii.ctypes.data,int(reverse),limit,cap,keys.ctypes.data,texts.ctypes.data,st.ctypes.data,ds.ctypes.data)
 hits=sorted([dict(key=k.tolist(),plaintext=split(p.tolist()))for k,p in zip(keys[:n],texts[:n])],key=lambda h:h['key']);depths=[max(np.flatnonzero(ds[b*1028:(b+1)*1028]).tolist(),default=0)for b in range(9)]
 return dict(status='EXHAUSTIVE'if st[3]==0 else'INCOMPLETE',stats=dict(domain=int(st[0]),tested=int(st[1]),legal=int(st[2]),capped=int(st[3])),hits=hits,depths=depths,seconds=time.monotonic()-t)
def compare(inp,out):
 other=solve(inp,True);assert out['status']==other['status']=='EXHAUSTIVE'
 for f in ['stats','hits','depths']:assert out[f]==other[f],f
 for h in out['hits']:assert physical(inp['model'],len(ALPH[inp['alphabet']]),h['key'],h['plaintext'])==inp['ciphertext']
 return dict(label='PASS',legal=len(out['hits']),depths=out['depths'],independent_key_reconstruction=True,seconds=other['seconds'])
def physical(m,A,key,pt):
 # Separate label-class construction and route inversion, no production deck/increments.
 u,v,q=key;order=[u]+([]if v==u else[v])+[a for a in range(A)if a not in(u,v)];labels=[]
 for a in order:labels.extend(range(a,83,A))
 route=list(range(83))if m=='K1'else list(range(0,83,2))+list(range(81,0,-2))if m=='K2'else list(range(0,83,3))+list(range(82,0,-3))+list(range(2,83,3))if m=='R1'else[i*i*i%83 for i in range(83)]
 out=[]
 for b in pt:
  x=q;row=[]
  for a in b:
   r=order.index(a);delta=r+1 if m=='K1'else 3*r+1 if m=='K2'else(r+1)*(r+1)if m=='R1'else(r+1)*(r+1)*(r+1);x=(x+delta)%83;row.append(labels[route[x]])
  out.append(row)
 return out
