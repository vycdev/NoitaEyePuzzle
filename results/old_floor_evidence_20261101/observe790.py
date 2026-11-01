print('790_OBSERVER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
class Hit(C.Structure):_fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
LIB=C.CDLL(str(G/'core751.dylib'));WALK=C.CDLL(str(G/'walk770.dylib'));IN=C.CDLL(str(G/'observer790.dylib'))
I=C.POINTER(C.c_int);LIB.discover.argtypes=[I,C.POINTER(Hit),C.c_int];LIB.algebra.argtypes=[I,C.POINTER(Hit),C.c_int,C.POINTER(C.c_int64)];IN.observe790.argtypes=[I,C.POINTER(Hit),C.c_int];WALK.closures770.argtypes=[I,C.c_int,C.c_int64,C.POINTER(C.c_int64)]
def ints(v):return(C.c_int*len(v))(*v)
def detect(S,independent=False):
 assert list(map(len,S))==L;arr=ints(sum(S,[]));hs=(Hit*4096)();n=(IN.observe790 if independent else LIB.discover)(arr,hs,4096);assert n>=0
 return arr,hs,n
def windows(hs,n):return [dict(i=h.i,j=h.j,offset=h.d,start=h.s,end=h.t)for h in hs[:n]]
def signature(w):return tuple(w[k]for k in ['i','j','offset','start','end'])
def merge(ws):
 groups=collections.defaultdict(list)
 for i,w in enumerate(ws):
  assert w['i']<w['j']and w['start']<w['end'];groups[w['i'],w['j'],w['offset']].append((w['start'],w['end'],i))
 out=[]
 for (i,j,d),v in sorted(groups.items()):
  for s,t,k in sorted(v):
   if out and (out[-1]['i'],out[-1]['j'],out[-1]['offset'])==(i,j,d)and s<out[-1]['end']:
    out[-1]['end']=max(out[-1]['end'],t);out[-1]['members'].append(k)
   else:out.append(dict(i=i,j=j,offset=d,start=s,end=t,members=[k]))
 return out
# Separate interval-overlap-component implementation, no sorted sweep.
def merge_bfs(ws):
 left=set(range(len(ws)));out=[]
 while left:
  q=left.pop();todo=[q];ids={q}
  while todo:
   a=ws[todo.pop()]
   for k in list(left):
    b=ws[k]
    if all(a[f]==b[f]for f in ['i','j','offset'])and max(a['start'],b['start'])<min(a['end'],b['end']):left.remove(k);ids.add(k);todo.append(k)
  h=ws[q];out.append(dict(i=h['i'],j=h['j'],offset=h['offset'],start=min(ws[x]['start']for x in ids),end=max(ws[x]['end']for x in ids),members=sorted(ids)))
 return sorted(out,key=signature)
def cycles_native(ws,limit=10**7):
 z=(C.c_int64*3)();WALK.closures770(ints([w[k]for w in ws for k in ['i','j','start','end','offset']]),len(ws),limit,z)
 assert not z[2],('counter_limit',list(z));return int(z[0])
def cycle_signatures(ws):
 adj=collections.defaultdict(list)
 for e,w in enumerate(ws):
  a,b,d,s,t=signature(w);adj[a].append((b,d,s,t,2*e));adj[b].append((a,-d,s+d,t+d,2*e+1))
 found={}
 for root in sorted(adj):
  todo=[(root,0,-10000,10000,(root,),())]
  while todo:
   at,d,lo,hi,bodies,edges=todo.pop()
   for b,dd,s,t,e in adj[at]:
    if edges and e==(edges[-1]^1):continue
    l,h=max(lo,s-d),min(hi,t-d)
    if l>=h:continue
    seq=edges+(e,)
    if b==root and len(seq)<=8 and d+dd==0:
     rev=tuple(x^1 for x in reversed(seq));found[min(seq,rev)]=(l,h)
    elif b>root and b not in bodies and len(seq)<8:todo.append((b,d+dd,l,h,bodies+(b,),seq))
 return found
def graph(ws,bfs=False):
 adj=collections.defaultdict(set)
 for w in ws:
  for p in range(w['start'],w['end']):
   a,b=OFF[w['i']]+p,OFF[w['j']]+p+w['offset'];assert 0<=p<L[w['i']]and 0<=p+w['offset']<L[w['j']]
   adj[a].add(b);adj[b].add(a)
 if bfs:
  remaining=set(adj);cc=[]
  while remaining:
   root=remaining.pop();todo=[root];component={root}
   while todo:
    for v in adj[todo.pop()]:
     if v in remaining:remaining.remove(v);component.add(v);todo.append(v)
   cc.append(sorted(component))
 else:
  parent=list(range(1027))
  def find(a):
   while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
   return a
  for a,bs in adj.items():
   for b in bs:
    x,y=find(a),find(b)
    if x!=y:parent[y]=x
  groups=collections.defaultdict(list)
  for a in adj:groups[find(a)].append(a)
  cc=[sorted(g)for g in groups.values()]
 sizes=sorted(map(len,cc));return dict(R=sum(sizes),J=len(sizes),component_sizes=sizes,class_histogram=dict(sorted(collections.Counter(map(str,sizes)).items())),components=sorted(cc),distinct_position_edges=sum(map(len,adj.values()))//2)
def old_hits(r):return dict(passages=r['passages']>=18,extras=r['extras']>=13,closures=r['closures']>=69 and r['closure_status']!='UNKNOWN',noncommuting=r['noncommuting']>=119,triangle_agreements=r['triangle_agreements']>=25 and r['triangle_failures']==0)
def predicates(r):
 old=old_hits(r);merged=dict(merged_windows=r['merged_windows']>=12,merged_closures=r['closures_m']>=7,noncommuting=old['noncommuting'],triangle_agreements=old['triangle_agreements'])
 base=dict(no_doubles=r['doubles']==0,S2_band=45<=r['S2']<=95,bin1=r['bins'][0]<=6,bin2=r['bins'][1]>=8,R_band=327<=r['R']<=399,J_band=100<=r['J']<=122)
 B=all(base.values());O=all(old.values());M=all(merged.values());ss=r['component_sizes'];le=max(ss,default=1)<=5;five=ss.count(5)>=12
 return dict(base=B,old=O,merged=M,le5=le,fives=five,base5=B and le,base5F=B and le and five,CM=B and O,CMm=B and M,CM5=B and O and le,CM5F=B and O and le and five,CMm5=B and M and le,CMm5F=B and M and le and five,hits=old,merged_hits=merged,base_hits=base)
def evaluate(r):
 z=predicates(r)
 for f in ['CM','CMm','CM5','CM5F','CMm5','CMm5F']:assert r[f]==z[f],('gate',f,r['id'],r['trial'])
 assert r['joint']==z['old']and r['MF']==z['merged'];assert r['gates']==dict(z['hits'],**z['base_hits']);assert r['hits']==z['hits']
 assert r['largest']==max(r['component_sizes'],default=1)and r['n5']==r['component_sizes'].count(5)
 assert r['R']==sum(r['component_sizes'])and r['J']==len(r['component_sizes'])and r['M']==r['merged_windows']
 assert r['class_histogram']==dict(collections.Counter(map(str,r['component_sizes'])))
 return z
def returns(S):
 lag=[0]*64
 for a,b in itertools.combinations(S,2):
  fork=next((t for t,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
  for g in range(1,65):
   p=fork+g
   if p<min(len(a),len(b)):lag[g-1]+=a[p]==b[p]
 return dict(lag=lag,S2=sum(lag[:32]),bins=[sum(lag[a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],doubles=sum(x==y for s in S for x,y in zip(s,s[1:])))
def independent_algebra(S,hs):
 known={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 special=lambda h:(h.i,h.j,h.s,h.u,h.n)in known
 nc=0;adj=collections.defaultdict(list)
 for a,b in itertools.combinations(hs,2):
  if special(a)and special(b):continue
  for x in range(83):
   y,z=a.f[x],b.f[x]
   if y>=0 and z>=0 and a.f[z]>=0 and b.f[y]>=0:nc+=a.f[z]!=b.f[y]
 for h in hs:
  f=list(h.f);inv=[-1]*83
  for x,y in enumerate(f):
   if y>=0:inv[y]=x
  adj[h.i].append((h.j,h.d,h.s,h.t,f));adj[h.j].append((h.i,-h.d,h.u,h.v,inv))
 best=bad=0
 for a in range(9):
  for b,d1,s1,t1,f1 in adj[a]:
   for c,d2,s2,t2,f2 in adj[b]:
    if c==a:continue
    for end,d3,s3,t3,f3 in adj[c]:
     if end!=a or d1+d2+d3:continue
     lo,hi=max(s1,s2-d1,s3-d1-d2),min(t1,t2-d1,t3-d1-d2)
     if lo>=hi:continue
     yes=no=0
     for x in set(S[a][lo:hi]):
      assert f1[x]>=0 and f2[f1[x]]>=0 and f3[f2[f1[x]]]>=0
      if f3[f2[f1[x]]]==x:yes+=1
      else:no+=1
     bad+=no
     if not no:best=max(best,yes)
 return dict(extras=sum(not special(h)for h in hs),noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
def recount(q,r,independent=True):
 assert q['packet_hash']==r['packet_hash']and q['trial']==r['trial']and q['id']==r['id']
 arr,hs,n=detect(q['S']);ws=windows(hs,n);m=merge(ws);v=(C.c_int64*8)();LIB.algebra(arr,hs,n,v)
 alg=dict(zip(['passages','extras','closures','closure_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'],map(int,v)));alg['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][alg.pop('closure_code')]
 for f in ['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures']:assert alg[f]==r[f],('native',f,q['id'],q['trial'])
 gg=graph(ws);assert gg['components']==graph(m)['components']
 for f in ['R','J','class_histogram','component_sizes']:assert gg[f]==r[f],('graph',f,q['id'],q['trial'])
 u=cycles_native(ws);c=cycles_native(m);assert c==r['closures_m']and len(m)==r['merged_windows'];assert min(69,u)==r['closures'];assert r['closure_status']=='AT_LEAST'if u>=69 else r['closure_status']=='EXACT'
 ret=returns(q['S'])
 for f,v in ret.items():assert r[f]==v,('returns',f,q['id'],q['trial'])
 if independent:
  _,ih,nn=detect(q['S'],True);iw=windows(ih,nn);assert sorted(map(signature,ws))==sorted(map(signature,iw)),('scanner',q['id'],q['trial'])
  assert c==len(cycle_signatures(m))and u==len(cycle_signatures(ws));assert gg==graph(iw,bfs=True)
  ia=independent_algebra(q['S'],list(ih[:nn]))
  for f,v in ia.items():assert r[f]==v,('independent_floor',f,q['id'],q['trial'])
 return dict(windows=ws,merged=m,closures_u=u,closures_m=c,raw_status=r['closure_status'],graph_hash=digest(gg['components']),independent=independent)
