#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, pathlib, itertools, collections, hashlib, time, datetime, sys
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
TH=range(23,28)
def dump(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def readlines(p):
 with open(p) as f:return [json.loads(x) for x in f if x.strip()]
def graph(S,H,validate=True):
 edges=[]; adj=collections.defaultdict(list); offsets=collections.defaultdict(set)
 for n,h in enumerate(H):
  i,j,a,b,c,d=(h[k] for k in ('i','j','start','end','other_start','other_end')); delta=h['offset']; m=dict(h['arrows'])
  if validate:
   assert 0<=i<j<len(S) and 0<=a<b<=len(S[i]) and 0<=c<d<=len(S[j]);assert b-a==d-c==h['length'] and delta==c-a
   x,y=S[i][a:b],S[j][c:d]; assert len(m)==len(h['arrows'])==len(set(x))==len(set(m.values())) and all(m[u]==v for u,v in zip(x,y)); assert h['distinct']==len(m)
  offsets[i,j].add(delta)
  for e in ((i,j,a,b,delta,m,2*n),(j,i,c,d,-delta,{v:k for k,v in m.items()},2*n+1)):
   edges.append(e);adj[e[0]].append(e)
 return edges,adj,offsets
def triangles(S,edges,adj):
 best=bad=0; witnesses=[]
 for u,v,a,b,d,m,code in edges:
  for e in adj[v]:
   w=e[1]
   if w==u:continue
   for f in adj[w]:
    if f[1]!=u or d+e[4]+f[4]!=0:continue
    lo=max(a,e[2]-d,f[2]-d-e[4]); hi=min(b,e[3]-d,f[3]-d-e[4])
    if lo>=hi:continue
    vals=set(S[u][lo:hi]); failures=sum(f[5][e[5][m[x]]]!=x for x in vals)
    bad+=failures
    if not failures:
     best=max(best,len(vals)); witnesses.append((code,e[6],f[6],lo,hi,len(vals)))
 return best,bad,witnesses
def closures(adj):
 count=0;cert=[]
 for root in range(9):
  def visit(at,seen,delta,lo,hi,path):
   nonlocal count
   for e in adj[at]:
    if e[6]==(path[-1]^1):continue
    l=max(lo,e[2]-delta);h=min(hi,e[3]-delta)
    if l>=h:continue
    if e[1]==root:
     if len(path)+1<=8 and delta+e[4]==0 and path[0]<(e[6]^1):
      count+=1;cert.append(path+[e[6]])
    elif len(path)+1<8 and e[1]>root and e[1] not in seen:visit(e[1],seen|{e[1]},delta+e[4],l,h,path+[e[6]])
    if count>=69:return
  for e in adj[root]:
   if e[1]>root:visit(e[1],{root,e[1]},e[4],e[2],e[3],[e[6]])
   if count>=69:break
  if count>=69:break
 return count,cert
def measure(q):
 S,H=q['S'],q['H']; edges,adj,offs=graph(S,H);support,conf,wit=triangles(S,edges,adj); close,cert=closures(adj)
 nc=0
 for h,g in itertools.combinations(H,2):
  if all((v['i'],v['j'],v['start'],v['other_start'],v['length']) in AE for v in (h,g)):continue
  a,b=dict(h['arrows']),dict(g['arrows'])
  for x in a.keys() & b.keys():
   if b[x] in a and a[x] in b and a[b[x]]!=b[a[x]]:nc+=1
 hits=[0]*64; opp=[0]*64
 for x,y in itertools.combinations(S,2):
  n=min(len(x),len(y));div=next((i for i in range(n) if x[i]!=y[i]),n)
  if not 0<div<n:continue
  for lag in range(1,min(65,n-div)):
   opp[lag-1]+=1;hits[lag-1]+=x[div+lag]==y[div+lag]
 return dict(study=q['study'],id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],support=support,conflicts=conf,passages=len(H),extras=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),offset=max(map(len,offs.values()),default=0),closures=close,closure_status='AT_LEAST' if close>=69 else 'EXACT',noncommuting=nc,S2=sum(hits[:32]),lag=hits,opportunities=opp,witnesses=wit,certificates=cert)
