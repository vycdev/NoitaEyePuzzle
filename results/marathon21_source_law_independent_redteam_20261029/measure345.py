#!/usr/bin/env python3
"""Independent synthetic-packet analysis and physical state replay."""
from collections import Counter,defaultdict
from itertools import combinations,chain
import math,statistics
OPEN=(24,24,24,5,9,5,20,20,20)
SIZES=(98,102,117,101,136,123,118,119,113)
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
EXEMPT={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
TARGET={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293,'F_early':.06060606060606061,'F_late':.5151515151515151,'log_rate_slope':.010473108393564188,'R_early_over_R_flat':.4958886780518659}
def prefix(x,y):
 for i,(a,b) in enumerate(zip(x,y)):
  if a!=b:return i
 return min(len(x),len(y))
def returns(S):
 hits=[0]*64; opp=[0]*64; histogram=Counter(); witnesses=[]
 for i,j in combinations(range(len(S)),2):
  x,y=S[i],S[j]; d=prefix(x,y); end=min(len(x),len(y)); start=None
  for t in range(d+1,end+1):
   eq=t<end and x[t]==y[t]
   if t<end and d>0 and t-d<=64:
    opp[t-d-1]+=1;hits[t-d-1]+=eq
   if eq and start is None:start=t
   if not eq and start is not None:
    length=t-start;histogram[length]+=1
    if length>=13:witnesses.append(dict(i=i,j=j,divergence=d,start=start,end=t,length=length))
    start=None
  # d == end (no divergence) has no post-divergence observations.
 bins=((0,4),(4,8),(8,16),(16,32),(32,64)); c=[sum(hits[a:b]) for a,b in bins]; o=[sum(opp[a:b]) for a,b in bins]; N=sum(c[:4]); marginal=[None]*4
 if N and all(o[:4]):
  xs=[2.5,6.5,12.5,24.5];ys=[math.log((v+.5)/w) for v,w in zip(c[:4],o[:4])];W=sum(o[:4]);mx=sum(w*x for w,x in zip(o,xs))/W;my=sum(w*y for w,y in zip(o,ys))/W
  slope=sum(w*(x-mx)*(y-my) for w,x,y in zip(o,xs,ys))/sum(w*(x-mx)**2 for w,x in zip(o,xs))
  near=sum(c[1:3])/sum(o[1:3]);plateau=sum(c[1:4])/sum(o[1:4]); early=(c[0]/o[0])/plateau if plateau else None;flat=(c[3]/o[3])/near if near else None
  ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
  marginal=[c[0]/N,c[3]/N,slope,ratio]
 return dict(S2=N,E8=sum(hits[:8])/N if N else None,lag_counts=hits,opportunities=opp,counts=c,bin_opportunities=o,marginals=marginal,run_histogram=dict(sorted(histogram.items())),Lmax=max(histogram,default=0),run13=bool(witnesses),runs=witnesses)
def flatness(seq,k):
 counts=Counter(seq);n=sum(counts.values());return (k*sum(x*x for x in counts.values())-n*n)/n if n else None
def ranks(a):
 return [sum(v<x for v in a)+(sum(v==x for v in a)-1)/2 for x in a]
def scalar(S,H):
 basic=[set(range(n)) for n in OPEN]; masked=[x.copy() for x in basic]
 for h in H:
  for i,b,e in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:masked[i].update(range(b,e))
 def lab(mask):return (v for i,row in enumerate(S) for t,v in enumerate(row) if t not in mask[i])
 def pairs(mask):return ((row[t],row[t+1]) for i,row in enumerate(S) for t in range(len(row)-1) if t not in mask[i] and t+1 not in mask[i])
 hist=[Counter(row[n:]) for row,n in zip(S,OPEN)]; ns=[len(row)-n for row,n in zip(S,OPEN)]; cross=math.fsum(2*(hist[i][a]-ns[i]/83)*(hist[j][a]-ns[j]/83) for i,j in combinations(range(9),2) for a in range(83));
 e=ranks([sum(hist[i][a] for i in range(0,9,2)) for a in range(83)]);w=ranks([sum(hist[i][a] for i in range(1,9,2)) for a in range(83)]);em=sum(e)/83;wm=sum(w)/83; den=math.sqrt(sum((v-em)**2 for v in e)*sum((v-wm)**2 for v in w));rho=sum((a-em)*(b-wm) for a,b in zip(e,w))/den if den else None
 return dict(flatness=flatness(chain.from_iterable(S),83),b=flatness(lab(basic),83),bc=flatness(lab(masked),83),T_b=flatness(pairs(basic),6806),T_bc=flatness(pairs(masked),6806),EW_b=rho,C6=83*cross/sum(ns),doubles=sum(a==b for row in S for a,b in zip(row,row[1:])))
def structure(S,H):
 def exempt(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXEMPT
 maps=[dict(h['arrows']) for h in H]; nc=0
 for i,j in combinations(range(len(H)),2):
  if exempt(H[i]) and exempt(H[j]):continue
  f,g=maps[i],maps[j]
  for a in f.keys() & g.keys():
   if g[a] in f and f[a] in g:nc+=f[g[a]]!=g[f[a]]
 adj=defaultdict(list);edges=[]; offsets=defaultdict(set)
 for i,h in enumerate(H):
  a,b=h['i'],h['j'];f=maps[i];d=h['offset'];offsets[a,b].add(d)
  for edge in [(a,b,h['start'],h['end'],d,f,2*i),(b,a,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*i+1)]:edges.append(edge);adj[edge[0]].append(edge)
 best=bad=0
 for a,b,start,end,delta,f,code in edges:
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or delta+z[4]+q[4]:continue
    lo=max(start,z[2]-delta,q[2]-delta-z[4]);hi=min(end,z[3]-delta,q[3]-delta-z[4])
    if lo>=hi:continue
    same=fail=0
    for v in set(S[a][lo:hi]):
     if q[5][z[5][f[v]]]==v:same+=1
     else:fail+=1
    bad+=fail
    if not fail:best=max(best,same)
 count=nodes=0;capped=False
 def walk(root,at,seen,shift,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>20000000:capped=True;return
  for a,b,s,t,d,f,code in adj[at]:
   if code==last^1:continue
   left=max(lo,s-shift);right=min(hi,t-shift)
   if left>=right:continue
   if b==root:
    if depth+1<=8 and shift+d==0 and first<(code^1):count+=1
   elif depth+1<8 and b>root and b not in seen:walk(root,b,seen|{b},shift+d,left,right,first,code,depth+1)
   if capped or count>=69:return
 for root in range(9):
  for edge in adj[root]:
   a,b,s,t,d,f,code=edge
   if b>root:walk(root,b,{root,b},d,s,t,code,code,1)
   if capped or count>=69:break
  if capped or count>=69:break
 vals=dict(passages=len(H),extras=sum(not exempt(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,noncommuting=nc,triangle_agreements=best,triangle_failures=bad,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT')
 vals['hits']={k:vals[k]>=v and not(k=='closures' and capped) and not(k=='triangle_agreements' and bad) for k,v in FLOORS.items()};return vals
def physical(q):
 key=q['key']; n=len(key['deck']); read=key['read']; acts=key['actions']; A=len(read); assert sorted(key['deck'])==list(range(n)) and len(set(read))==A
 inverse=[]
 for act in acts:
  assert sorted(act)==list(range(n)); inv=[0]*n
  for i,v in enumerate(act):inv[v]=i
  inverse.append(inv)
 spare=next(i for i in range(n) if i not in read); traces=[];totalguards=0
 for pt,ct in zip(q['pt'],q['S']):
  pos=[0]*n
  for i,v in enumerate(key['deck']):pos[v]=i
  h=[0,0,0];last=None;row=[]
  for a,c in zip(pt,ct):
   sites=read if key['id']!='LF4' else [read[(sum(h)-i)%A] for i in range(A)]; view=pos.copy()
   guard=last is not None and pos[last] in sites
   if guard:
    other=pos.index(spare);view[last],view[other]=spare,pos[last]
   assert view[c]==sites[a] and sites.index(view[c])==a and c!=last
   row.append(dict(pos=pos.copy(),last=last,plain=a,cipher=c,guard=guard,history=h.copy(),guard_changed=bool(guard and pos[last]==sites[a])));totalguards+=guard
   pos=[inverse[a][p] for p in pos];last=c
   if key['id']=='LF4':h=h[1:]+[a]
  assert len(pt)==len(ct);traces.append(row)
 universal=all(all(acts[a][r]!=read[a] for r in read) for a in range(A)) if key['id']=='CG8' else None
 return traces,totalguards,universal
def run_states(q,traces,runs):
 out=[]
 for run in runs:
  i,j,s,e=run['i'],run['j'],run['start'],run['end'];states=[]
  for t in range(e):
   x,y=traces[i][t],traces[j][t];support=sum(a!=b for a,b in zip(x['pos'],y['pos']))
   if t>=s:states.append(dict(t=t,support=support,plaintext_equal=x['plain']==y['plain'],last_equal=x['last']==y['last'],last_left=x['last'],last_right=y['last'],history_left=x['history'],history_right=y['history'],guard_left=x['guard'],guard_right=y['guard'],guard_changed_left=x['guard_changed'],guard_changed_right=y['guard_changed']))
  pre=[sum(a!=b for a,b in zip(traces[i][t]['pos'],traces[j][t]['pos'])) for t in range(s)]
  out.append({**run,'onset_support':states[0]['support'],'prior_max_support':max(pre,default=0),'ever_unequal_before':any(pre),'states':states})
 return out
def verify_null(q,parent):
 S=q['S'];P=q['null_receipt']['P']; assert sorted(P)==list(range(83))
 for i in range(9):
  assert Counter(S[i])==Counter(parent['S'][i]);assert S[i][:OPEN[i]+1]==parent['S'][i][:OPEN[i]+1];assert all(a!=b for a,b in zip(S[i],S[i][1:]))
 for h in parent['H']:
  for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:
   for t in range(h['length']):assert S[i][start+t]==P[parent['S'][i][start+t]]
def score(q):
 S=q['S'];r=returns(S);r.update(scalar(S,q['H']));r.update(structure(S,q['H']));
 for k,v in zip(('F_early','F_late','log_rate_slope','R_early_over_R_flat'),r['marginals']):r[k]=v
 r['mask']=[a==b for a,b in zip(S[0][:49],S[1][:49])]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 return r
def summarize(scores):
 d={}
 for k,target in TARGET.items():
  v=sorted(s[k] for s in scores if s[k] is not None);n=len(v);lo=v[max(0,math.ceil(.025*n)-1)] if n else None;hi=v[math.ceil(.975*n)-1] if n else None
  d[k]=dict(n=n,missing=len(scores)-n,median=statistics.median(v) if n else None,central95=[lo,hi],eye=target,inside=bool(n and lo<=target<=hi))
 def dist(k):
  v=sorted(s[k] for s in scores if s[k] is not None);n=len(v)
  return dict(n=n,missing=len(scores)-n,median=statistics.median(v) if n else None,central95=[v[max(0,math.ceil(.025*n)-1)],v[math.ceil(.975*n)-1]] if n else None)
 hist=Counter()
 for s in scores:hist.update(s['run_histogram'])
 return dict(n=len(scores),six_floors={k:sum(s['hits'][k] for s in scores) for k in FLOORS},doubles=sum(s['doubles'] for s in scores),coverage_items=d,coverage_count=sum(x['inside'] for x in d.values()),E8=dist('E8'),S2=dist('S2'),b=d['b'],C6=dist('C6'),run13=sum(s['run13'] for s in scores),mask=sum(s['mask'] for s in scores),Lmax=max((s['Lmax'] for s in scores),default=0),run_histogram=dict(sorted(hist.items())))
