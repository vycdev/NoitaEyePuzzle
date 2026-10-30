"""Own direct count implementation. No producer measurement imports."""
from base670 import *
import itertools,numpy as np
OPEN=(24,24,24,5,9,5,20,20,20);BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
FLOORS=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def mid(v):
 groups=collections.defaultdict(list)
 for i,x in enumerate(v):groups[x].append(i)
 out=[0.]*len(v);n=0
 for x,ix in sorted(groups.items()):
  for i in ix:out[i]=n+(len(ix)+1)/2
  n+=len(ix)
 return out

def rho(a,b):
 a=mid(a);b=mid(b);ma=sum(a)/len(a);mb=sum(b)/len(b);den=math.sqrt(sum((v-ma)**2 for v in a)*sum((v-mb)**2 for v in b))
 return sum((v-ma)*(w-mb) for v,w in zip(a,b))/den if den else None

def feature(p):
 S=p['S'];maps=p['H'];masks=[[set() for s in S],[set(range(n)) for n in OPEN],[set(range(n)) for n in OPEN]]
 for h in maps:
  masks[2][h['i']].update(range(h['start'],h['end']));masks[2][h['j']].update(range(h['other_start'],h['other_end']))
 out={};body=[]
 for mode,mask in enumerate(masks):
  hist=[collections.Counter(x for t,x in enumerate(s) if t not in mask[i]) for i,s in enumerate(S)]
  pooled=sum(hist,collections.Counter());n=sum(pooled.values());out[('flatness','b','bc')[mode]]=(83*sum(v*v for v in pooled.values())-n*n)/n if n else None
  ew=[[sum(hist[i][x] for i in range(k,len(S),2)) for x in range(83)] for k in (0,1)];out[('EW_raw','EW_b','EW_bc')[mode]]=rho(*ew)
  if mode==1:body=hist
  if mode:
   histp=collections.Counter((s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]);n=sum(histp.values());out[('','T_b','T_bc')[mode]]=(6806*sum(v*v for v in histp.values())-n*n)/n if n else None
 ns=list(map(lambda c:sum(c.values()),body));N=sum(ns)
 center=[[c[a]-n/83 for a in range(83)] for c,n in zip(body,ns)]
 out['C6']=83*math.fsum(2*center[i][a]*center[j][a] for i in range(9) for j in range(i+1,9) for a in range(83))/N
 hit=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;on=[]
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)));alive=True;onset=None
  if not 0<d<min(len(a),len(b)):continue
  for k in range(1,min(65,len(a)-d,len(b)-d)):
   eq=a[d+k]==b[d+k];opp[k-1]+=1;hit[k-1]+=eq
   if alive:risk[k-1]+=1
   if eq and alive:first[k-1]+=1;alive=False;onset=k
  if onset is not None and onset<=32:on.append(onset)
 c=[sum(hit[a:b]) for a,b in BINS];o=[sum(opp[a:b]) for a,b in BINS];total=sum(c[:4]);slope=None
 if total and all(o[:4]):
  x=(2.5,6.5,12.5,24.5);y=[math.log((n+.5)/v) for n,v in zip(c,o)];mx=math.fsum(t*w for t,w in zip(x,o))/sum(o[:4]);my=math.fsum(y[i]*o[i] for i in range(4))/sum(o[:4]);slope=math.fsum(o[i]*(x[i]-mx)*(y[i]-my) for i in range(4))/math.fsum(o[i]*(x[i]-mx)**2 for i in range(4))
 e=ratio(sum(first[:4]),sum(risk[:4])) or 0;l=ratio(sum(first[4:8]),sum(risk[4:8])) or 0
 out.update(F_early=ratio(c[0],total),F_late=ratio(c[3],total),slope=slope,E8=ratio(c[0]+c[1],total),P8=ratio(sum(k<=8 for k in on),len(on)),first_event_H=ratio(l,e),rise=ratio(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0),lag_counts=hit,opportunities=opp,first_counts=first,risk_counts=risk,S2=total)
 return out

def graph(S,H):
 maps=[dict(h['arrows']) for h in H];nc=0;adj=collections.defaultdict(list);edges=[];offsets=collections.defaultdict(set)
 for i,h in enumerate(H):
  f=maps[i];offsets[h['i'],h['j']].add(h['offset'])
  for j,g in enumerate(maps[:i]):
   if all((x['i'],x['j'],x['start'],x['other_start'],x['length']) in AE for x in (h,H[j])):continue
   for x in f.keys()&g.keys():
    if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
  for e in ((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)):edges.append(e);adj[e[0]].append(e)
 best=bad=0
 for a,b,s,t,d,f,code in edges:
  for z in adj[b]:
   if not a<b<z[1]:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]:continue
    lo=max(s,z[2]-d,q[2]-d-z[4]);hi=min(t,z[3]-d,q[3]-d-z[4]);labels=set(S[a][lo:hi]) if lo<hi else set();fails=sum(q[5][z[5][f[x]]]!=x for x in labels);bad+=6*fails
    if not fails:best=max(best,len(labels))
 closures=nodes=0
 def walk(root,at,visited,delta,lo,hi,first,last,depth):
  nonlocal closures,nodes
  nodes+=1
  if nodes>20000000:raise RuntimeError('graph cap')
  for _,b,s,t,d,f,code in adj[at]:
   if code==(last^1):continue
   low=max(lo,s-delta);high=min(hi,t-delta)
   if low>=high:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):closures+=1
   elif depth+1<8 and b>root and b not in visited:walk(root,b,visited|{b},delta+d,low,high,first,code,depth+1)
   if closures>=69:return
 for root in range(9):
  for _,b,s,t,d,f,code in adj[root]:
   if b>root:walk(root,b,{root,b},d,s,t,code,code,1)
   if closures>=69:break
  if closures>=69:break
 out=dict(passages=len(H),extras=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),closures=closures,closure_status='AT_LEAST' if closures>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad,max_offsets=max(map(len,offsets.values()),default=0));out['hits']={k:out[k]>=v and not(k=='triangle_agreements' and bad) for k,v in FLOORS.items()};out['joint']=all(out['hits'].values());return out

def corner(f,g):return g['joint'] and 45<=f['S2']<=95 and sum(f['lag_counts'][:4])/sum(f['opportunities'][:4])<=6/144 and sum(f['lag_counts'][4:8])/sum(f['opportunities'][4:8])>=8/144

def recount(p):
 z={k:p[k] for k in ('id','trial','language','book','control')};z.update(feature(p));z.update(graph(p['S'],p['H']));z['group_corner']=corner(z,z);return z

# Same integer definition, serial compiled implementation; old expression retained
# for audit and exact pilot comparison, without producer reducer imports.
python_graph=graph
from graph670 import fastgraph as graph
python_feature=feature
from cardcounts670 import fastfeature as feature
