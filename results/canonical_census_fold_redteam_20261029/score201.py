"""Independent measures of synthetic label packets. No target inputs."""
import collections,itertools,math,time,statistics
from independent import lag,marginals
OP=(24,24,24,5,9,5,20,20,20)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
LIMIT={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def pearson(seq,b):
 d=collections.Counter(seq); n=sum(d.values());return b*sum(v*v for v in d.values())/n-n if n else None
def mids(x):
 s=sorted(range(len(x)),key=lambda i:x[i]);r=[0.]*len(x);j=0
 while j<len(s):
  k=j+1
  while k<len(s) and x[s[j]]==x[s[k]]:k+=1
  for i in s[j:k]:r[i]=(j+k-1)/2
  j=k
 return r
def correlation(a,b):
 a=mids(a);b=mids(b);aa=sum(a)/len(a);bb=sum(b)/len(b)
 den=math.sqrt(math.fsum((x-aa)**2 for x in a)*math.fsum((x-bb)**2 for x in b))
 return math.fsum((x-aa)*(y-bb) for x,y in zip(a,b))/den if den else None
def anchored(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def score(S,H):
 b=[set(range(x)) for x in OP];bc=[x.copy() for x in b]
 for h in H:
  bc[h['i']].update(range(h['start'],h['end']));bc[h['j']].update(range(h['other_start'],h['other_end']))
 def vals(mask):return [v for i,s in enumerate(S) for p,v in enumerate(s) if p not in mask[i]]
 def pairs(mask):return [(s[p],s[p+1]) for i,s in enumerate(S) for p in range(len(s)-1) if p not in mask[i] and p+1 not in mask[i]]
 ew=[collections.Counter(v for i,s in enumerate(S) if i%2==side for p,v in enumerate(s) if p not in b[i]) for side in (0,1)]
 cnt=[collections.Counter(s[o:]) for s,o in zip(S,OP)]; ns=[len(s)-o for s,o in zip(S,OP)]; n=sum(ns)
 out={'flatness':pearson(itertools.chain.from_iterable(S),83),'b':pearson(vals(b),83),'bc':pearson(vals(bc),83),'T_b':pearson(pairs(b),6806),'T_bc':pearson(pairs(bc),6806),'EW_b':correlation(*[[c[k] for k in range(83)] for c in ew]),'doubles':sum(x==y for s in S for x,y in zip(s,s[1:])),'C6':83/n*math.fsum(2*(cnt[i][a]-ns[i]/83)*(cnt[j][a]-ns[j]/83) for i in range(len(S)) for j in range(i+1,len(S)) for a in range(83))}
 c,o,cb,ob=lag(S);s2=sum(cb[:4]);m=marginals(cb,ob)
 weights=[ob[0]*14/31,*ob[1:4]];ws=sum(weights)
 D=132*sum((x/s2)*math.log((x/s2)/(w/ws)) for x,w in zip(cb,weights) if x) if s2 and ws and all(weights) else 1000000.
 onsets=[]
 for i,a in enumerate(S):
  for z in S[:i]:
   end=min(len(a),len(z));d=next((p for p in range(end) if a[p]!=z[p]),end)
   if not 0<d<end:continue
   hit=next((k for k in range(1,min(32,end-d-1)+1) if a[d+k]==z[d+k]),None)
   if hit is not None:onsets.append(hit)
 out.update(lag_counts=c,opportunities=o,bins=cb,S2=s2,E8=(cb[0]+cb[1])/s2 if s2 else None,marginals=m,D66=D,P8=sum(x<=8 for x in onsets)/len(onsets) if onsets else None,median_onset=statistics.median(onsets) if onsets else None,pairs_with_returns=len(onsets))
 offsets=collections.defaultdict(set)
 for h in H:offsets[h['i'],h['j']].add(h['offset'])
 maps=[dict(h['arrows']) for h in H];nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   if anchored(H[i]) and anchored(H[j]):continue
   g=maps[j]
   for x in f.keys()&g.keys():
    a=g.get(f[x]);z=f.get(g[x]);nc+=a is not None and z is not None and a!=z
 edges=[];adj=collections.defaultdict(list)
 for i,h in enumerate(H):
  f=maps[i];r={v:k for k,v in f.items()}
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],r,2*i+1)])
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for a in edges:
  for z in adj[a[1]]:
   if z[1]==a[0]:continue
   l=max(a[2],z[2]-a[4]);r=min(a[3],z[3]-a[4])
   if l>=r:continue
   for w in adj[z[1]]:
    if w[1]!=a[0] or a[4]+z[4]+w[4]:continue
    lo=max(l,w[2]-a[4]-z[4]);hi=min(r,w[3]-a[4]-z[4])
    if lo>=hi:continue
    labels=set(S[a[0]][lo:hi]);ag=sum(w[5][z[5][a[5][x]]]==x for x in labels);fail=len(labels)-ag;bad+=fail
    if not fail:best=max(best,ag)
 nodes=0; count=0; started=time.monotonic();unknown=False
 def visit(root,at,seen,offset,lo,hi,first,last,depth):
  nonlocal nodes,count,unknown
  nodes+=1
  if nodes%16384==0 and time.monotonic()-started>10:unknown=True;return
  for e in adj[at]:
   if e[6]==(last^1):continue
   left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
   if left>=right:continue
   steps=depth+1;shift=offset+e[4]
   if e[1]==root:
    if 2<=steps<=8 and not shift and first<(e[6]^1):count+=1
   elif steps<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},shift,left,right,first,e[6],steps)
   if unknown or count>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or count>=69:break
  if unknown or count>=69:break
 out.update(passages=len(H),extras=sum(not anchored(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
 out['hits']={k:(None if k=='closures' and unknown and count<v else out[k]>=v) for k,v in LIMIT.items()};out['hits']['triangle_agreements']=out['hits']['triangle_agreements'] and bad==0
 out['joint']=False if False in out['hits'].values() else None if None in out['hits'].values() else True
 return out
def physical(packet):
 k=packet['key']; typ=k.get('id',packet['id']); result=[]
 for ciphertext in packet['S']:
  # A label-to-site representation scatters each face along the inverse pull.
  location={label:site for site,label in enumerate(k['deck'])};history=[];recent=[];pending=[-1]*4;plain=[]
  for face in ciphertext:
   sites=list(k['read'])
   if typ=='TS4':
    for sym in history:sites=[k['fast'][sym][p] for p in sites]
   blocked=recent if typ=='HG4' else recent[-1:]
   for item in blocked:
    if location[item] in sites:
     empty=next(p for p in range(83) if p not in sites and all(location[z]!=p for z in blocked)); other=next(z for z,p in location.items() if p==empty); location[item],location[other]=empty,location[item]
   sym=sites.index(location[face]);plain.append(sym)
   pull=k['S'] if typ=='D4' else k['actions'][sym]
   inverse={old:new for new,old in enumerate(pull)};location={face:inverse[p] for face,p in location.items()}
   if typ=='D4':
    old=pending.pop(0);pending.append(sym)
    if old>=0:
     for x,y in k['pairs'][old]:location={face:y if p==x else x if p==y else p for face,p in location.items()}
   history=(history+[sym])[-4:];recent=(recent+[face])[-4:]
  result.append(plain)
 return result

def lag_second(S):
 c=[0]*64;o=[0]*64
 for i,a in enumerate(S):
  for b in S[:i]:
   end=min(len(a),len(b)); diffs=[p for p in range(end) if a[p]!=b[p]]
   if not diffs or not diffs[0]:continue
   d=diffs[0]
   for pos in range(d+1,min(d+65,end)):o[pos-d-1]+=1;c[pos-d-1]+=a[pos]==b[pos]
 return c,o
def marginal_second(count,opportunity):
 c=count[:4];o=opportunity[:4];total=sum(c)
 if not total or min(o)<=0:return [None]*4
 x=(2.5,6.5,12.5,24.5);y=[math.log((n+.5)/d) for n,d in zip(c,o)];w=sum(o)
 sx=sum(a*b for a,b in zip(x,o));sy=sum(a*b for a,b in zip(y,o));sxx=sum(a*a*b for a,b in zip(x,o));sxy=sum(a*b*d for a,b,d in zip(x,y,o));slope=(sxy-sx*sy/w)/(sxx-sx*sx/w)
 a=sum(c[1:]);b=sum(c[1:3]);early=(c[0]/o[0])/(a/sum(o[1:])) if a else None;flat=(c[3]/o[3])/(b/sum(o[1:3])) if b else None
 ratio=None if early is None or flat is None else early/flat if flat else math.inf if early>0 else None
 return [c[0]/total,c[3]/total,slope,ratio]
