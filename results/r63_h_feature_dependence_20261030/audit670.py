"""Second feature route: dense arrays and linear algebra; literal discovery; iterative graph."""
from base670 import *
import numpy as np,itertools
from scipy.stats import rankdata
OPEN=(24,24,24,5,9,5,20,20,20)
def features(p):
 S=p['S'];mask=np.zeros((9,max(map(len,S))),bool)
 for i,n in enumerate(OPEN):mask[i,:n]=True
 both=mask.copy()
 for h in p['H']:
  both[h['i'],h['start']:h['end']]=True;both[h['j'],h['other_start']:h['other_end']]=True
 out={};body=None
 for name,cut in (('flatness',np.zeros_like(mask)),('b',mask),('bc',both)):
  hist=np.zeros((9,83),dtype=np.int64)
  for i,s in enumerate(S):hist[i]=np.bincount(np.asarray(s)[~cut[i,:len(s)]],minlength=83)
  v=hist.sum(0);n=int(v.sum());out[name]=float(83*(v@v)/n-n) if n else None
  ranks=[rankdata(hist[k::2].sum(0),method='average') for k in (0,1)];a,b=[x-x.mean() for x in ranks];den=np.linalg.norm(a)*np.linalg.norm(b);out[{'flatness':'EW_raw','b':'EW_b','bc':'EW_bc'}[name]]=float(a@b/den) if den else None
  if name=='b':body=hist.copy()
  if name!='flatness':
   pairs=[]
   for i,s in enumerate(S):
    v=np.asarray(s);keep=~(cut[i,:len(s)-1]|cut[i,1:len(s)]);pairs.extend((v[:-1]*83+v[1:])[keep].tolist())
   v=np.bincount(pairs,minlength=83*83);n=int(v.sum());out['T_'+name]=float(6806*(v@v)/n-n) if n else None
 ns=body.sum(1);center=body-ns[:,None]/83;out['C6']=float(83*((center.sum(0)**2).sum()-(center**2).sum())/ns.sum())
 hit=np.zeros((36,64),int);valid=np.zeros_like(hit);which=0;first=np.zeros(64,int);risk=np.zeros(64,int);on=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=np.asarray(S[i]),np.asarray(S[j]);n=min(len(a),len(b));neq=np.flatnonzero(a[:n]!=b[:n]);d=int(neq[0]) if len(neq) else n
   if 0<d<n:
    m=min(64,n-d-1);hit[which,:m]=a[d+1:d+1+m]==b[d+1:d+1+m];valid[which,:m]=1;events=np.flatnonzero(hit[which]);end=int(events[0]) if len(events) else m
    risk[:end+1 if len(events) else m]+=1
    if len(events):first[end]+=1
    if len(events) and end<32:on.append(end)
   which+=1
 h=hit.sum(0);o=valid.sum(0);bins=((0,4),(4,8),(8,16),(16,32));c=np.array([h[a:b].sum() for a,b in bins]);op=np.array([o[a:b].sum() for a,b in bins]);N=int(c.sum());slope=None
 if N and all(op):
  x=np.array([2.5,6.5,12.5,24.5]);y=np.log((c+.5)/op);W=op.sum();X=op@x;Y=op@y;slope=float((W*(op*x@y)-X*Y)/(W*(op*x@x)-X*X))
 early=float(first[:4].sum()/risk[:4].sum()) if risk[:4].sum() else 0;late=float(first[4:8].sum()/risk[4:8].sum()) if risk[4:8].sum() else 0
 out.update(F_early=float(c[0]/N) if N else None,F_late=float(c[3]/N) if N else None,slope=slope,E8=float(c[:2].sum()/N) if N else None,P8=sum(x<8 for x in on)/len(on) if on else None,first_event_H=ratio(late,early),rise=ratio(float(c[1]/op[1]) if op[1] else 0,float(c[0]/op[0]) if op[0] else 0),lag_counts=h.tolist(),opportunities=o.tolist(),first_counts=first.tolist(),risk_counts=risk.tolist(),S2=N)
 return out

def literal(S):
 cuts=[]
 for i,a in enumerate(S):
  ds=[0]
  for b in S[:i]:
   d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   ds.append(d)
  cuts.append(max(ds))
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j]
   for off in range(1-len(a),len(b)):
    lo=max(0,-off,cuts[i],cuts[j]-off);hi=min(len(a),len(b)-off)
    if hi-lo<24:continue
    prev=-1
    for start in range(lo,hi):
     f={};g={};end=start;eq=0
     while end<hi:
      x,y=a[end],b[end+off]
      if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
      f[x]=y;g[y]=x;eq+=x==y;end+=1
     n=end-start
     if end!=prev and n>=24 and 4*eq<=n and n-len(f)>=3:out.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=n,strength=n-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(z) for z in sorted(f.items())]))
     prev=end
 return out

