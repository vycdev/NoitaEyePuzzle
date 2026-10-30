#!/usr/bin/env python3
"""Step 454: independent, ciphertext-derived finite-card recount."""
import collections, hashlib, itertools, json, pathlib, sys, time, math, statistics
ROOT=pathlib.Path(__file__).resolve().parent
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030')
ARMS=('K0','LF4','TC5','TC6')
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def digest(path):
 b=path.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def isae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def select():
 protocol=json.loads((SRC/'MAIN_PROTOCOL.json').read_text()); manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text()); ent=next(x for x in manifest['files'] if x['path']=='generated/main_packets.jsonl'); p=SRC/ent['path']; assert digest(p)=={k:ent[k] for k in ('bytes','sha256')}
 order=protocol['trials']; expected={(a+('_NULL' if c else ''),t,c) for t in order for a in ARMS for c in (False,True)}; out={}
 for line in p.open():
  q=json.loads(line); key=(q['id'],q['trial'],q['control'])
  if q['id'].removesuffix('_NULL') not in ARMS:continue
  assert key in expected and key not in out
  assert q['language'] in ('en','fi') and q['stage']=='main'
  keep={k:q[k] for k in ('id','trial','language','control','S','H')};
  if not q['control']:keep.update({k:q[k] for k in ('pt','key')})
  out[key]=keep
 assert set(out)==expected
 for t in order:
  assert len({out[(a+('_NULL' if c else ''),t,c)]['language'] for a in ARMS for c in (False,True)})==1
 return [out[(a+('_NULL' if c else ''),t,c)] for t in order for a in ARMS for c in (False,True)]
def returns(S):
 hit=[0]*64; opp=[0]*64
 for i in range(len(S)):
  for j in range(i):
   a,b=S[i],S[j]; d=next((k for k in range(min(len(a),len(b))) if a[k]!=b[k]),None)
   if not d:continue
   for lag in range(1,65):
    p=d+lag
    if p>=min(len(a),len(b)):break
    opp[lag-1]+=1;hit[lag-1]+=a[p]==b[p]
 total=sum(hit[:32]); return {'lag_counts':hit,'opportunities':opp,'S2':total,'E8':sum(hit[:8])/total if total else None}
