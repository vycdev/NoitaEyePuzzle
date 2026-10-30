"""Independent packet reductions and language/book standardized summaries."""
import collections,itertools,math
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
THRESH={'passages':18,'extras':13,'offsets':4,'closures':69,'noncommuting':119,'triangles':25}
def lag(S):
 hits=[0]*64; opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; n=min(len(a),len(b)); d=next((k for k in range(n) if a[k]!=b[k]),n)
   if d==0 or d==n:continue
   for k in range(64):
    t=d+1+k
    if t<n:opp[k]+=1;hits[k]+=int(a[t]==b[t])
 s=sum(hits[:32]); rates=[sum(hits[a:b])/sum(opp[a:b]) if sum(opp[a:b]) else None for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 return dict(S2=s,E8=sum(hits[:8])/s if s else None,lag_counts=hits,opportunities=opp,occupancy=rates)
def graph(S,H,limit=20000000):
 arrows=[dict(h['arrows']) for h in H];extra=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS for h in H];offsets=collections.defaultdict(set);adj=collections.defaultdict(list)
 for k,h in enumerate(H):
  a,b=h['i'],h['j'];offsets[a,b].add(h['offset']);f=arrows[k]
  adj[a].append((b,h['start'],h['end'],h['offset'],f,2*k));adj[b].append((a,h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in f.items()},2*k+1))
 nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if extra[i] or extra[j]:
   a,b=arrows[i],arrows[j]
   nc+=sum(a[b[x]]!=b[a[x]] for x in a.keys() & b.keys() if b[x] in a and a[x] in b)
 agree=conflicts=0
 for a in range(len(S)):
  for b,l1,u1,d1,f,e in adj[a]:
   for c,l2,u2,d2,g,e2 in adj[b]:
    if c==a:continue
    for v,l3,u3,d3,h,e3 in adj[c]:
     if v!=a or d1+d2+d3:continue
     lo=max(l1,l2-d1,l3-d1-d2);hi=min(u1,u2-d1,u3-d1-d2)
     if lo>=hi:continue
     checks=[h[g[f[x]]]==x for x in set(S[a][lo:hi])];conflicts+=checks.count(False)
     if all(checks):agree=max(agree,len(checks))
 found=nodes=0;unknown=False
 def visit(root,node,seen,shift,lo,hi,first,prev,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>limit:unknown=True;return
  for dst,l,u,d,_,eid in adj[node]:
   if eid==(prev^1):continue
   low=max(lo,l-shift);high=min(hi,u-shift)
   if low>=high:continue
   if dst==root:
    if depth+1<=8 and shift+d==0 and first<(eid^1):found+=1
   elif depth+1<8 and dst>root and dst not in seen:visit(root,dst,seen|{dst},shift+d,low,high,first,eid,depth+1)
   if unknown or found>=70:return
 for root in range(len(S)):
  for dst,l,u,d,_,eid in adj[root]:
   if dst>root:visit(root,dst,{root,dst},d,l,u,eid,eid,1)
   if unknown or found>=70:break
  if unknown or found>=70:break
 return dict(passages=len(H),extras=sum(extra),offsets=max(map(len,offsets.values()),default=0),closures=found,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT',noncommuting=nc,triangles=agree,conflicts=conflicts)
def decisions(g,l):
 hits={k:g[k]>=v for k,v in THRESH.items()};hits['triangles'] &= g['conflicts']==0
 if g['closure_status']=='UNKNOWN' or (g['closure_status']=='AT_LEAST' and not hits['closures']):hits['closures']=False
 five=all(v for k,v in hits.items() if k!='offsets');six=five and hits['offsets'];o=l['occupancy'];corner=six and 45<=l['S2']<=95 and o[0] is not None and o[1] is not None and o[0]<=6/144 and o[1]>=8/144
 return dict(hits=hits,five=five,six=six,corner=corner)
def weighted(rows,metric,delete=None):
 groups=collections.defaultdict(list)
 for r in rows:
  if (r['language'],str(r['book']))!=delete:groups[r['language'],str(r['book'])].append(r)
 if not all(any(k[0]==l for k in groups) for l in ('en','fi')):return None
 vals=[]
 for (lang,b),rr in groups.items():
  nbooks=sum(k[0]==lang for k in groups); w=.5/nbooks/len(rr)
  vals.extend((r[metric],w) for r in rr if r[metric] is not None)
 if not vals:return None
 total=sum(w for v,w in vals); ordered=sorted(vals); mean=sum(v*w for v,w in vals)/total
 def q(p):
  acc=0
  for value,w in ordered:
   acc+=w
   if acc>=p*total-1e-14:return value
  return ordered[-1][0]
 return {'mean':mean,'q025':q(.025),'median':q(.5),'q975':q(.975),'observed_weight':total}