def floors(S,H):
 AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 ae=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 edges=[];nc=0;off=collections.defaultdict(set)
 for k,h in enumerate(H):
  f=dict(h['arrows']);off[h['i'],h['j']].add(h['offset'])
  for old in H[:k]:
   if ae(h) and ae(old):continue
   g=dict(old['arrows'])
   for x in range(83):
    if x in f and x in g and f[x] in g and g[x] in f:nc+=g[f[x]]!=f[g[x]]
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in f.items()},2*k+1)])
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  for z in adj[e[1]]:
   if z[1]==e[0]:continue
   for q in adj[z[1]]:
    if q[1]!=e[0] or e[4]+z[4]+q[4]:continue
    lo=max(e[2],z[2]-e[4],q[2]-e[4]-z[4]);hi=min(e[3],z[3]-e[4],q[3]-e[4]-z[4]);labels=set(S[e[0]][lo:hi]) if hi>lo else set();fail=[x for x in labels if q[5][z[5][e[5][x]]]!=x];bad+=len(fail)
    if not fail:best=max(best,len(labels))
 count=0
 for root in range(9):
  stack=[(e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1) for e in reversed(adj[root]) if e[1]>root]
  while stack and count<69:
   at,seen,d,lo,hi,first,last,depth=stack.pop();more=[]
   for e in adj[at]:
    if e[6]==last^1:continue
    left=max(lo,e[2]-d);right=min(hi,e[3]-d)
    if left>=right:continue
    if e[1]==root:
     if depth+1<=8 and d+e[4]==0 and first<e[6]^1:count+=1
     if count>=69:break
    elif depth+1<8 and e[1]>root and e[1] not in seen:more.append((e[1],seen|{e[1]},d+e[4],left,right,first,e[6],depth+1))
   stack.extend(reversed(more))
  if count>=69:break
 v=dict(passages=len(H),extras=sum(not ae(h) for h in H),max_offsets=max(map(len,off.values()),default=0),closures=count,closure_status='AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad);v['hits']={k:v[k]>=t and not(k=='triangle_agreements' and bad) for k,t in dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25).items()};v['joint']=all(v['hits'].values());return v

def physical(p):
 k=p['key'];n=len(k['deck']);inv=[]
 for action in [k['S'],*k['actions']]:
  assert sorted(action)==list(range(n));z=[0]*n
  for j,x in enumerate(action):z[x]=j
  inv.append(z)
 def run(seq,decode):
  pos=[0]*n
  for j,x in enumerate(k['deck']):pos[x]=j
  queue=[None]*k['d'];history=[];last=None;out=[];guards=selected=0
  for x in seq:
   shift=0 if k['kind']=='K0' else sum(history) if k['kind']=='LF4' else sum(a+1 for a in queue if a is not None)
   sites=[2*((a+shift)%(n//2)) if k['kind']=='RAIL' else k['read'][(shift-a if k['kind']=='LF4' else shift+a)%len(k['read'])] for a in range(len(k['read']))]
   for a,s in enumerate(sites):
    if k['guard'] and last is not None and pos[last]==s:sites[a]=k['spare'];guards+=1
   if decode:a=sites.index(pos[x]);c=x;out.append(a)
   else:a=x;c=pos.index(sites[a]);out.append(c)
   selected+=int(k['guard'] and sites[a]==k['spare']);old=a if not k['d'] else queue.pop(0);move=inv[0 if old is None else old+1];pos=[move[t] for t in pos]
   if k['d']:queue.append(a)
   if k['kind']=='LF4':history=(history+[a])[-3:]
   last=c
  return out,guards,selected
 g=s=0
 for pt,ct in zip(p['pt'],p['S']):
  a,ng,ns=run(pt,False);assert a==ct and run(ct,True)[0]==pt;g+=ng;s+=ns
 assert g==p['guards'] and s==p['selected_guards'];return sum(map(len,p['S']))
def nullcheck(p,parent):
 perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(p['S'],parent['S'])):
  assert collections.Counter(a)==collections.Counter(b);ds=[]
  for j,c in enumerate(parent['S']):
   if j==i:continue
   d=next((k for k,(x,y) in enumerate(zip(b,c)) if x!=y),min(len(b),len(c)));ds.append(d)
  d=max(ds);assert a[:d+1]==b[:d+1] and all(x!=y for x,y in zip(a,a[1:]))
 for h in parent['H']:
  for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):assert p['S'][i][t:t+h['length']]==[perm[x] for x in parent['S'][i][t:t+h['length']]]
