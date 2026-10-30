"""Independent card calculations, no historical scientific modules imported."""
import collections,itertools,math
OPEN=(24,24,24,5,9,5,20,20,20)
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
def ratio(a,b): return a/b if b else ('INF' if a else None)
def rank(v):
 order=sorted(range(len(v)),key=lambda i:v[i]);out=[0.]*len(v);i=0
 while i<len(v):
  j=i+1
  while j<len(v) and v[order[i]]==v[order[j]]:j+=1
  for k in range(i,j):out[order[k]]=(i+j-1)/2
  i=j
 return out
def corr(a,b):
 a=rank(a);b=rank(b);am=sum(a)/len(a);bm=sum(b)/len(b);aa=[x-am for x in a];bb=[x-bm for x in b];d=math.sqrt(sum(x*x for x in aa)*sum(x*x for x in bb));return sum(x*y for x,y in zip(aa,bb))/d if d else None
def flat(c,n,bins): return (bins*sum(x*x for x in c)-n*n)/n if n else None
def masks(S,H,opening):
 m=[set(range(n)) for n in opening];both=[x.copy() for x in m]
 for h in H:
  for i,a,b in ((h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])):both[i].update(range(a,b))
 return m,both
def h_route(S,H,opening=OPEN,mode='loop',fault=None):
 import numpy as np
 from scipy.stats import rankdata
 m,bc=masks(S,H,opening)
 if fault=='wrong_mask':bc=m
 out={};hist_body=None
 for name,mask in [('raw',[set() for _ in S]),('b',m),('bc',bc)]:
  hist=[[0]*83 for _ in S];pairs=collections.Counter()
  for i,seq in enumerate(S):
   for t,x in enumerate(seq):
    if t not in mask[i]:hist[i][x]+=1
    if t and t not in mask[i] and t-1 not in mask[i]:pairs[seq[t-1],x]+=1
  h=[sum(v) for v in zip(*hist)];n=sum(h)
  bins=82 if fault=='wrong_bin' and name=='raw' else 83
  out[{'raw':'flatness','b':'b','bc':'bc'}[name]]=flat(h,n,bins)
  if name!='raw':out['T_'+name]=flat(pairs.values(),sum(pairs.values()),6806)
  e=[sum(hist[i][a] for i in range(0,len(S),2)) for a in range(83)];w=[sum(hist[i][a] for i in range(1,len(S),2)) for a in range(83)]
  if mode=='numpy':
   x=rankdata(e);y=rankdata(w);x=x-x.mean();y=y-y.mean();den=float(np.linalg.norm(x)*np.linalg.norm(y));v=float(x@y/den) if den else None
  else:v=corr(e,w)
  out['EW_'+name]=v
  if name=='b':hist_body=hist
 sizes=[sum(h) for h in hist_body];N=sum(sizes)
 if mode=='numpy':
  h=np.array(hist_body,dtype=float);v=h-np.array(sizes)[:,None]/83;cross=float(np.sum(v.sum(axis=0)**2)-np.sum(v*v))
 else:cross=math.fsum(2*(hist_body[i][a]-sizes[i]/83)*(hist_body[j][a]-sizes[j]/83) for i in range(len(S)) for j in range(i+1,len(S)) for a in range(83))
 out['C6']=83*cross/N if N else None
 hit=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;onsets=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j];d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  if not 0<d<min(len(a),len(b)):continue
  matches=[a[d+k]==b[d+k] for k in range(1,min(65,len(a)-d,len(b)-d))]
  firstpos=next((k for k,x in enumerate(matches) if x),None)
  if firstpos is not None and firstpos<32:onsets.append(firstpos+1)
  for k,x in enumerate(matches):
   opp[k]+=1;hit[k]+=int(x);risk[k]+=int(firstpos is None or k<=firstpos);first[k]+=int(x if fault=='recurrent_first' else k==firstpos)
 c=[sum(hit[a:b]) for a,b in EDGES];o=[sum(opp[a:b]) for a,b in EDGES];total=sum(c[:4]);valid=total and all(o[:4]);out['F_early']=c[0]/total if valid else None;out['F_late']=c[3]/total if valid else None
 slope=None
 if valid:
  x=(2.5,6.5,12.5,24.5);w=o[:4];y=[math.log((c[i]+.5)/w[i]) for i in range(4)];mx=sum(a*b for a,b in zip(x,w))/sum(w);my=sum(a*b for a,b in zip(y,w))/sum(w);slope=sum(w[i]*(x[i]-mx)*(y[i]-my) for i in range(4))/sum(w[i]*(x[i]-mx)**2 for i in range(4))
 out.update(slope=slope,E8=ratio(sum(c[:2]),total),P8=ratio(sum(x<=8 for x in onsets),len(onsets)))
 early=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;late=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
 occ0=c[0]/(144 if fault=='fixed_denominator' else o[0]) if o[0] else 0;occ1=c[1]/(144 if fault=='fixed_denominator' else o[1]) if o[1] else 0
 out.update(first_event_H=ratio(late,early),rise=ratio(occ1,occ0),lag_counts=hit,opportunities=opp,first_counts=first,risk_counts=risk,S2=total,occupancy_1_4=occ0,occupancy_5_8=occ1)
 return out

