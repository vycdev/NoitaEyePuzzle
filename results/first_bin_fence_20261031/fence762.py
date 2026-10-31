"""Only new source construction: closure-level first-four-lag fence."""
from base762 import *
PLANS={}
def equalities(u,wrong_fork=False):
 return {(i,j,t) for i,j,f in S.TREE for t in range((0 if wrong_fork else f)+1,min((0 if wrong_fork else f)+5,min(L[i],L[j]))) if u.root(OFF[i]+t)==u.root(OFF[j]+t)}
BASE_EARLY=equalities(S.closure(S.BASE))
def finish(w,wanted,selected,loss,fenced):
 u=S.closure(selected);groups=u.components();ids=[0]*1027
 for g,points in enumerate(groups):
  for p in points:ids[p]=g
 neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f]))) for i,j,f in S.TREE});windows=set()
 for i,j,t in selected:
  for start in range(max(S.FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1):windows.add((i,j,start))
 clauses=[[ids[p] for k in range(24) for p in (OFF[i]+s+k,OFF[j]+s+k)] for i,j,s in sorted(windows)]
 return dict(w=w,wanted=len(wanted),realized=len(selected),sites=selected,loss=loss,fenced=fenced,groups=groups,ids=ids,neq=neq,clauses=clauses,class_histogram=dict(collections.Counter(map(len,groups))))
def plan(w,mode='F4'):
 key=w,mode
 if key in PLANS:return PLANS[key]
 if mode=='unfenced':return S.plan(w)
 wanted=sorted({(i,j,x) for i,j,t in S.BASE for x in range(max(S.FORK[i,j]+1,t-w),min(L[i],L[j],t+w+1))})
 order=S.BASE+[x for x in wanted if x not in S.BASE];selected=[];loss=[];fenced=[]
 for h in order:
  u=S.closure(selected+[h]);why=S.feasible(u)
  if why:loss.append(dict(site=h,reason=why));continue
  if h not in S.BASE:
   if mode=='selection':reject=1<=h[2]-S.FORK[h[:2]]<=4
   elif mode=='wrong_fork':reject=bool(equalities(u,True)-equalities(S.closure(S.BASE),True))
   else:reject=bool(equalities(u)-BASE_EARLY)
   if reject:fenced.append(h);continue
  selected.append(h)
 p=finish(w,wanted,selected,loss,fenced);PLANS[key]=p;return p
def bfs_classes(sites):
 adj=[set() for _ in range(1027)]
 edges=list(S.MAP)
 edges += [(OFF[i]+t,OFF[j]+t) for i,j,f in S.TREE for t in range(f)]
 edges += [(OFF[i]+t,OFF[j]+t) for i,j,t in sites]
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 ids=[-1]*1027;groups=[]
 for p in range(1027):
  if ids[p]>=0:continue
  ids[p]=len(groups);todo=collections.deque([p]);group=[]
  while todo:
   x=todo.popleft();group.append(x)
   for y in adj[x]:
    if ids[y]<0:ids[y]=ids[p];todo.append(y)
  groups.append(sorted(group))
 return ids,groups
def bfs_early(sites):
 ids,_=bfs_classes(sites)
 return {(i,j,t) for i,j,f in S.TREE for t in range(f+1,min(f+5,min(L[i],L[j]))) if ids[OFF[i]+t]==ids[OFF[j]+t]}
def bins_from_ids(ids):
 bins=[0]*5
 for i,j,f in S.TREE:
  for lag in range(1,65):
   t=f+lag
   if t>=min(L[i],L[j]):continue
   if ids[OFF[i]+t]==ids[OFF[j]+t]:bins[0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4]+=1
 return bins
def separate_check(pt,p,mode='F4'):
 # BFS construction independent of union-find and direct slices for the exact
 # inherited no24 windows touched by accepted sites; no extra source law.
 ids,groups=bfs_classes(p['sites']);flat=sum(pt,[])
 assert all(len({flat[x] for x in g})==1 for g in groups)
 for i,j,f in S.TREE:
  assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
  touched={t for a,b,t in p['sites'] if (a,b)==(i,j)}
  for t in range(f+1,min(L[i],L[j])-23):
   if any(t<=site<t+24 for site in touched):assert pt[i][t:t+24]!=pt[j][t:t+24]
 assert set(S.BASE)<=set(map(tuple,p['sites']))
 if mode=='F4':assert bfs_early(p['sites'])==bfs_early(S.BASE)
 return True
def generate(trial,index,w,mode='F4'):
 b=S.book_for(index);m=S.model(b);A=m['A'];p=plan(w,mode)
 ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32);cl=np.array(p['clauses'],np.int32);vals=np.empty(len(p['groups']),np.int32)
 seed=int.from_bytes(hashlib.sha256(canon([762000000,'source',trial,w,mode]).encode()).digest()[:8],'little')
 offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
 code=S.native_source().sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),m['logp'].ctypes.data,seed,vals.ctypes.data)
 assert code==0,(trial,w,code);flat=vals[ids].tolist();pt=[flat[o:o+n] for o,n in zip(OFF,L)];S.hard_check(pt,p);separate_check(pt,p,mode)
 return dict(trial=trial,index=index,w=w,mode=mode,book=b['book'],language=b['language'],A=A,pt=pt,source_hash=digest(pt),seed=seed)
