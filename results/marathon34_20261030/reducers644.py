"""Specification reducers: production uses pinned card scalars; audit uses separate loops.
Positive infinity is serialized as INF; 0/0 is missing. No published targets here.
"""
import collections,itertools,math,statistics
OPEN=(24,24,24,5,9,5,20,20,20)
H_ORDER=('flatness','b','bc','T_b','T_bc','EW_raw','EW_b','EW_bc','C6','F_early','F_late','slope','E8','P8','first_event_H','rise')
RARE=('Lmax','N4','N8','RF','R','J','M','pair01','pair34','selected_pair')
def ratio(a,b):return a/b if b else ('INF' if a else None)
def number(x):return math.inf if x=='INF' else x

def masks(S,H,opening=OPEN):
 b=[set(range(n)) for n in opening];bc=[s.copy() for s in b]
 for h in H:
  bc[h['i']].update(range(h['start'],h['end']));bc[h['j']].update(range(h['other_start'],h['other_end']))
 return b,bc

def primary(S,H,C,opening=OPEN):
 # The original scalar/marginal/lag definitions are retained without target use.
 if tuple(opening)==OPEN and len(S)==9:z=C.scalar_count(S,H)
 else:
  b,bc=masks(S,H,opening);z={}
  for name,mask in [('flatness',[set() for _ in S]),('b',b),('bc',bc)]:z[name]=C.flat([x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]],83)
  for name,mask in [('T_b',b),('T_bc',bc)]:z[name]=C.flat([(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]],6806)
  body=[collections.Counter(s[n:]) for s,n in zip(S,opening)];ns=[len(s)-n for s,n in zip(S,opening)];N=sum(ns)
  cross=sum(2*(body[i][a]-ns[i]/83)*(body[j][a]-ns[j]/83) for i in range(len(S)) for j in range(i+1,len(S)) for a in range(83));z['C6']=83*cross/N if N else None
 b,bc=masks(S,H,opening)
 for name,mask in [('EW_raw',[set() for _ in S]),('EW_b',b),('EW_bc',bc)]:
  hist=[[0]*83 for _ in (0,1)]
  for i,seq in enumerate(S):
   for t,x in enumerate(seq):
    if t not in mask[i]:hist[i%2][x]+=1
  a,c=map(C.midrank,hist);ma=sum(a)/83;mc=sum(c)/83;den=math.sqrt(sum((x-ma)**2 for x in a)*sum((x-mc)**2 for x in c));z[name]=sum((x-ma)*(y-mc) for x,y in zip(a,c))/den if den else None
 lc=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;runs=[];paircounts={};onsets=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,c=S[i],S[j];d=C.lcp(a,c);alive=True;run=0;first32=None;cnt=0
  for lag in range(1,66):
   valid=lag<=64 and 0<d<min(len(a),len(c)) and d+lag<min(len(a),len(c));hit=valid and a[d+lag]==c[d+lag]
   if valid:
    opp[lag-1]+=1;lc[lag-1]+=hit
    if alive:risk[lag-1]+=1
   if hit:
    if alive:first[lag-1]+=1;alive=False
    if lag<=32 and first32 is None:first32=lag
    run+=1;cnt+=int(lag<=32)
   elif run:runs.append(run);run=0
  if first32 is not None:onsets.append(first32)
  paircounts[i,j]=cnt
 counts=[sum(lc[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))];op=[sum(opp[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 marg=C.marginals(counts,op);z.update(F_early=marg[0],F_late=marg[1],slope=marg[2],E8=ratio(sum(lc[:8]),sum(lc[:32])),P8=ratio(sum(x<=8 for x in onsets),len(onsets)),first_event_H=ratio(ratio(sum(first[4:8]),sum(risk[4:8])) or 0,ratio(sum(first[:4]),sum(risk[:4])) or 0),rise=ratio(counts[1]/op[1] if op[1] else 0,counts[0]/op[0] if op[0] else 0))
 # The event numerator is the conditional hazard in bins 5..8 versus1..4.
 z.update(Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF=ratio(sum(x for x in runs if x>=2),sum(lc)),pair01=paircounts.get((0,1),0),pair34=paircounts.get((3,4),0),selected_pair=max(paircounts.values(),default=0),lag_counts=lc,opportunities=opp,first_counts=first,risk_counts=risk)
 z['R'],z['J'],z['M']=repeat_map(S,H)
 return z

def repeat_map(S,H):
 # Positions enter only through detected aligned passages, never equal labels.
 nodes=[(i,t) for i,s in enumerate(S) for t in range(len(s))];p={n:n for n in nodes}
 def find(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 for h in H:
  for t in range(h['length']):
   a=find((h['i'],h['start']+t));b=find((h['j'],h['other_start']+t));p[a]=b
 sizes=collections.Counter(find(x) for x in nodes);v=[x for x in sizes.values() if x>1];R=sum(v);J=len(v);return R,J,R-J

def independent(S,H,opening=OPEN):
 """Dense histograms, rank formula, linear normal equations and pair-wise scans."""
 import numpy as np
 from scipy.stats import rankdata
 exc=[set(range(n)) for n in opening];cut=[x.copy() for x in exc]
 for h in H:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):cut[i].add(t)
 out={};body=[]
 for name,mask in [('flatness',[set() for _ in S]),('b',exc),('bc',cut)]:
  h=np.zeros((len(S),83),dtype=np.int64)
  for i,seq in enumerate(S):
   for t,x in enumerate(seq):
    if t not in mask[i]:h[i,x]+=1
  v=h.sum(axis=0);n=int(v.sum());out[name]=float(83*np.dot(v,v)/n-n) if n else None
  ev=h[::2].sum(axis=0);wv=h[1::2].sum(axis=0);a=rankdata(ev);b=rankdata(wv);a-=a.mean();b-=b.mean();den=float(np.linalg.norm(a)*np.linalg.norm(b));out[{'flatness':'EW_raw','b':'EW_b','bc':'EW_bc'}[name]]=float(a@b/den) if den else None
  if name=='b':body=h.copy()
 for name,mask in [('T_b',exc),('T_bc',cut)]:
  hist=np.zeros((83,83),dtype=np.int64)
  for i,seq in enumerate(S):
   for t in range(1,len(seq)):
    if t not in mask[i] and t-1 not in mask[i]:hist[seq[t-1],seq[t]]+=1
  n=int(hist.sum());out[name]=float(6806*np.sum(hist*hist)/n-n) if n else None
 ns=body.sum(axis=1);center=body-ns[:,None]/83;cross=float(np.sum(center.sum(axis=0)**2)-np.sum(center*center));out['C6']=83*cross/int(ns.sum()) if ns.sum() else None
 hit=np.zeros(64,dtype=int);opp=np.zeros(64,dtype=int);fc=np.zeros(64,dtype=int);risk=np.zeros(64,dtype=int);first32=[];runs=[];paircounts=[]
 for j in range(len(S)):
  for i in range(j):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   v=[a[d+k]==b[d+k] for k in range(1,min(65,len(a)-d,len(b)-d))] if 0<d<min(len(a),len(b)) else []
   for k,value in enumerate(v):hit[k]+=value;opp[k]+=1
   ix=next((k for k,x in enumerate(v) if x),None)
   if ix is not None:
    fc[ix]+=1;risk[:ix+1]+=1
    if ix<32:first32.append(ix+1)
   else:risk[:len(v)]+=1
   lens=[len(list(g)) for val,g in itertools.groupby(v) if val];runs.extend(lens);paircounts.append(((i,j),sum(v[:32])))
 c=[int(hit[a:b].sum()) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))];o=[int(opp[a:b].sum()) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))];N=sum(c[:4]);slope=None
 if N and all(o[:4]):
  W=sum(o[:4]);X=sum(w*x for w,x in zip(o,(2.5,6.5,12.5,24.5)));Y=sum(o[k]*math.log((c[k]+.5)/o[k]) for k in range(4));XX=sum(o[k]*(2.5,6.5,12.5,24.5)[k]**2 for k in range(4));XY=sum(o[k]*(2.5,6.5,12.5,24.5)[k]*math.log((c[k]+.5)/o[k]) for k in range(4));slope=(W*XY-X*Y)/(W*XX-X*X)
 e=int(fc[:4].sum())/int(risk[:4].sum()) if risk[:4].sum() else 0;l=int(fc[4:8].sum())/int(risk[4:8].sum()) if risk[4:8].sum() else 0
 out.update(F_early=c[0]/N if N else None,F_late=c[3]/N if N else None,slope=slope,E8=sum(c[:2])/N if N else None,P8=sum(x<=8 for x in first32)/len(first32) if first32 else None,first_event_H=ratio(l,e),rise=ratio(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0),Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF=ratio(sum(x for x in runs if x>=2),int(hit.sum())),lag_counts=hit.tolist(),opportunities=opp.tolist(),first_counts=fc.tolist(),risk_counts=risk.tolist(),**{('pair01' if ij==(0,1) else 'pair34'):v for ij,v in paircounts if ij in ((0,1),(3,4))},selected_pair=max((v for _,v in paircounts),default=0))
 # Independent BFS over passage edges.
 adj=collections.defaultdict(set)
 for h in H:
  for a,b in zip(range(h['start'],h['end']),range(h['other_start'],h['other_end'])):adj[h['i'],a].add((h['j'],b));adj[h['j'],b].add((h['i'],a))
 seen=set();sizes=[]
 for node in adj:
  if node in seen:continue
  todo=[node];seen.add(node);size=0
  while todo:
   x=todo.pop();size+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  sizes.append(size)
 out.update(R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes));return out

def compare(a,b,fields=(*H_ORDER,*RARE,'lag_counts','opportunities','first_counts','risk_counts')):
 for f in fields:
  x,y=a[f],b[f]
  if isinstance(x,(int,float)) and isinstance(y,(int,float)):assert math.isclose(x,y,rel_tol=2e-10,abs_tol=2e-9),(f,x,y)
  else:assert x==y,(f,x,y)
