"""Step 247 physical simulator and first-mismatch counters; synthetic inputs only."""
import hashlib, itertools, json, random
N=83
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)

def digest(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def rng(*tag): return random.Random(int.from_bytes(hashlib.sha256(json.dumps([247000000,*tag],separators=(',',':')).encode()).digest(),'big'))
def perm(x,r):
 x=list(x);r.shuffle(x);return x

def keys(trial,A):
 r=rng('TC-key',trial); F=list(range(41)); G=list(range(41,N)); readers=list(range(A)); S=list(range(N))
 for region in (F,G):
  for p,v in zip(region,perm(region,r)): S[p]=v
 for p,q in zip(perm(F,r),perm(G,r)):
  if r.random()<.015673386:S[p],S[q]=S[q],S[p]
 actions=[]
 for a in readers:
  for attempt in range(10000):
   P=list(range(N))
   for _ in range(16):
    x=r.randrange(N);cross=r.random()<.015673386
    reg=(G if cross else F) if x<41 else (F if cross else G)
    y=r.choice([v for v in reg if v!=x]);P[x],P[y]=P[y],P[x]
   u=[S[p] for p in P]
   if all(u[p]!=a for p in readers):break
  else:raise RuntimeError('key rejection exhausted')
  actions.append(u)
 deck=perm(range(N),r)
 tb=dict(id='TB3',deck=deck,read=readers,actions=actions,S=S,regionF=F,regionN=G)
 r=rng('Q4-key',trial); Q=perm([p for p in F if p not in readers],r)[:4]; active=[p for p in F if p not in Q]; T=list(range(N))
 for region in (active,G):
  for p,v in zip(region,perm(region,r)):T[p]=v
 for p,q in zip(perm(active,r),perm(G,r)):
  if r.random()<.015673386:T[p],T[q]=T[q],T[p]
 U=[]
 for p in readers:
  u=T[:];u[T.index(p)]=Q[0]
  for x,y in zip(Q,Q[1:]):u[x]=y
  u[Q[-1]]=p;U.append(u)
 q=dict(id='Q4',deck=deck,read=readers,actions=U,S=T,quarantine=Q,regionF=F,regionN=G)
 return tb,q

def shuffle(k,trial):
 pi=perm(range(len(k['read'])),rng('joint-alphabet-shuffle',trial))
 return dict(k,read=[k['read'][a] for a in pi],actions=[k['actions'][a] for a in pi],shuffle_pi=pi)

def source(q,law):
 pt=[x[:] for x in q['pt']];A=len(q['key']['read']); assert lcp(pt[0],pt[1])==24
 pt[1][25:98]=pt[0][25:98]
 if law=='two_four_substitutions':
  for t in (*range(25,28),*range(32,36)):pt[1][t]=(pt[0][t]+1)%A
 elif law!='single_fork':raise ValueError(law)
 assert tuple(lcp(a,b) for a,b in itertools.combinations(pt,2))==PREFIX
 return pt

def lcp(a,b): return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def encode(k,w):
 D=k['deck'][:];out=[]
 for a in w:
  out.append(D[k['read'][a]]);D=[D[x] for x in k['actions'][a]]
 return out

def decode(k,w):
 positions=[0]*N
 for i,v in enumerate(k['deck']):positions[v]=i
 inv=[]
 for u in k['actions']:
  v=[0]*N
  for i,j in enumerate(u):v[j]=i
  inv.append(v)
 result=[]
 for face in w:
  a=k['read'].index(positions[face]);result.append(a);positions=[inv[a][p] for p in positions]
 return result

def legal(k):
 assert sorted(k['deck'])==list(range(N)) and len(set(k['read']))==len(k['read'])
 for a,u in enumerate(k['actions']):
  assert sorted(u)==list(range(N)) and all(u[p]!=k['read'][a] for p in k['read'])
 if k['id']=='Q4':
  Q=k['quarantine'];assert len(set(Q))==4 and not set(Q)&set(k['read'])
  for a,u in enumerate(k['actions']):
   assert [u[x] for x in Q]==Q[1:]+[k['read'][a]] and u[k['S'].index(k['read'][a])]==Q[0]
 return True

def events(a,b,limit=64):
 d=lcp(a,b);n=min(len(a),len(b));runs=[]
 if not 0<d<n:return d,[],False
 end=min(n,d+1+limit) if limit else n
 start=None
 for t in range(d+1,end+1):
  same=t<end and a[t]==b[t]
  if same and start is None:start=t
  if not same and start is not None:runs.append((start,t));start=None
 mask=d+25<=n and [a[t]==b[t] for t in range(d,d+25)]==[False]*4+[True]*4+[False]*4+[True]*13
 return d,runs,mask

def independent(a,b,limit=64):
 import re
 n=min(len(a),len(b));d=0
 while d<n and a[d]==b[d]:d+=1
 if not 0<d<n:return d,[],False
 stop=min(n,d+1+limit) if limit else n
 bits=''.join('1' if a[i]==b[i] else '0' for i in range(d+1,stop))
 runs=[(d+1+m.start(),d+1+m.end()) for m in re.finditer('1+',bits)]
 pattern=''.join('1' if a[i]==b[i] else '0' for i in range(d,min(n,d+25)))
 return d,runs,pattern=='000011110000'+'1'*13
