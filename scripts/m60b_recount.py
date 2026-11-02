"""Independent physical mechanisms, pattern observer, scalar rank and full census."""
from m60b_common import *
import itertools,ctypes as C,subprocess
import numpy as np
# No m60b_models, m60b_screen, m60b_search, m60b_frame or production native imports.

def digits(n,base,width):
 out=[]
 for _ in range(width):out.insert(0,n%base);n//=base
 return out

def lexperm(rank,n):
 unused=list(range(n));out=[]
 for j in range(n,0,-1):q,rank=divmod(rank,math.factorial(j-1));out.append(unused.pop(q))
 return out
PARTS=sorted(p for p in itertools.product(range(5),repeat=5) if p[0]==0 and all(p[i]<=max(p[:i])+1 for i in range(1,5)))
GAS=sorted(tuple(int(i in c) for i in range(9)) for c in itertools.combinations(range(9),4))

def physical(m,key,packet):
 out=[]
 for body in packet:
  p=82;ys=[]
  if m=='C3':state=[(key[2]*j+key[3])%3 for j in range(27)]
  elif m in ['N1','N3','N4','N7','E2']:state=digits(key[0],{'N1':2,'N3':4,'N4':2,'N7':5,'E2':27}[m],{'N1':4,'N3':3,'N4':7,'N7':2,'E2':2}[m])
  elif m=='N2':state=list(GAS[key[0]])
  elif m=='N5':state=lexperm(key[0],6)
  elif m=='N6':state=list(PARTS[key[0]])
  elif m=='E4':state=[[u for u in range(1,27) if u%3][key[0]//729],key[0]//27%27,key[0]%27]
  elif m=='E5':state=[key[0]//3,key[0]%3]
  else:state=key[0]
  for a in body:
   b=a if m=='E4' else (a+key[1])%27
   if m=='C3':
    counters=state;order=[]
    for value in [0,1,2]:order.extend(j for j in range(27) if counters[j]==value)
    selected=(key[0]*a+key[1])%27;rank=order.index(selected)
    z=sum(j*counters[j] for j in range(27));r=(3*rank+counters[selected]+z)%82
    p=r if r<p else r+1
    state=counters.copy();state[selected]=(state[selected]+1)%3;neighbor=(selected+1)%27;state[neighbor]=(state[neighbor]+2)%3
   else:
    if m=='N1':
     H=sum(v*(1<<j) for j,v in enumerate(state));state[b%4]+=1+b//4
     # Reverse toppling order is valid by abelian stabilization, and independent
     # of production's lowest-site rule.
     while any(v>1 for v in state):
      j=max(i for i,v in enumerate(state) if v>1);state[j]-=2
      for q in [j-1,j+1]:
       if 0<=q<4:state[q]+=1
    elif m=='N2':
     H=sum(i+1 for i,v in enumerate(state) if v);occupied={i for i,v in enumerate(state) if v};moved={(i+1)%9 if (i+1)%9 not in occupied else i for i in occupied};x=[int(i in moved) for i in range(9)];i=b%9;j=b//9+3;x[i],x[j]=x[j],x[i];state=x
    elif m=='N3':
     H=state[0]+4*state[1]+16*state[2];ds=[b%3,b//3%3,b//9];state=[3 if r==d else d for r,d in zip(state,ds)]
    elif m=='N4':
     H=sum(v*2**i for i,v in enumerate(state))%82;q=b%7+1;flipped=[1-state[q-1-i] for i in range(q)]+state[q:];rot=1+b//7;state=[flipped[(j+rot)%7] for j in range(7)]
    elif m=='N5':
     H=sum((i+1)*v for i,v in enumerate(state))%82
     for digit in [b%3,b//3%3,b//9]:
      z=state.index(0);r,c=divmod(z,3);neighbor=[]
      for rr,cc in [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]:
       if 0<=rr<2 and 0<=cc<3:neighbor.append(rr*3+cc)
      neighbor.sort();j=neighbor[digit%len(neighbor)];state[z]=state[j];state[j]=0
    elif m=='N6':
     H=PARTS.index(tuple(state));blocks=[{i for i,v in enumerate(state) if v==q} for q in sorted(set(state))];i=b%5;j=(i+1+b//5)%5;I=next(q for q,g in enumerate(blocks) if i in g);J=next(q for q,g in enumerate(blocks) if j in g)
     if I==J:blocks[I].remove(i);blocks.append({i})
     else:blocks[I]|=blocks[J];blocks[J]=set()
     blocks=[{(v+b//5)%5 for v in g} for g in blocks if g];blocks.sort(key=min);state=[next(q for q,g in enumerate(blocks) if v in g) for v in range(5)]
    elif m=='N7':
     x,y=state;H=x*5+y;x=min(4,x+b%3);y=min(4,y+(b//3)%3)
     if x+y>=5:
      while x and y:x-=1;y-=1
     if b>=18:y=max(0,y-1)
     elif b>=9:x=max(0,x-1)
     state=[x,y]
    elif m=='E1':H=state;state=b
    elif m=='E2':H=(state[0]+27*state[1])%82;state=[b,state[0]]
    elif m=='E3':H=(state//3)*7+state%3;state=b
    elif m=='E4':
     u,v,r=state;value=u*a+v+r;H=r;B=value%27;state=[u,v,value//27]
    elif m=='E5':
     r,j=state;H=r+27*j;state=[b,(j+1)%3 if b==r else 0]
    else:raise ValueError(m)
    delta=1+(3*(B if m=='E4' else b)+H)%82
    if m=='E2':delta=next(z for z in range(1,83) if z*delta%83==1)
    p=(p+delta)%83
   ys.append((key[-2]*p+key[-1])%83)
  out.append(ys)
 return out

def isomorphic(a,b):
 f={};g={}
 for x,y in zip(a,b):
  if (x in f and f[x]!=y) or (y in g and g[y]!=x):return False
  f[x]=y;g[y]=x
 return True

def direct_passages(ct,pairs):
 strong=equal=0
 for b,s,c,t,n in pairs:
  ss=ee=False
  for length in range(25,35):
   for k in range(35-length):
    x=ct[b][s+k:s+k+length];y=ct[c][t+k:t+k+length]
    if isomorphic(x,y):
     ee=True
     if length-len(collections.Counter(x))>=3 and 4*sum(a==b for a,b in zip(x,y))<=length:ss=True
  strong+=ss;equal+=ee
 return strong,equal

REC=None
def recensus(packet,pairs):
 global REC
 from m60b_readability import model as lm_model,independent_features
 if REC is None:
  REC=C.CDLL(str(G/'recount60.dylib'));p=C.c_void_p;REC.recount60.argtypes=[C.c_int,p,p,C.c_int,p,C.c_double,p,C.c_int,p,p,p,C.c_int,C.c_double,p]
 arr=lambda x,d=np.int32:np.ascontiguousarray(x,dtype=d)
 xs=arr(flatten(packet['ciphertext']));ll=arr(list(map(len,packet['ciphertext'])));sp=arr(flatten(pairs));lm=lm_model();n=len(xs);cap=10000
 keys=np.zeros((cap,4),np.int32);pts=np.zeros((cap,n),np.int32);scores=np.zeros(cap);stats=np.zeros(12,np.uint64)
 begin=time.monotonic();num=REC.recount60(int(packet['model'][1])+(10 if packet['model'][0]=='N' else 0),xs.ctypes.data,ll.ctypes.data,len(ll),lm['lp'].ctypes.data,lm['base']['ngram_floor'],sp.ctypes.data,len(pairs),keys.ctypes.data,pts.ctypes.data,scores.ctypes.data,cap,120,stats.ctypes.data)
 assert num>=0 and not stats[5] and not stats[6]
 candidates=[]
 for j in range(num):
  pp=split(pts[j].tolist());f=independent_features(pp);assert abs(f['score']-scores[j])<1e-7
  candidates.append(dict(key=keys[j].tolist(),plaintext=pp,features=f))
 accepted=[c for c in candidates if c['features']['accepted_v3']];best=min(accepted,key=lambda c:(-c['features']['score'],c['key'])) if accepted else None
 return dict(stats=stats.tolist(),candidates=candidates,accepted=accepted,best=best,seconds=time.monotonic()-begin)