def structure(S,H,cap=20000000):
 def isae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 maps=[dict(h['arrows']) for h in H];adj=collections.defaultdict(list);edges=[];offsets=collections.defaultdict(set);nc=0
 for i,h in enumerate(H):
  f=maps[i];offsets[h['i'],h['j']].add(h['offset'])
  for j,g in enumerate(maps[:i]):
   if isae(h) and isae(H[j]):continue
   for x in set(f)&set(g):
    if g[x] in f and f[x] in g:nc+=int(f[g[x]]!=g[f[x]])
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)])
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  a,b,lo,hi,d,f,_=e
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]!=0:continue
    l=max(lo,z[2]-d,q[2]-d-z[4]);r=min(hi,z[3]-d,q[3]-d-z[4])
    if l>=r:continue
    labels=set(S[a][l:r]);errors=sum(q[5][z[5][f[x]]]!=x for x in labels);bad+=errors
    if not errors:best=max(best,len(labels))
 count=nodes=0;unknown=False
 for root in range(len(S)):
  stack=[(e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1) for e in reversed(adj[root]) if e[1]>root]
  while stack and count<69:
   at,seen,d,lo,hi,first,last,depth=stack.pop();nodes+=1
   if nodes>cap:unknown=True;break
   more=[]
   for e in adj[at]:
    if e[6]==(last^1):continue
    l=max(lo,e[2]-d);r=min(hi,e[3]-d)
    if l>=r:continue
    if e[1]==root:
     if depth+1<=8 and d+e[4]==0 and first<(e[6]^1):count+=1
     if count>=69:break
    elif depth+1<8 and e[1]>root and e[1] not in seen:more.append((e[1],seen|{e[1]},d+e[4],l,r,first,e[6],depth+1))
   stack.extend(reversed(more))
  if count>=69 or unknown:break
 z={'passages':len(H),'extras':sum(not isae(h) for h in H),'closures':count,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad,'max_offsets':max(map(len,offsets.values()),default=0)}
 z['hits']={f:z[f]>=v and not(f=='closures' and unknown) and not(f=='triangle_agreements' and bad) for f,v in FLOORS.items()};z['joint']=all(z['hits'].values());return z

def predicates(g,h):
 hits={f:g[f]>=v and not(f=='closures' and g['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and g['triangle_failures']) for f,v in FLOORS.items()}
 joint=all(hits.values());corner=joint and 45<=h['S2']<=95 and h['occupancy_1_4']<=6/144 and h['occupancy_5_8']>=8/144
 return hits,joint,corner

def score(p,mode='loop'):
 h=h_route(p['S'],p['H'],mode=mode);g=structure(p['S'],p['H']);h.update(g)
 hits,joint,corner=predicates(g,h);assert hits==g['hits'] and joint==g['joint'];h['group_corner']=corner
 h['doubles']=sum(a==b for s in p['S'] for a,b in zip(s,s[1:]));h.update({k:p[k] for k in ('id','trial','stage','language','book')});return h
