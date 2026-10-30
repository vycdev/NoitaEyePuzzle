"""Task-owned reductions from raw synthetic arrays and discovered passage definitions."""
import itertools,collections
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'max_offsets':4}
FIVE=tuple(list(FLOORS)[:5]);DOSES=(90,95,98,100)
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def joint(h,names=FIVE):
 vals=[h[n] for n in names];return False if False in vals else None if None in vals else True
def lag(S):
 counts=[0]*64;opps=[0]*64
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not d or d==min(len(a),len(b)):continue
  for k in range(64):
   t=d+k+1
   if t<min(len(a),len(b)):counts[k]+=a[t]==b[t];opps[k]+=1
 bins=[{'count':sum(counts[a:b]),'opportunities':sum(opps[a:b]),'rate':sum(counts[a:b])/sum(opps[a:b]) if sum(opps[a:b]) else None} for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 s=sum(counts[:32]);return {'S2':s,'E8':sum(counts[:8])/s if s else None,'lag_counts':counts,'opportunities':opps,'bins':bins}
def coverage(pt):
 totals={k:0 for k in (16,24,32)};denom=0
 for a,b in itertools.permutations(pt,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)));x=bytes(a[d:]);y=bytes(b[d:]);denom+=len(x)
  for k in totals:
   marks=bytearray(len(x))
   for i in range(len(x)-k+1):
    if x[i:i+k] in y:marks[i:i+k]=b'\1'*k
   totals[k]+=sum(marks)
 return {str(k):{'covered':n,'denominator':denom,'rate':n/denom if denom else None} for k,n in totals.items()}
def graph(S,H,nodecap=20000000):
 adj=collections.defaultdict(list);maps=[];extra=[];offsets=collections.defaultdict(set)
 for h in H:
  f=dict(h['arrows']);maps.append(f);extra.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS);offsets[h['i'],h['j']].add(h['offset']);idx=2*(len(maps)-1)
  adj[h['i']].append((h['j'],h['start'],h['end'],h['offset'],f,idx));adj[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},idx+1))
 nc=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if extra[i] or extra[j]:
    nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 support=conflicts=0
 for a,edges in adj.items():
  for b,l,h,d,f,_ in edges:
   for c,l2,h2,d2,g,_ in adj[b]:
    if c==a:continue
    for z,l3,h3,d3,u,_ in adj[c]:
     if z!=a or d+d2+d3:continue
     lo=max(l,l2-d,l3-d-d2);hi=min(h,h2-d,h3-d-d2)
     if hi<=lo:continue
     vals=set(S[a][lo:hi]);bad=sum(u[g[f[x]]]!=x for x in vals);conflicts+=bad
     if bad==0:support=max(support,len(vals))
 count=nodes=0;unknown=False
 for root in range(len(S)):
  stack=[(e,{root,e[0]},e[3],e[1],e[2],e[5],1) for e in adj[root] if e[0]>root]
  while stack and count<70:
   e,seen,delta,lo,hi,first,depth=stack.pop();nodes+=1
   if nodes>nodecap:unknown=True;break
   for v in adj[e[0]]:
    dest,l,h,d,f,idx=v
    if idx==(e[5]^1):continue
    l=max(lo,l-delta);h=min(hi,h-delta)
    if l>=h:continue
    if dest==root:
     if depth+1<=8 and delta+d==0 and first<(idx^1):count+=1
    elif depth+1<8 and dest>root and dest not in seen:stack.append((v,seen|{dest},delta+d,l,h,first,depth+1))
    if count>=70:break
  if unknown or count>=70:break
 status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT'
 g={'passages':len(H),'extras':sum(extra),'closures':count,'noncommuting':nc,'triangle_agreements':support,'max_offsets':max(map(len,offsets.values()),default=0),'triangle_failures':conflicts,'closure_status':status}
 hits={k:None if k=='closures' and unknown else g[k]>=v and (k!='triangle_agreements' or conflicts==0) for k,v in FLOORS.items()}
 return g,hits
def corner(h,stats,names):
 j=joint(h,names);early,late=[b['rate'] for b in stats['bins'][:2]]
 if j is False:return False
 if j is None or early is None or late is None:return None
 return 45<=stats['S2']<=95 and early<=6/144 and late>=8/144
def row(b,c):
 r={k:b[k] for k in ('trial','book','language')};r.update(dose=c['dose'],family='K0');r.update(lag(c['S']));r['graph'],r['hits']=graph(c['S'],c['H']);r['J5']=joint(r['hits']);r['J6']=joint(r['hits'],FLOORS);r['C5']=corner(r['hits'],r,FIVE);r['C6']=corner(r['hits'],r,FLOORS)
 r['tail_count']=sum(len(a)-25 for a in b['nat']);r['selected_count']=sum(c['dose']*(len(a)-25)//100 for a in b['nat']);r['selected_fraction']=r['selected_count']/r['tail_count']
 for name in ('nat','indep'):r['agreement_'+name]=sum(x==y for a,z in zip(c['pt'],b[name]) for x,y in zip(a[25:],z[25:]))/r['tail_count']
 r['coverage']=coverage(c['pt']);return r
