#!/usr/bin/env python3
"""Independent finite full-permutation and literal indexed-path laws."""
from replicate import *

def path_law(src,row,M,ideal):
 remaining=collections.Counter(src); remaining.subtract(x for x in row if x is not None)
 a=[]
 for x in sorted(remaining): a.extend([x]*remaining[x])
 out=collections.defaultdict(F)
 def visit(a,n,p):
  if n<2:
   it=iter(a); complete=tuple(next(it) if x is None else x for x in row)
   if all(x!=y for x,y in zip(complete,complete[1:])): out[complete]+=p
   return
  w=[F(1,n)]*n if ideal else weights(n,M)
  for j,v in enumerate(w):
   b=a.copy(); b[n-1],b[j]=b[j],b[n-1]
   visit(b,n-1,p*v)
 visit(a,len(a),F(1)); return dict(out)

def endpoints(s,ideal):
 N=s['N']; M=s['M']; fixed={x for i,row in enumerate(s['S']) for t,x in enumerate(row) if t<=s['OPEN'][i]}
 # integers with a common denominator per tick
 w=[1]*N if ideal else [int(x*M) for x in weights(N,M)]; den=N if ideal else M
 start=tuple(range(N)); assert base(s,dict(enumerate(start))) is not None
 curr={start:1}; out={0:(curr,1)}
 for h in range(1,max(s['h'])+1):
  nxt=collections.defaultdict(int)
  for p,mass in curr.items():
   for a in range(N):
    for b in range(N):
     v=mass*w[a]*w[b]
     if not v: continue
     q=list(p); q[a],q[b]=q[b],q[a]; q=tuple(q)
     if a==b or a in fixed or b in fixed or base(s,dict(enumerate(q))) is None: q=p
     nxt[q]+=v
  curr=dict(nxt)
  if h in s['h']: out[h]=(curr,den**(2*h))
 return out

def all_feasible(s):
 fixed={x for i,row in enumerate(s['S']) for t,x in enumerate(row) if t<=s['OPEN'][i]}
 return [p for p in itertools.permutations(range(s['N'])) if all(p[x]==x for x in fixed) and base(s,dict(enumerate(p))) is not None]

def finite(s):
 M,N=s['M'],s['N']; perms=all_feasible(s); endpoints_i=endpoints(s,True); endpoints_f=endpoints(s,False)
 cache={}
 for p in perms:
  rows=base(s,dict(enumerate(p))); key=tuple(tuple(r) for r in rows)
  if key not in cache:
   cert=[calc(src,row,M) for src,row in zip(s['S'],rows)]
   for src,row,c in zip(s['S'],rows,cert):
    d,k=literal(src,row); assert (d,k)==(c['orders'],c['legal'])
   paths=[[path_law(src,row,M,ideal) for src,row in zip(s['S'],rows)] for ideal in [True,False]]
   for c,i,f in zip(cert,*paths): assert sum(i.values(),F(0))==c['uniform'] and c['lower']<=sum(f.values(),F(0))<=1
   cache[key]=(cert,paths)
 def key(p): return tuple(tuple(r) for r in base(s,dict(enumerate(p))))
 comparisons=[]
 for h in s['h']:
  for C in s['C']:
   laws=[]; alphas=[]
   for law_idx,(ep,den) in enumerate([endpoints_i[h],endpoints_f[h]]):
    dist=collections.defaultdict(F); alpha=F(0)
    for p,mass in ep.items():
     cert,paths=cache[key(p)]; w=F(mass,den)
     alpha+=w*math.prod((1-(1-c['uniform' if law_idx==0 else 'lower'])**C for c in cert),start=F(1))
     body=[]
     for x in paths[law_idx]:
      success=sum(x.values(),F(0)); factor=sum(((1-success)**j for j in range(C)),F(0)); body.append({word:prob*factor for word,prob in x.items()})
     for packet in itertools.product(*[list(x.items()) for x in body]):
      dist[tuple(v[0] for v in packet)]+=w*math.prod((v[1] for v in packet),start=F(1))
    success=sum(dist.values(),F(0)); dist['FAIL']=1-success
    assert sum(dist.values(),F(0))==1 and alpha<=success
    laws.append(dist); alphas.append(alpha)
   I,G=laws; si=1-I['FAIL']; sf=1-G['FAIL']; keys=set(I)|set(G)
   tv=sum((abs(I.get(k,F(0))-G.get(k,F(0))) for k in keys),F(0))/2
   ctv=sum((abs(I.get(k,F(0))/si-G.get(k,F(0))/sf) for k in keys if k!='FAIL'),F(0))/2 if si and sf else None
   alpha=min(alphas); m=[c['free'] for c in next(iter(cache.values()))[0]]
   B=min(F(1),h*eps(N,M)+C*sum((sum((F((M%n)*(n-M%n),n*M) for n in range(2,t+1)),F(0)) for t in m),F(0)))
   upper=min(F(1),B/alpha) if alpha else None
   assert tv<=B and (ctv is None or (upper is not None and ctv<=upper))
   old=F(1,N**h)
   for t in m:
    for n in range(2,t+1): old*=F(M//n,M)
   comparisons.append({'h':h,'C':C,'ideal_success':si,'floor_success':sf,'actual_all_output_TV':tv,'actual_conditional_TV':ctv,'certified_ideal_alpha':alphas[0],'certified_floor_alpha':alphas[1],'certified_common_alpha':alpha,'B':B,'certified_conditional_upper':upper,'old_alpha':old,'ideal_law':I,'floor_law':G})
 return {'name':s['name'],'feasible':len(perms),'zero_completion_bases':sum(any(c['legal']==0 for c in v[0]) for v in cache.values()),'bases':[{'base':k,'body_bounds':v[0]} for k,v in cache.items()],'comparisons':comparisons}
