"""Independent Python tagged-word path, spans, physical replay and reducers."""
import hashlib,json,math,itertools as it
from collections import Counter,defaultdict
import counters
from physical_base import verify as physical
OPEN=[24,24,24,5,9,5,20,20,20]
MASK=2**32-1

def require(q,msg):
 if not q:raise ValueError(msg)
class RNG:
 def __init__(self,trial,id):
  tags=json.dumps([370000000,'block-null',trial,id],separators=(',',':')).encode();self.s=int.from_bytes(hashlib.sha256(tags).digest()[:4],'little');self.calls=[]
 def below(self,n):
  self.s=(self.s+0x6D2B79F5)&MASK;t=((self.s^(self.s>>15))*(1|self.s))&MASK;t^=(t+((t^(t>>7))*(61|t)&MASK))&MASK;word=(t^(t>>14))&MASK
  v=word*n//2**32;self.calls.append([n,v]);return v

def metadata(p):
 S=p['S'];B=[set() for _ in S]
 for h in p['H']:
  i,j,s,t,n=h['i'],h['j'],h['start'],h['other_start'],h['length']
  require(0<=i<j<9 and n>=24 and h['end']==s+n and h['other_end']==t+n and h['offset']==t-s,'H schema')
  require(0<=s<=len(S[i])-n and 0<=t<=len(S[j])-n,'H endpoint')
  arrows=dict(h['arrows']);require(len(arrows)==len(h['arrows']) and len(set(arrows.values()))==len(arrows),'H arrows bijection')
  require(dict(zip(S[i][s:s+n],S[j][t:t+n]))==arrows,'H arrows')
  require(all(arrows[a]==b for a,b in zip(S[i][s:s+n],S[j][t:t+n])),'H kernel')
  B[i].update(range(s,s+n));B[j].update(range(t,t+n))
 M={S[i][t] for i,b in enumerate(B) for t in b if t<=OPEN[i]};U={S[i][t] for i,b in enumerate(B) for t in b}
 return B,M,U

def path(p,horizon,cap):
 S=p['S'];B,M,U=metadata(p);hist=[Counter(s) for s in S];r=RNG(p['trial'],p['id']);P=list(range(83));cat=Counter()
 def base(P):
  out=[]
  for i,s in enumerate(S):
   row=[v if t<=OPEN[i] else P[v] if t in B[i] else None for t,v in enumerate(s)];used=Counter(x for x in row if x is not None)
   if any(used[x]>hist[i][x] for x in used) or any(a is not None and a==b for a,b in zip(row,row[1:])):return None
   out.append(row)
  return out
 for step in range(horizon):
  a,b=r.below(83),r.below(83)
  if a==b:cat['self']+=1;continue
  if a in M or b in M:cat['must']+=1;continue
  z=P[:];z[a],z[b]=z[b],z[a]
  if base(z) is None:cat['infeasible']+=1
  else:P=z;cat['accepted']+=1
 T=base(P);attempts=[];status='OK';failed_body=None;free_count=0
 for i,row in enumerate(T):
  remain=hist[i]-Counter(v for v in row if v is not None);pool=[v for v in sorted(remain) for _ in range(remain[v])];free=[t for t,v in enumerate(row) if v is None];free_count+=len(free)
  for attempt in range(1,cap+1):
   vals=pool[:]
   for j in range(len(vals)-1,0,-1):
    z=r.below(j+1);vals[j],vals[z]=vals[z],vals[j]
   out=row[:]
   for t,v in zip(free,vals):out[t]=v
   if all(a!=b for a,b in zip(out,out[1:])):T[i]=out;attempts.append(attempt);break
  else:status='CAP';failed_body=i;break
 return dict(S=T,status=status,P=P,accepted=cat['accepted'],categories=dict(cat),attempts=attempts,calls=r.calls,fill_start_call=2*horizon,failed_body=failed_body,free_positions=free_count,must=sorted(M),U=sorted(U))

