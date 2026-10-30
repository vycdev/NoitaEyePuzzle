"""Task-owned scientific consumer. Factory/discovery reducers are never imported."""
from collections import defaultdict,Counter
from itertools import combinations
LENGTHS=[98,102,117,101,136,123,118,119,113]
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
EXCLUDED={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
BINS=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def ratio(x,y):return x/y if y else ('INF' if x else None)
def passage_ok(length,distinct,literal):return length>=24 and length-distinct>=3 and 4*literal<=length
def graph(H):
 parent={}
 def root(x):
  parent.setdefault(x,x)
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for h in H:
  for k in range(h['length']):
   a=(h['i'],h['start']+k);b=(h['j'],h['other_start']+k);parent[root(a)]=root(b)
 sizes=Counter(root(x) for x in parent);n=Counter(sizes.values());R=sum(sizes.values());J=len(sizes)
 return dict(R=R,J=J,M=R-J,component_sizes={str(k):v for k,v in sorted(n.items())})
def confinement(pairs,field):
 ordered=sorted(pairs,key=lambda p:(-p[field],p['pair']));maxima=[p[field] for p in ordered];top=maxima[0] if maxima else 0;rest=maxima[1] if len(maxima)>1 else 0
 out=dict(dominant_max=top,rest_max=rest,dominant_pairs=[p['pair'] for p in ordered if p[field]==top],pair_maxima=[dict(pair=p['pair'],maximum=p[field]) for p in pairs])
 for k in (8,13):
  ids=[p['pair'] for p in pairs if p[field]>=k];out['pairs_ge'+str(k)]=ids;out['n_ge'+str(k)]=len(ids);out['run'+str(k)]=bool(ids);out['confined'+str(k)]=len(ids)==1 and rest<=3
 return out
def returns(S):
 hits=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;equal_runs=[];pairs=[]
 for i,j in combinations(range(len(S)),2):
  a,b=S[i],S[j];n=min(len(a),len(b));fork=next((t for t in range(n) if a[t]!=b[t]),n);eligible=0<fork<n;start=None;runs=[]
  for t in range(n+1):
   eq=t<n and a[t]==b[t]
   if eq and start is None:start=t
   if not eq and start is not None:
    end=t;cl='opening' if start<fork else 'post_fork';z=dict(pair=[i,j],start=start,end=end,length=end-start,lag=start-fork,classification=cl,return_eligible=eligible);runs.append(z);equal_runs.append(z);start=None
  pmax=fmax=0
  for z in runs:
   if z['classification']=='post_fork' and eligible:
    fmax=max(fmax,z['length']);pmax=max(pmax,max(0,min(z['end'],fork+65)-max(z['start'],fork+1)))
  pairs.append(dict(pair=[i,j],fork=fork,end=n,eligible=eligible,primary_max=pmax,full_max=fmax))
  if eligible:
   alive=True
   for lag in range(1,min(65,n-fork)):
    k=lag-1;v=a[fork+lag]==b[fork+lag];hits[k]+=v;opp[k]+=1
    if alive:risk[k]+=1
    if alive and v:first[k]+=1;alive=False
 return dict(hits=hits,opportunities=opp,first=first,risk=risk,equal_runs=equal_runs,pairs=pairs,primary=confinement(pairs,'primary_max'),full_body=confinement(pairs,'full_max'))
def floors(S,H,cap=20000000):
 maps=[dict(h['arrows']) for h in H];extra=[tuple(h[k] for k in ('i','j','start','other_start','length')) not in EXCLUDED for h in H]
 nc=0
 for i,j in combinations(range(len(H)),2):
  if not (extra[i] or extra[j]):continue
  f,g=maps[i],maps[j]
  nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 at=defaultdict(list)
 for k,h in enumerate(H):
  at[h['i']].append((h['j'],h['start'],h['end'],h['offset'],maps[k],2*k))
  at[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in maps[k].items()},2*k+1))
 best=bad=0
 for a in range(len(S)):
  for b,lo,hi,d,f,code in at[a]:
   for c,l2,h2,d2,g,c2 in at[b]:
    if c==a:continue
    for end,l3,h3,d3,q,c3 in at[c]:
     if end!=a or d+d2+d3:continue
     lower=max(lo,l2-d,l3-d-d2);upper=min(hi,h2-d,h3-d-d2)
     if upper<=lower:continue
     values=set(S[a][lower:upper]);fail=sum(q[g[f[x]]]!=x for x in values);bad+=fail
     if not fail:best=max(best,len(values))
 count=nodes=0;capped=False
 def walk(root,atbody,seen,shift,lo,hi,firstcode,lastcode,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>cap:capped=True;return
  for b,start,end,d,m,code in at[atbody]:
   if code==(lastcode^1):continue
   left=max(lo,start-shift);right=min(hi,end-shift)
   if left>=right:continue
   if b==root:
    count+=int(depth+1<=8 and shift+d==0 and firstcode<(code^1))
   elif depth+1<8 and b>root and b not in seen:walk(root,b,seen|{b},shift+d,left,right,firstcode,code,depth+1)
   if count>=69 or capped:return
 for root in range(len(S)):
  for b,lo,hi,d,m,code in at[root]:
   if b>root:walk(root,b,{root,b},d,lo,hi,code,code,1)
   if count>=69 or capped:break
  if count>=69 or capped:break
 return dict(passages=len(H),extras=sum(extra),closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad,doubles=sum(x==y for s in S for x,y in zip(s,s[1:])))
def qualify(f,r,g):
 flags={'floor_'+k:f[k]>=v for k,v in FLOORS.items()};flags['floor_closures'] &= f['closure_status']!='UNKNOWN'
 joint=all(flags.values()) and f['triangle_failures']==0 and f['doubles']==0;s2=sum(r['hits'][:32]);occupancy=[ratio(sum(r['hits'][a:b]),sum(r['opportunities'][a:b])) for a,b in BINS]
 corner=bool(joint and 45<=s2<=95 and occupancy[0] is not None and occupancy[1] is not None and occupancy[0]<=6/144 and occupancy[1]>=8/144)
 Q=g['R']>=363 and g['J']>=111 and g['M']>=252
 return dict(**flags,joint=joint,corner=corner,Q=Q,E=Q and corner,S2=s2,E8=ratio(sum(r['hits'][:8]),s2),occupancy=occupancy)
def score(p):
 if p.get('status')=='CAP':return {k:p[k] for k in ('trial','id','language','book','status')}
 S,H=p['S'],p['H'];assert list(map(len,S))==LENGTHS
 g=graph(H);r=returns(S);f=floors(S,H);v=qualify(f,r,g)
 out=dict(trial=p['trial'],id=p['id'],language=p['language'],book=p['book'],status='ok',**g,**f,**v,**r,passage_lengths=[h['length'] for h in H])
 for prefix,group in (('p',r['primary']),('f',r['full_body'])):
  for name in ('run8','run13','confined8','confined13'):out[prefix+'_'+name]=group[name]
 return out