def decide(r,t):
 floors=[r['passages']>=18,r['extras']>=13,r['closure_status']!='UNKNOWN' and r['closures']>=69,r['noncommuting']>=119]; tri=r['support']>=t and r['conflicts']==0; joint=all(floors) and tri; six=joint and r['offset']>=4
 h=r['lag'];o=r['opportunities'];a=sum(o[:4]);b=sum(o[4:8]);shape=45<=r['S2']<=95 and a>0 and b>0 and sum(h[:4])*144<=6*a and sum(h[4:8])*144>=8*b
 return dict(triangle=tri,nontriangle=all(floors),joint=joint,six=six,corner=joint and shape,corner6=six and shape,failed_floors=sum(not x for x in floors)+int(not tri))
def codec(k,seq,decode=False):
 deck=k['deck'][:];read=k['read']; queue=[None]*k['d'];hist=[];last=None; out=[]
 for v in seq:
  kind=k['kind'];shift=0 if kind=='K0' else sum(hist) if kind=='LF4' else sum(x+1 for x in queue if x is not None)
  sites=[read[(shift-i if kind=='LF4' else shift+i)%len(read)] for i in range(len(read))]
  if last is not None and k['guard'] and deck.index(last) in sites:sites[sites.index(deck.index(last))]=k['spare']
  symbol=sites.index(deck.index(v)) if decode else v; cipher=v if decode else deck[sites[symbol]];out.append(symbol if decode else cipher)
  old=queue.pop(0) if kind=='QT' else symbol; action=k['S'] if old is None else k['actions'][old];deck=[deck[i] for i in action]
  if kind=='QT':queue.append(symbol)
  if kind=='LF4':hist=(hist+[symbol])[-3:]
  last=cipher
 return out
def tables(rows):
 out={}
 for study,arm,lang in sorted(set((r['study'],r['id'],l) for r in rows for l in ('all',r['language']))):
  v=[r for r in rows if r['study']==study and r['id']==arm and (lang=='all' or r['language']==lang)]
  key='/'.join((study,arm,lang));hist=collections.Counter(r['support'] for r in v)
  curves={}
  for t in TH:
   z=[decide(r,t) for r in v]; den=sum(x['nontriangle'] for x in z)
   curves[str(t)]={**{k:sum(x[k] for x in z) for k in ('triangle','joint','six','corner','corner6')},'conditional_denominator':den,'conditional_triangle':sum(x['triangle'] and x['nontriangle'] for x in z),'triangle_only_failure':sum(not x['triangle'] and x['nontriangle'] for x in z),'multiple_failure':sum(not x['triangle'] and not x['nontriangle'] for x in z)}
  out[key]={'n':len(v),'histogram':{'<20':sum(c for x,c in hist.items() if x<20),**{str(x):hist[x] for x in range(20,31)},'>30':sum(c for x,c in hist.items() if x>30)},'cdf':{str(x):sum(c for k,c in hist.items() if k<=x) for x in range(min(hist,default=0),max(hist,default=-1)+1)},'conflict_groups':sum(r['conflicts']>0 for r in v),'conflict_count':sum(r['conflicts'] for r in v),'curves':curves}
 return out
def render(rows,dest,failure=None):
 T=tables(rows);dump(dest/'tables.json',T); lines=['|Study/family/language|N|Triangle 23–27|Five joint 23–27|Six joint 23–27|Corner 23–27|','|---|---:|---|---|---|---|']
 for k,v in T.items():
  lines.append('|'+k+'|'+str(v['n'])+'|'+'|'.join('/'.join(str(v['curves'][str(t)][f]) for t in TH) for f in ('triangle','joint','six','corner'))+'|')
 (dest/'tables.md').write_text('\n'.join(lines)+'\n');dump(dest/'decision.json',{'status':failure or ('OK' if rows else 'EMPTY'),'rows':len(rows)})
def clock(stage):
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