def returns2(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  if d==0 or d==min(len(a),len(b)):continue
  for p in range(d+1,min(d+65,len(a),len(b))):o[p-d-1]+=1;h[p-d-1]+=int(a[p]==b[p])
 return h,o
def scalars(S,H,r):
 opening=(24,24,24,5,9,5,20,20,20); masks=[set(range(x)) for x in opening];both=[set(x) for x in masks]
 for h in H:
  both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
 def flat(vals,bins):
  c=collections.Counter(vals);n=sum(c.values());return (bins*sum(v*v for v in c.values())-n*n)/n if n else None
 def labels(mask):return (v for i,s in enumerate(S) for t,v in enumerate(s) if t not in mask[i])
 def pairs(mask):return ((s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i])
 bodies=[collections.Counter(s[o:]) for s,o in zip(S,opening)];ns=[len(s)-o for s,o in zip(S,opening)];N=sum(ns)
 cross=math.fsum(2*(bodies[i][a]-ns[i]/83)*(bodies[j][a]-ns[j]/83) for i in range(9) for j in range(i+1,9) for a in range(83)) if N else 0
 def ranks(x):
  groups=collections.defaultdict(list)
  for i,v in enumerate(x):groups[v].append(i)
  out=[0.]*len(x);n=0
  for v,ids in sorted(groups.items()):
   for i in ids:out[i]=n+(len(ids)-1)/2
   n+=len(ids)
  return out
 e=ranks([sum(bodies[i][a] for i in range(0,9,2)) for a in range(83)]);w=ranks([sum(bodies[i][a] for i in range(1,9,2)) for a in range(83)]);em=sum(e)/83;wm=sum(w)/83;den=math.sqrt(math.fsum((x-em)**2 for x in e)*math.fsum((x-wm)**2 for x in w));rho=math.fsum((a-em)*(b-wm) for a,b in zip(e,w))/den if den else None
 out=dict(flatness=flat(itertools.chain.from_iterable(S),83),b=flat(labels(masks),83),bc=flat(labels(both),83),T_b=flat(pairs(masks),6806),T_bc=flat(pairs(both),6806),EW_b=rho,C6=83*cross/N if N else None)
 edges=((0,4),(4,8),(8,16),(16,32),(32,64));c=[sum(r['lag_counts'][a:b]) for a,b in edges];o=[sum(r['opportunities'][a:b]) for a,b in edges];out.update(counts=c,bin_opportunities=o)
 first=[]
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
  if not d:continue
  hit=next((k for k in range(1,min(33,len(a)-d,len(b)-d)) if a[d+k]==b[d+k]),None)
  if hit is not None:first.append(hit)
 out.update(P8=sum(x<=8 for x in first)/len(first) if first else None,median_onset=statistics.median(first) if first else None,pairs_with_returns=len(first))
 n=sum(c[:4]); marginal=[None]*4
 if n and all(o[:4]):
  x=(2.5,6.5,12.5,24.5);w=o[:4];y=[math.log((v+.5)/t) for v,t in zip(c,w)];mx=math.fsum(a*b for a,b in zip(w,x))/sum(w);my=math.fsum(a*b for a,b in zip(w,y))/sum(w);slope=math.fsum(t*(a-mx)*(b-my) for t,a,b in zip(w,x,y))/math.fsum(t*(a-mx)**2 for t,a in zip(w,x));plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=(c[0]/o[0])/plateau if plateau else None;flat=(c[3]/o[3])/near if near else None;ratio=early/flat if early is not None and flat else None;marginal=[c[0]/n,c[3]/n,slope,ratio]
 out.update(dict(zip(('F_early','F_late','log_rate_slope','R_early_over_R_flat'),marginal)))
 weights=[o[0]*14/31,*o[1:4]];den=sum(weights);out['D66']=max(0.,132*math.fsum(v/n*math.log(v/n/(t/den)) for v,t in zip(c,weights) if v)) if n and den else 1000000.
 return out
def maps(S,H):
 out=[]
 for h in H:
  i,j=h['i'],h['j'];s,t=h['start'],h['other_start'];n=h['length'];assert h['end']==s+n and h['other_end']==t+n and h['offset']==t-s
  x,y=S[i][s:s+n],S[j][t:t+n];assert len(x)==len(y)==n
  f={};g={}
  for a,b in zip(x,y):
   assert a not in f or f[a]==b
   assert b not in g or g[b]==a
   f[a]=b;g[b]=a
  assert sorted(f.items())==sorted(map(tuple,h['arrows']))
  out.append(f)
 return out
def second_maps(S,H):
 result=[]
 for h in H:
  left=S[h['i']][h['start']:h['end']];right=S[h['j']][h['other_start']:h['other_end']]
  assert len(left)==len(right)==h['length']
  pairs=set(zip(left,right)); assert len(pairs)==len({x for x,y in pairs})==len({y for x,y in pairs})
  result.append(dict(pairs))
 return result
def structure(S,H,cap=20000000,override=None):
 m=maps(S,H) if override is None else override;nc=0;offsets=collections.defaultdict(set);adj=collections.defaultdict(list);edges=[]
 for i,f in enumerate(m):
  for j in range(i):
   if isae(H[i]) and isae(H[j]):continue
   g=m[j]
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 for i,(h,f) in enumerate(zip(H,m)):
  a,b=h['i'],h['j'];d=h['offset'];offsets[a,b].add(d)
  for e in [(a,b,h['start'],h['end'],d,f,2*i),(b,a,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*i+1)]:edges.append(e);adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  a,b,s,t,d,f,_=e
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]:continue
    lo=max(s,z[2]-d,q[2]-d-z[4]);hi=min(t,z[3]-d,q[3]-d-z[4])
    if lo>=hi:continue
    good=fail=0
    for x in set(S[a][lo:hi]):
     if q[5][z[5][f[x]]]==x:good+=1
     else:fail+=1
    bad+=fail
    if not fail:best=max(best,good)
 count=nodes=0; capped=False
 def visit(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>cap:capped=True;return
  for e in adj[at]:
   a,b,s,t,d,f,code=e
   if code==(last^1):continue
   l=max(lo,s-delta);u=min(hi,t-delta)
   if l>=u:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
   elif depth+1<8 and b>root and b not in seen:visit(root,b,seen|{b},delta+d,l,u,first,code,depth+1)
   if capped or count>=69:return
 for root in range(9):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if capped or count>=69:break
  if capped or count>=69:break
 z=dict(passages=len(H),extras=sum(not isae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
 z['hits']={k:z[k]>=v and (k!='closures' or not capped) and (k!='triangle_agreements' or bad==0) for k,v in FLOORS.items()};z['joint']=all(z['hits'].values());return z
def physical(q):
 k=q['key'];n=len(k['deck']);A=len(k['read']);spare=min(set(range(n))-set(k['read']));actions=[]
 assert sorted(k['deck'])==list(range(n)) and len(set(k['read']))==A<n
 for tape,expected in zip(k['tapes'],k['actions']):
  deck=list(range(n))
  for i,j in tape:deck[i],deck[j]=deck[j],deck[i]
  pull=[k['S'][i] for i in deck];assert pull==expected
  inv=[0]*n
  for site,old in enumerate(pull):inv[old]=site
  actions.append(inv)
 assert len(actions)==A and len(q['pt'])==len(q['S'])==9
 guards=0
 for p,c in zip(q['pt'],q['S']):
  assert len(p)==len(c) and all(x!=y for x,y in zip(c,c[1:]));pos=[0]*n
  for site,face in enumerate(k['deck']):pos[face]=site
  hist=[];last=None
  for a,face in zip(p,c):
   assert 0<=a<A
   offset=sum(hist)%A;sites=k['read'] if k['id']=='K0' else [k['read'][(offset-i)%A] for i in range(A)]
   temp=pos.copy()
   if last is not None and temp[last] in sites:
    other=temp.index(spare);temp[last],temp[other]=temp[other],temp[last];guards+=1
   assert temp.index(sites[a])==face and sites.index(temp[face])==a and face!=last
   pos=[actions[a][site] for site in pos];last=face;hist=[] if k['id']=='K0' else (hist+[a])[-3:]
 # Second route maintains the site-to-face deck rather than inverse locations.
 for p,c in zip(q['pt'],q['S']):
  deck=k['deck'][:];hist=[];last=None
  for a,face in zip(p,c):
   sites=k['read'] if k['id']=='K0' else [k['read'][(sum(hist)-i)%A] for i in range(A)]
   effective=deck[:]
   if last is not None and last in (effective[x] for x in sites):
    i=effective.index(last);effective[i],effective[spare]=effective[spare],effective[i]
   assert effective[sites[a]]==face and sites.index(effective.index(face))==a
   pull=k['actions'][a];deck=[deck[i] for i in pull];last=face;hist=[] if k['id']=='K0' else (hist+[a])[-3:]
 return guards
def measure(q):
 S=q['S']; assert len(S)==9 and all(all(type(x)==int and 0<=x<83 for x in s) for s in S)
 r=returns(S); assert (r['lag_counts'],r['opportunities'])==returns2(S)
 assert maps(S,q['H'])==second_maps(S,q['H'])
 r.update(structure(S,q['H']));r.update(scalars(S,q['H'],r));r['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]));
 if not q['control']:r['guards']=physical(q)
 r.update({k:q[k] for k in ('id','trial','language','control')});return r
if __name__=='__main__':
 cmd=sys.argv[1];dest=pathlib.Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
 if cmd=='select':
  rows=select();dump(dest/'selected.json',rows);print('selected',len(rows),digest(dest/'selected.json'))
 elif cmd=='measure':
  rows=json.loads((dest/'selected.json').read_text()); n=int(sys.argv[3]) if len(sys.argv)>3 else len(rows);start=time.monotonic();v=[measure(q) for q in rows[:n]];dump(dest/('metrics_%d.json'%n),v);print('measured',n,'seconds',time.monotonic()-start)
