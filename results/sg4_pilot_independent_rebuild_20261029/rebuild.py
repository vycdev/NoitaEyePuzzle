#!/usr/bin/env python3
"""Step 262 independently implemented measurements on saved synthetic packets."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
 os.environ[name]='1'
import collections, itertools, math, statistics, json, time, hashlib, sys
from pathlib import Path
OPEN=(24,24,24,5,9,5,20,20,20)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
TH={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}

def prefix(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))

def detector(S):
 cuts=[max([0]+[prefix(s,t) for t in S[:i]]) for i,s in enumerate(S)]
 H=[]
 for i,j in itertools.combinations(range(9),2):
  x,y=S[i],S[j]
  for off in range(1-len(x),len(y)):
   lo=max(0,-off,cuts[i],cuts[j]-off);hi=min(len(x),len(y)-off)
   if hi-lo<24:continue
   prev=-1
   for start in range(lo,hi-23):
    f={};r={};eq=0;end=start
    while end<hi:
     a,b=x[end],y[end+off]
     if (a in f and f[a]!=b) or (b in r and r[b]!=a):break
     f[a]=b;r[b]=a;eq+=a==b;end+=1
    if end>prev and end-start>=24 and 4*eq<=end-start and end-start-len(f)>=3:
     H.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=end-start,strength=end-start-len(f),distinct=len(f),literal_equalities=eq,arrows=sorted(f.items())))
    prev=end
 return H

def structure(S,H):
 special=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 offsets=collections.defaultdict(set); maps=[dict(h['arrows']) for h in H];nc=opp=0
 for i,h in enumerate(H):
  offsets[h['i'],h['j']].add(h['offset'])
  for j in range(i):
   if special(h) and special(H[j]):continue
   f,g=maps[i],maps[j]
   for x in f.keys() & g.keys():
    if f[x] in g and g[x] in f:
     opp+=1;nc+=g[f[x]]!=f[g[x]]
 edges=[];adj=collections.defaultdict(list)
 for n,h in enumerate(H):
  f=maps[n];g={v:k for k,v in f.items()}
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*n),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],g,2*n+1)])
 for e in edges:adj[e[0]].append(e)
 tri=bad=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    labels=set(S[e[0]][lo:hi]);fail=sum(g[5][f[5][e[5][x]]]!=x for x in labels);bad+=fail
    if not fail:tri=max(tri,len(labels))
 count=nodes=0;deadline=time.monotonic()+10;capped=False
 def walk(root,cur,seen,shift,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes%16384==0 and time.monotonic()>deadline:capped=True;return
  for e in adj[cur]:
   if e[6]==last^1:continue
   l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
   if l>=h:continue
   d=depth+1;s=shift+e[4]
   if e[1]==root:
    if 2<=d<=8 and s==0 and first<(e[6]^1):count+=1
   elif d<8 and e[1]>root and e[1] not in seen:walk(root,e[1],seen|{e[1]},s,l,h,first,e[6],d)
   if capped or count>=69:return
 for root in range(9):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if capped or count>=69:break
  if capped or count>=69:break
 status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT'
 return dict(passages=len(H),extras=sum(not special(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status=status,closure_nodes=nodes,noncommuting=nc,noncommuting_opportunities=opp,triangle_agreements=tri,triangle_failures=bad)

def flat(seq,k):
 c=collections.Counter(seq);n=sum(c.values());return (k*sum(v*v for v in c.values())-n*n)/n if n else None

def rank(a):
 s=sorted(a);return [(s.index(v)+(len(s)-1-s[::-1].index(v)))/2 for v in a]

def scalars(S,H):
 masks=[set(range(o)) for o in OPEN];both=[s.copy() for s in masks]
 for h in H:
  both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
 def vals(m):return [x for i,s in enumerate(S) for j,x in enumerate(s) if j not in m[i]]
 def pairs(m):return [(s[j],s[j+1]) for i,s in enumerate(S) for j in range(len(s)-1) if j not in m[i] and j+1 not in m[i]]
 counts=[collections.Counter(s[o:]) for s,o in zip(S,OPEN)];sizes=[len(s)-o for s,o in zip(S,OPEN)];N=sum(sizes)
 E=collections.Counter(x for i,s in enumerate(S) if i%2==0 for x in s[OPEN[i]:]);W=collections.Counter(x for i,s in enumerate(S) if i%2 for x in s[OPEN[i]:]);a=rank([E[i] for i in range(83)]);b=rank([W[i] for i in range(83)]);am=sum(a)/83;bm=sum(b)/83;den=math.sqrt(sum((x-am)**2 for x in a)*sum((x-bm)**2 for x in b));rho=sum((x-am)*(y-bm) for x,y in zip(a,b))/den if den else None
 C6=83/N*2*sum((counts[i][v]-sizes[i]/83)*(counts[j][v]-sizes[j]/83) for i,j in itertools.combinations(range(9),2) for v in range(83))
 return dict(flatness=flat(itertools.chain.from_iterable(S),83),b=flat(vals(masks),83),bc=flat(vals(both),83),T_b=flat(pairs(masks),6806),T_bc=flat(pairs(both),6806),EW_b=rho,C6=C6,doubles=sum(x==y for s in S for x,y in zip(s,s[1:])),mask_b_positions=sum(map(len,masks)),mask_bc_positions=sum(map(len,both)))

def lag(S,drop=False):
 rows=[]
 for i,j in itertools.combinations(range(9),2):
  if drop and (i,j)==(0,1):continue
  d=prefix(S[i],S[j]);end=min(len(S[i]),len(S[j]));o=[0]*64;c=[0]*64
  if 0<d<end:
   for k in range(64):
    p=d+k+1
    if p<end:o[k]=1;c[k]=int(S[i][p]==S[j][p])
  rows.append(dict(i=i,j=j,first_mismatch=d,counts=c,opportunities=o))
 c=[sum(r['counts'][k] for r in rows) for k in range(64)];o=[sum(r['opportunities'][k] for r in rows) for k in range(64)];bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];C=[sum(c[a:b]) for a,b in bins];O=[sum(o[a:b]) for a,b in bins];s=sum(C[:4]);m=[None]*4
 if s and all(O[:4]):
  x=[2.5,6.5,12.5,24.5];y=[math.log((C[i]+.5)/O[i]) for i in range(4)];xm=sum(x[i]*O[i] for i in range(4))/sum(O[:4]);ym=sum(y[i]*O[i] for i in range(4))/sum(O[:4]);slope=sum(O[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/sum(O[i]*(x[i]-xm)**2 for i in range(4));plateau=sum(C[1:4])/sum(O[1:4]);near=sum(C[1:3])/sum(O[1:3]);early=C[0]/O[0]/plateau if plateau else None;f=C[3]/O[3]/near if near else None;ratio=early/f if early is not None and f else (math.inf if early and f==0 else None);m=[C[0]/s,C[3]/s,slope,ratio]
 runs=[]
 for row in rows:
  run=0
  for h in row['counts']+[0]:
   if h:run+=1
   elif run:runs.append(run);run=0
 total=sum(c);weights=[O[0]*14/31,*O[1:4]]
 D66=max(0.,132*sum(C[i]/s*math.log((C[i]/s)/(weights[i]/sum(weights))) for i in range(4) if C[i])) if s and sum(weights) and all(weights[i] or not C[i] for i in range(4)) else (1000000. if not s else math.inf)
 return dict(pairs=rows,lag_counts=c,lag_opportunities=o,counts=C,opportunities=O,S2=s,E8=sum(C[:2])/s if s else None,F_early=m[0],F_late=m[1],log_rate_slope=m[2],R_early_over_R_flat=m[3],D66=D66,Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF=sum(x for x in runs if x>=2)/total if total else None,run13=any(x>=13 for x in runs),returns64=total)

def codec(key,seq,decode):
 n=len(key['deck']);reader=key['read'];site={v:i for i,v in enumerate(key['deck'])};hist=[len(reader)]*key['H'];out=[];perms=list(itertools.permutations(range(3)))
 for v in seq:
  a=reader.index(site[v]) if decode else v
  label=next(k for k,p in site.items() if p==reader[a]);z=sum(x*y for x,y in zip(hist,key['weights']))%6 if key['H'] else 0
  gate=list(range(n))
  if key['id']=='SG4':
   for block,offset in ((key['blockF'],key['offsetF']),(key['blockN'],key['offsetN'])):
    for i,idx in enumerate(block):gate[idx]=block[perms[(z+offset)%6][i]]
  action=[key['actions'][a][gate[i]] for i in range(n)];inverse=[0]*n
  for i,x in enumerate(action):inverse[x]=i
  site={v:inverse[p] for v,p in site.items()};out.append(a if decode else label)
  if key['H']:hist=hist[1:]+[a]
 return out

def score(p):
 S=p['S'];H=detector(S);q={k:p[k] for k in ('id','trial','language','book')};q.update(scalars(S,H));q.update(structure(S,H));q.update(lag(S));q['dropped']=lag(S,True);q['physical_ok']=all(codec(p['key'],c,True)==t and codec(p['key'],t,False)==c for c,t in zip(S,p['pt']));q['detected']=H;return q

if __name__=='__main__':
 src=Path(sys.argv[1]);dest=Path(sys.argv[2]);lim=int(sys.argv[3]); start=time.monotonic()
 with src.open() as f,dest.open('x') as g:
  for i,line in enumerate(f):
   if i>=lim:break
   p=json.loads(line);q=score(p);g.write(json.dumps(q,allow_nan=True,separators=(',',':'))+'\n');g.flush();print(i+1,round(time.monotonic()-start,2),flush=True)