def invariants(p,n):
 S=p['S'];T=n['S'];P=n['null_receipt']['P'];B,M,U=metadata(p)
 require(sorted(P)==list(range(83)),'P permutation');require(all(P[m]==m for m in M),'must fixed')
 for i,(a,b) in enumerate(zip(S,T)):
  require(Counter(a)==Counter(b),'histogram');require(all(x!=y for x,y in zip(b,b[1:])),'adjacent double')
  require(all(a[t]==b[t] for t in range(min(len(a),OPEN[i]+1))),'inclusive fixed endpoint')
  require(all(b[t]==P[a[t]] for t in B[i]),'protected old-to-new images')
 return dict(fixed=sum(min(len(s),o+1) for s,o in zip(S,OPEN)),protected=sum(map(len,B)),must=len(M),used=len(U),protected_image_displacement=sum(P[v]!=v for v in U),protected_position_displacement=sum(T[i][t]!=S[i][t] for i,b in enumerate(B) for t in b))

def lag_independent(S):
 hits=[0]*32;op=[0]*32
 for i in range(len(S)):
  for j in range(i):
   span=min(len(S[i]),len(S[j]));d=next((t for t in range(span) if S[i][t]!=S[j][t]),span)
   if not 0<d<span:continue
   for t in range(d+1,min(span,d+33)):
    k=t-d-1;op[k]+=1;hits[k]+=int(S[i][t]==S[j][t])
 return dict(S2=sum(hits),E8=sum(hits[:8])/sum(hits) if sum(hits) else None,lag_counts=hits,opportunities=op)

