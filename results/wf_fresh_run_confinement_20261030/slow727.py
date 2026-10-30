"""Literal independent discovery, BFS graph, position-run and iterative closure audit."""
import itertools,collections
SKIP={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def prefix(a,b):
 for t,(x,y) in enumerate(zip(a,b)):
  if x!=y:return t
 return min(len(a),len(b))
def discover(S):
 cuts=[max([prefix(s,z) for z in S[:i]] or [0]) for i,s in enumerate(S)];out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for d in range(1-len(a),len(b)):
   lower=max(0,-d,cuts[i],cuts[j]-d);upper=min(len(a),len(b)-d);last=-1
   for x in range(lower,upper-23):
    f={};g={};same=0;y=x
    while y<upper:
     v,w=a[y],b[y+d]
     if v in f and f[v]!=w or w in g and g[w]!=v:break
     f[v]=w;g[w]=v;same+=int(v==w);y+=1
    if y!=last and y-x>=24 and y-x-len(f)>=3 and 4*same<=y-x:
     out.append(dict(i=i,j=j,start=x,end=y,other_start=x+d,other_end=y+d,offset=d,length=y-x,strength=y-x-len(f),distinct=len(f),literal_equalities=same,arrows=[list(z) for z in sorted(f.items())]))
    last=y
 return out
def return_audit(S,r):
 hit=[0]*64;opp=[0]*64;ev=[0]*64;risk=[0]*64;runs=[];pairs=[]
 for i,j in itertools.combinations(range(len(S)),2):
  n=min(len(S[i]),len(S[j]));fork=prefix(S[i],S[j]);legal=0<fork<n;equal={t for t in range(n) if S[i][t]==S[j][t]};starts=sorted(t for t in equal if t-1 not in equal);pm=fm=0
  for start in starts:
   end=start+1
   while end in equal:end+=1
   opening=start<fork;runs.append(dict(pair=[i,j],start=start,end=end,length=end-start,lag=start-fork,classification='opening' if opening else 'post_fork',return_eligible=legal))
   if legal and not opening:
    fm=max(fm,end-start);pm=max(pm,len(set(range(start,end))&set(range(fork+1,min(fork+65,n)))))
  pairs.append(dict(pair=[i,j],fork=fork,end=n,eligible=legal,primary_max=pm,full_max=fm))
  if legal:
   successes=sorted(equal&set(range(fork+1,n)));earliest=successes[0] if successes else n
   for t in range(fork+1,min(fork+65,n)):
    k=t-fork-1;hit[k]+=t in equal;opp[k]+=1;ev[k]+=t==earliest;risk[k]+=t<=earliest
 assert (hit,opp,ev,risk,runs,pairs)==(r['hits'],r['opportunities'],r['first'],r['risk'],r['equal_runs'],r['pairs'])
 for field,name in (('primary_max','primary'),('full_max','full_body')):
  z=r[name];vals=sorted([p[field] for p in pairs],reverse=True);top=vals[0] if vals else 0;rest=vals[1] if len(vals)>1 else 0
  assert (z['dominant_max'],z['rest_max'])==(top,rest)
  assert z['dominant_pairs']==[p['pair'] for p in sorted(pairs,key=lambda p:(-p[field],p['pair'])) if p[field]==top]
  assert z['pair_maxima']==[dict(pair=p['pair'],maximum=p[field]) for p in pairs]
  for k in (8,13):
   ids=[p['pair'] for p in pairs if p[field]>=k];assert z['pairs_ge'+str(k)]==ids and z['n_ge'+str(k)]==len(ids) and z['run'+str(k)]==bool(ids) and z['confined'+str(k)]==(len(ids)==1 and rest<=3)
def audit(q,r):
 S=q['S'];H=discover(S);assert H==q['H'],'literal discovery'
 adj=collections.defaultdict(set)
 for h in H:
  for x in range(h['start'],h['end']):
   a=(h['i'],x);b=(h['j'],x+h['offset']);adj[a].add(b);adj[b].add(a)
 remaining=set(adj);sizes=[]
 while remaining:
  stack=[remaining.pop()];n=0
  while stack:
   x=stack.pop();n+=1
   for v in adj[x]&remaining:remaining.remove(v);stack.append(v)
  sizes.append(n)
 assert [sum(sizes),len(sizes),sum(sizes)-len(sizes)]==[r['R'],r['J'],r['M']]
 assert {str(k):v for k,v in sorted(collections.Counter(sizes).items())}==r['component_sizes']
 return_audit(S,r)
 f=[dict(h['arrows']) for h in H];extra=[tuple(h[k] for k in ('i','j','start','other_start','length')) not in SKIP for h in H];nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if not extra[i] and not extra[j]:continue
  for x in set(f[i])&set(f[j]):
   if f[j][x] in f[i] and f[i][x] in f[j]:nc+=f[i][f[j][x]]!=f[j][f[i][x]]
 assert (len(H),sum(extra),nc)==(r['passages'],r['extras'],r['noncommuting'])
 at=collections.defaultdict(list)
 for k,h in enumerate(H):
  for a,b,lo,hi,d,m,code in ((h['i'],h['j'],h['start'],h['end'],h['offset'],f[k],2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in f[k].items()},2*k+1)):
   at[a].append(dict(b=b,lo=lo,hi=hi,d=d,m=m,code=code))
 best=bad=0
 for a in range(len(S)):
  for e in at[a]:
   for g in at[e['b']]:
    if g['b']==a:continue
    for h in at[g['b']]:
     if h['b']!=a or e['d']+g['d']+h['d']:continue
     positions=range(max(e['lo'],g['lo']-e['d'],h['lo']-e['d']-g['d']),min(e['hi'],g['hi']-e['d'],h['hi']-e['d']-g['d']))
     letters={S[a][p] for p in positions};failures=[x for x in letters if h['m'][g['m'][e['m'][x]]]!=x];bad+=len(failures)
     if not failures:best=max(best,len(letters))
 assert (best,bad)==(r['triangle_agreements'],r['triangle_failures'])
 count=nodes=0;capped=False
 for root in range(len(S)):
  for e in at[root]:
   if e['b']<=root:continue
   todo=[(e['b'],{root,e['b']},e['d'],e['lo'],e['hi'],e['code'],e['code'],1,0)]
   while todo and count<69 and not capped:
    body,visited,d,lo,hi,first,last,depth,index=todo.pop()
    if index==0:
     nodes+=1
     if nodes>20000000:capped=True;break
    if index==len(at[body]):continue
    z=at[body][index];todo.append((body,visited,d,lo,hi,first,last,depth,index+1))
    if z['code']==(last^1):continue
    left=max(lo,z['lo']-d);right=min(hi,z['hi']-d)
    if left>=right:continue
    if z['b']==root:
     if depth+1<=8 and d+z['d']==0 and first<(z['code']^1):count+=1
    elif depth+1<8 and z['b']>root and z['b'] not in visited:todo.append((z['b'],visited|{z['b']},d+z['d'],left,right,first,z['code'],depth+1,0))
   if count>=69 or capped:break
  if count>=69 or capped:break
 assert (count,'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT')==(r['closures'],r['closure_status'])
 # Independently rebuild inclusive predicates, including undefined corner.
 passed=[r[x]>=y for x,y in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)]];passed[2]&=r['closure_status']!='UNKNOWN'
 for key,value in zip(('passages','extras','closures','noncommuting','triangle_agreements'),passed):assert r['floor_'+key]==value
 joint=all(passed) and bad==0 and r['doubles']==0;assert r['doubles']==sum(s[t]==s[t-1] for s in S for t in range(1,len(s)))
 s2=sum(r['hits'][:32]);a=sum(r['opportunities'][:4]);b=sum(r['opportunities'][4:8]);corner=joint and 45<=s2<=95 and a>0 and b>0 and sum(r['hits'][:4])*144<=6*a and sum(r['hits'][4:8])*144>=8*b
 Q=r['R']>=363 and r['J']>=111 and r['M']>=252
 assert (joint,corner,Q,Q and corner,s2)==(r['joint'],r['corner'],r['Q'],r['E'],r['S2'])
 assert r['E8']==(sum(r['hits'][:8])/s2 if s2 else None)
 for index,(a,b) in enumerate(((0,4),(4,8),(8,16),(16,32),(32,64))):
  x=sum(r['hits'][a:b]);y=sum(r['opportunities'][a:b]);assert r['occupancy'][index]==(x/y if y else None)
 assert r['passage_lengths']==[h['length'] for h in H]
