"""Independent equality-constrained order-three source, closure, and hard audit."""
import numpy as np
from run759 import *
BOOKS=None;MODELS={};PLANS={};NATIVE=None

def topology():
 r=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');eq=[]
 for group in r['passage_only']['classes']:
  points=[OFF[x['body']]+x['position'] for x in group]
  eq.extend((points[0],p) for p in points[1:])
 # This is the committed published prefix tree, represented as pair/fork lengths.
 tree=read(ROOT/'results/eye_map_source_20261030/INPUT.json')['fork_pairs']
 return eq,tree
MAP,TREE=topology();FORK={(i,j):t for i,j,t in TREE};BASE=[tuple(x) for x in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']]
def closure(sites):
 u=UF()
 for a,b in MAP:u.union(a,b)
 for i,j,f in TREE:
  for t in range(f):u.union(OFF[i]+t,OFF[j]+t)
 for i,j,t in sites:u.union(OFF[i]+t,OFF[j]+t)
 return u

def feasible(u):
 for i,j,f in TREE:
  if u.root(OFF[i]+f)==u.root(OFF[j]+f):return 'CONFLICT'
 for i,j,f in TREE:
  length=0
  for t in range(f+1,min(L[i],L[j])):
   length=length+1 if u.root(OFF[i]+t)==u.root(OFF[j]+t) else 0
   if length>=24:return 'RUN24'
 return None

def plan(w):
 if w in PLANS:return PLANS[w]
 wanted=sorted({(i,j,x) for i,j,t in BASE for x in range(max(FORK[i,j]+1,t-w),min(L[i],L[j],t+w+1))})
 order=BASE+[x for x in wanted if x not in BASE];selected=[];loss=[]
 for h in order:
  why=feasible(closure(selected+[h]))
  if why:loss.append(dict(site=h,reason=why))
  else:selected.append(h)
 u=closure(selected);groups=u.components();ids=[0]*1027
 for g,points in enumerate(groups):
  for p in points:ids[p]=g
 neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f]))) for i,j,f in TREE})
 windows=set()
 for i,j,t in selected:
  for s in range(max(FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1):windows.add((i,j,s))
 clauses=[[ids[p] for k in range(24) for p in (OFF[i]+s+k,OFF[j]+s+k)] for i,j,s in sorted(windows)]
 out=dict(w=w,wanted=len(wanted),realized=len(selected),sites=selected,loss=loss,groups=groups,ids=ids,neq=neq,clauses=clauses,class_histogram=dict(collections.Counter(map(len,groups))))
 PLANS[w]=out;return out

def books():
 global BOOKS
 if BOOKS is None:
  # Public normalized book objects are an allowed read-only source, never copied.
  BOOKS=read(LANE1/'results/eye_map_source_20261030/generated/books.json')
 return BOOKS

def book_for(index):
 lang='en' if index%2==0 else 'fi';bs=[b for b in books() if b['language']==lang];return bs[(index//2)%len(bs)]

def model(book):
 key=book['book']
 if key in MODELS:return MODELS[key]
 alphabet=book['alphabet'];A=len(alphabet);lookup={c:i for i,c in enumerate(alphabet)};seq=np.fromiter((lookup[c] for c in book['text']),dtype=np.int32);cts=[]
 for n in range(1,5):
  codes=np.zeros(len(seq)-n+1,dtype=np.int64)
  for k in range(n):codes=codes*A+seq[k:k+len(codes)]
  cts.append(np.bincount(codes,minlength=A**n).reshape((A,)*n))
 p=(cts[0]+.1)/(len(seq)+.1*A)
 for n in range(2,5):p=(cts[n-1]+10*np.expand_dims(p,0))/(cts[n-1].sum(axis=-1,keepdims=True)+10)
 m=dict(logp=np.ascontiguousarray(np.log(p).ravel()),freq=cts[0]/len(seq),A=A,seq=seq)
 MODELS[key]=m;return m

def native_source():
 global NATIVE
 if NATIVE is None:
  NATIVE=C.CDLL(str(G/'core759.dylib'));NATIVE.sample759.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_void_p]
 return NATIVE

def hard_check(pt,p):
 # Separate direct equalities and sliding slices, no union/find or sampler clauses.
 assert list(map(len,pt))==L
 flat=sum(pt,[])
 for a,b in MAP:assert flat[a]==flat[b]
 for i,j,f in TREE:
  assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
 for i,j,t in p['sites']:
  assert pt[i][t]==pt[j][t]
  for s in range(max(FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1):assert pt[i][s:s+24]!=pt[j][s:s+24]
 return True

def generate(trial,index,w):
 b=book_for(index);m=model(b);A=m['A'];p=plan(w);ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32);cl=np.array(p['clauses'],np.int32);vals=np.empty(len(p['groups']),np.int32)
 seed=int.from_bytes(hashlib.sha256(canon([759000000,'source',trial,w]).encode()).digest()[:8],'little')
 offs=np.array(OFF,np.int32);lens=np.array(L,np.int32);code=native_source().sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),m['logp'].ctypes.data,seed,vals.ctypes.data)
 assert code==0,dict(code=code,trial=trial,w=w)
 flat=vals[ids].tolist();pt=[flat[o:o+n] for o,n in zip(OFF,L)];hard_check(pt,p)
 return dict(trial=trial,index=index,w=w,book=b['book'],language=b['language'],A=A,pt=pt,source_hash=digest(pt),seed=seed)

def diagnostics(s):
 b=next(b for b in books() if b['book']==s['book']);m=model(b);A=m['A'];v=sum(s['pt'],[]);freq=np.bincount(v,minlength=A)/1027;ll=0
 for body in s['pt']:
  padded=[A-1]*3+body
  for t in range(len(body)):
   a,b,c,d=padded[t:t+4];ll+=m['logp'][((a*A+b)*A+c)*A+d]
 # Literal plaintext equality components, using the independently detected windows.
 return dict(letter_freq=freq.tolist(),letter_TV=float(abs(freq-m['freq']).sum()/2),order3_loglik_per_char=float(ll/1027),class_histogram=plan(s['w'])['class_histogram'])