def floors_independent(S,H,node_cap=20000000):
 # Edge records and normalized cycle IDs, independently of primary recursion.
 edges=[];adj=defaultdict(list);offsets=defaultdict(set);maps=[dict(h['arrows']) for h in H]
 for k,h in enumerate(H):
  offsets[h['i'],h['j']].add(h['offset'])
  for a,b,s,e,d,f,code in [(h['i'],h['j'],h['start'],h['end'],h['offset'],maps[k],2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{b:a for a,b in maps[k].items()},2*k+1)]:
   z=(a,b,s,e,d,f,code);edges.append(z);adj[a].append(z)
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   if counters.is_ae(H[i]) and counters.is_ae(H[j]):continue
   g=maps[j]
   nc+=sum(g.get(f[a])!=f.get(g[a]) for a in set(f)&set(g) if g.get(f[a]) is not None and f.get(g[a]) is not None)
 best=0;conflict=False
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4]);labels=set(S[e[0]][lo:hi]) if lo<hi else set()
    if labels:
     good=sum(g[5][f[5][e[5][a]]]==a for a in labels);conflict|=good<len(labels)
     if good==len(labels):best=max(best,good)
 cycles=set();nodes=0;capped=False
 def visit(root,edges_used,vertices,shift,lo,hi):
  nonlocal nodes,capped
  nodes+=1
  if nodes>node_cap:capped=True;return
  at=vertices[-1]
  for e in adj[at]:
   if e[6]==(edges_used[-1]^1):continue
   L,R=max(lo,e[2]-shift),min(hi,e[3]-shift)
   if L>=R:continue
   if e[1]==root and shift+e[4]==0:
    z=tuple(edges_used+[e[6]]);rev=tuple(k^1 for k in reversed(z));cycles.add(min(z,rev))
   elif e[1]>root and e[1] not in vertices and len(edges_used)<7:visit(root,edges_used+[e[6]],vertices+[e[1]],shift+e[4],L,R)
   if capped or len(cycles)>=69:return
 for root in range(9):
  for e in adj[root]:
   if e[1]>root:visit(root,[e[6]],[root,e[1]],e[4],e[2],e[3])
   if capped or len(cycles)>=69:break
  if capped or len(cycles)>=69:break
 out=dict(passages=len(H),extras=sum(not counters.is_ae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=len(cycles),closure_status='UNKNOWN' if capped else 'AT_LEAST' if len(cycles)>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best)
 out['hits']={k:out[k]>=v and not(k=='closures' and capped) and not(k=='triangle_agreements' and conflict) for k,v in counters.FLOORS.items()};out['joint']=all(out['hits'].values())
 return out

def measure(S,H,node_cap=20000000):
 a=counters.lag_count(S);b=lag_independent(S)
 require(all(a[k]==b[k] for k in ('S2','E8')) and a['lag_counts'][:32]==b['lag_counts'] and a['opportunities'][:32]==b['opportunities'],'lag reducer')
 f=counters.structure_count(S,H,node_cap);g=floors_independent(S,H,node_cap)
 require(all(f[k]==g[k] for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','hits','joint','closure_status')),'floor reducer')
 require(f['closures']==g['closures'],'closure bounds')
 return dict(**b,counts={k:f[k] for k in counters.FLOORS},hits=f['hits'],joint=f['joint'],closure_status=f['closure_status'],closure_lower=f['closures'],closure_upper=f['closures'] if f['closure_status']=='EXACT' else None,triangle_conflicts=f['triangle_failures']>0)

def validate_group(g):
 require(g['schema']=='group506/v1','group schema');p=g['original'];require(p['schema']=='original506/v1' and p['id']=='K0','original schema');require(tuple(map(len,p['S']))==counters.LENGTHS,'framing');chars=physical(p)
 require([n['horizon'] for n in g['nulls']]==[2048,8192],'horizons');rows=[];prefix=None
 for n in g['nulls']:
  require(n['schema']=='null506/v1' and n['trial']==p['trial'] and n['language']==p['language'],'null schema')
  r=path(p,n['horizon'],n['cap']);require(r['calls']==n['trace']['calls'],'literal RNG path');require(n['trace']['endpoint']['fill_start_call']==2*n['horizon'],'fill start');require(r['P']==n['trace']['endpoint']['P'],'endpoint state');require(r['status']==n['status'],'cap status')
  if prefix is None:prefix=r['calls'][:4096]
  else:require(prefix==r['calls'][:4096],'2048 prefix extension')
  row=dict(trial=p['trial'],language=p['language'],horizon=n['horizon'],status=n['status'],cap=n['cap'],categories=r['categories'],accepted=r['accepted'],fill_start_call=2*n['horizon'],random_calls=len(r['calls']),attempts=r['attempts'],failed_body=r['failed_body'])
  if n['status']=='OK':
   require(r['S']==n['S'],'completed packet');nr=n['null_receipt'];require(nr['P']==r['P'] and nr['accepted']==r['accepted'] and nr['attempts']==r['attempts'] and nr['proposals']==n['horizon'],'receipt')
   row.update(invariants(p,n));row['endpoint_sha256']=hashlib.sha256(json.dumps(r['P']).encode()).hexdigest();row['measurement']=measure(n['S'],n['H'])
  rows.append(row)
 require(not any(x['status']=='OK' for x in rows) or chars==1027,'physical')
 return dict(trial=p['trial'],language=p['language'],original_measurement=measure(p['S'],p['H']),rows=rows,physical_characters=chars,repeat_endpoint=rows[0].get('endpoint_sha256')==rows[1].get('endpoint_sha256'))

def detect_independent(S):
 cuts=[max([0]+[counters.lcp(s,v) for v in S[:i]]) for i,s in enumerate(S)];H=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    if hi-lo<24:continue
    end=lo;previous=-1;forward={};reverse={};counts=Counter();equal=0
    for start in range(lo,hi):
     while end<hi:
      a,b=x[end],y[end+off]
      if (a in forward and forward[a]!=b) or (b in reverse and reverse[b]!=a):break
      forward[a]=b;reverse[b]=a;counts[a]+=1;equal+=a==b;end+=1
     L=end-start
     if end>previous and L>=24 and L-len(forward)>=3 and 4*equal<=L:
      H.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=L,strength=L-len(forward),distinct=len(forward),literal_equalities=equal,arrows=[[a,forward[a]] for a in sorted(forward)]))
     previous=end;a,b=x[start],y[start+off];counts[a]-=1;equal-=a==b
     if not counts[a]:del forward[a];del reverse[b]
 return H
