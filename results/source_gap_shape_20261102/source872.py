"""Fresh 787-style SB3L sources from public books and the four allowed receipts.

Local independent plan implementation; the unchanged public759 sampler is copied
as source_native872.cpp. No legacy INPUT.json or actual ciphertext is opened.
"""
from common872 import *
import numpy as np
BOOKPATH=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
BOOKS=None;MODELS={};PLAN=None;LIB=None

def merge_passages():
 d=collections.defaultdict(list)
 for h in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']:d[h['i'],h['j'],h['offset']].append((h['start'],h['end']))
 out=[]
 for key,intervals in sorted(d.items()):
  cur=None
  for s,t in sorted(intervals):
   if cur is not None and s<cur[1]:cur[1]=max(cur[1],t)
   else:
    if cur is not None:out.append((*key,*cur))
    cur=[s,t]
  if cur is not None:out.append((*key,*cur))
 return out

def plan():
 global PLAN
 if PLAN is not None:return PLAN
 edges=[]
 for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
  ps=[OFF[x['body']]+x['position']for x in group];edges.extend((ps[0],p)for p in ps[1:])
 for i,j,d,s,t in merge_passages():
  if(i,j,d,s,t)!=(7,8,-2,67,102):edges.extend((OFF[i]+s-k,OFF[j]+s+d-k)for k in [1,2,3])
 for i,j,f in TREE:edges.extend((OFF[i]+t,OFF[j]+t)for t in range(f))
 def closure(sites):
  u=UF()
  for a,b in edges:u.union(a,b)
  for i,j,t in sites:u.union(OFF[i]+t,OFF[j]+t)
  return u
 def feasible(u):
  for i,j,f in TREE:
   if u.root(OFF[i]+f)==u.root(OFF[j]+f):return False
   run=0
   for t in range(f+1,min(L[i],L[j])):
    run=run+1 if u.root(OFF[i]+t)==u.root(OFF[j]+t)else 0
    if run>=24:return False
  return True
 base=[tuple(h)for h in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']if h[2]-FORK[tuple(h[:2])]<=32]
 anchors=[h for h in base if h[2]-FORK[h[:2]]>=4]
 wanted=sorted({(i,j,t)for i,j,s in anchors for t in range(max(FORK[i,j]+1,s-3),s+1)})
 selected=[];loss=[]
 for h in anchors+[h for h in wanted if h not in anchors]:
  if feasible(closure(selected+[h])):selected.append(h)
  else:loss.append(h)
 groups=closure(selected).components();ids=[0]*1027
 for k,group in enumerate(groups):
  for p in group:ids[p]=k
 neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f])))for i,j,f in TREE})
 windows=sorted({(i,j,s)for i,j,t in selected for s in range(max(FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1)})
 clauses=[[ids[OFF[i]+s+k]if q==0 else ids[OFF[j]+s+k]for k in range(24)for q in [0,1]]for i,j,s in windows]
 PLAN=dict(ids=ids,groups=groups,neq=neq,clauses=clauses,sites=selected,loss=loss,edges=edges)
 return PLAN

def books():
 global BOOKS
 if BOOKS is None:BOOKS=read(BOOKPATH)
 return BOOKS

def model(b):
 if b['book']in MODELS:return MODELS[b['book']]
 A=len(b['alphabet']);lookup={c:i for i,c in enumerate(b['alphabet'])};s=np.fromiter((lookup[c]for c in b['text']),dtype=np.int32);cts=[]
 for n in range(1,5):
  codes=np.zeros(len(s)-n+1,dtype=np.int64)
  for k in range(n):codes=codes*A+s[k:k+len(codes)]
  cts.append(np.bincount(codes,minlength=A**n).reshape((A,)*n))
 p=(cts[0]+.1)/(len(s)+.1*A)
 for n in range(2,5):p=(cts[n-1]+10*np.expand_dims(p,0))/(cts[n-1].sum(axis=-1,keepdims=True)+10)
 v=np.ascontiguousarray(np.log(p).ravel());MODELS[b['book']]=v;return v

def generate(trial,index,rho=0.,four=1.,lag=2):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'source872.dylib'));LIB.sample872.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_double,C.c_double,C.c_int,C.c_void_p,C.c_void_p]
 lang='en'if index%2==0 else'fi';bs=[b for b in books()if b['language']==lang];b=bs[(index//2)%len(bs)];A=len(b['alphabet']);p=plan();logp=model(b)
 ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32);cl=np.array(p['clauses'],np.int32);vals=np.empty(len(p['groups']),np.int32);offs=np.array(OFF,np.int32);lens=np.array(L,np.int32);info=np.zeros(4)
 code=LIB.sample872(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),logp.ctypes.data,seed('source',trial),rho,four,lag,vals.ctypes.data,info.ctypes.data)
 if code:return dict(trial=trial,index=index,book=b['book'],language=lang,A=A,reject=True,code=code)
 flat=vals[ids].tolist();pt=[flat[o:o+n]for o,n in zip(OFF,L)]
 validate(pt)
 return dict(trial=trial,index=index,book=b['book'],language=lang,A=A,pt=pt,reject=False,admission_rejection=float(info[0]),language_bpc=float(info[1]),within_lag2=int(info[2]),within_lag4=int(info[3]),rho=rho,four=four,lag=lag)

def validate(pt):
 p=plan();flat=sum(pt,[])
 assert len(flat)==1027
 for a,b in p['edges']:assert flat[a]==flat[b]
 for i,j,t in p['sites']:assert pt[i][t]==pt[j][t]
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f]and pt[i][f]!=pt[j][f]
 assert not any(pt[i][t:t+24]==pt[j][t:t+24]for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23))

def direct_language(pt,b):
 A=len(b['alphabet']);p=model(b);score=0.
 for body in pt:
  pad=[A-1]*3+body
  for t in range(3,len(pad)):
   ix=0
   for a in pad[t-3:t+1]:ix=ix*A+a
   score-=float(p[ix])/math.log(2)
 return score/1027
