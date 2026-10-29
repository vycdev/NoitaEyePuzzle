import itertools as it, collections as co, json, math, time, hashlib, sys
from pathlib import Path
D=Path(__file__).parent; G=D/'generated'; G.mkdir(exist_ok=True)
def canon(v):
 d={}; return tuple(d.setdefault(x,len(d)) for x in v)
def keys(n, alt=False):
 perms=list(it.permutations(range(n)))
 if alt:
  cycles=[p for p in perms if len({follow(p,i) for i in range(n)})==n]
  swaps=[p for p in perms if sum(p[i]!=i for i in range(n))==2]
 else:
  cycles=[]
  for order in it.permutations(range(1,n)):
   seq=(0,)+order; p=list(range(n))
   for a,b in zip(seq,seq[1:]+seq[:1]): p[a]=b
   cycles.append(tuple(p))
  swaps=[]
  for a,b in it.combinations(range(n),2):
   p=list(range(n)); p[a],p[b]=p[b],p[a]; swaps.append(tuple(p))
 out=[]
 for s in cycles:
  us=[tuple(s[t[i]] for i in range(n)) for t in swaps]
  for r in it.permutations(range(n),2):
   for i,u in enumerate(us):
    if any(u[b]==r[0] for b in r): continue
    for j,v in enumerate(us):
     if any(v[b]==r[1] for b in r): continue
     out.append((s,r,swaps[i],swaps[j],u,v))
 return sorted(out)
def follow(p,k):
 x=0
 for _ in range(k): x=p[x]
 return x
def sources(alt=False):
 if alt:
  return [a+b for a in it.product(range(2),repeat=4) for b in it.product(range(2),repeat=4) if a[0]==b[0] and a[1]!=b[1]]
 return [(a,b,c,d,a,1-b,e,f) for a,b,c,d,e,f in it.product(range(2),repeat=6)]
def path(key,src,physical=False):
 _,r,_,_,u,v=key; us=(u,v); out=[]; n=len(u)
 for body in (src[:4],src[4:]):
  deck=list(range(n))
  for a in body:
   out.append(deck[r[a]])
   if physical: deck=[deck[z] for z in us[a]]
   else: deck=tuple(map(deck.__getitem__,us[a]))
 return tuple(out)
def mask(q): return (int(q[2]==q[6]),int(q[3]==q[7]))
def dump(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def enumerate_all(n,alt=False,limit=None):
 ks=keys(n,alt); ss=sources(alt); J=co.Counter(); pri=co.Counter(); paths=set()
 if limit: ks=ks[:limit]
 def add(k,s):
  _,r,_,_,u,v=k; E=(r,u,v); P=canon(s); X=path(k,s,alt); Q=canon(X); J[(E,P,Q)]+=1
  if n==4: paths.add(X)
 for k in ks: pri[(k[1],k[4],k[5])]+=1
 if alt:
  for s in ss:
   for k in ks: add(k,s)
 else:
  for k in ks:
   for s in ss: add(k,s)
 return ks,ss,J,pri,paths
def ent(c):
 total=sum(c.values()); return -sum((x/total)*math.log2(x/total) for x in c.values() if x)
def summary(J,pri):
 result={}; targets=('F','E','P'); op={z:co.Counter() for z in 'QMRZ'}; joint={(t,z):co.Counter() for t in targets for z in op}; prior={t:co.Counter() for t in targets}
 for (e,p,q),v in J.items():
  f=e[1:]; vals={'F':f,'E':e,'P':p}; m=mask(q); obs={'Q':q,'M':m,'R':sum(m),'Z':0}
  for t in targets: prior[t][vals[t]]+=v
  for z,o in obs.items():
   op[z][o]+=v
   for t in targets: joint[t,z][vals[t],o]+=v
 for z in op:
  row={'support':len(op[z]),'H':ent(op[z]),'collision_num':sum(v*v for v in op[z].values()),'posterior':{}}
  for t in targets:
   j=joint[t,z]; h=ent(prior[t])+ent(op[z])-ent(j); by=co.defaultdict(list)
   for (x,o),v in j.items(): by[o].append(v)
   row[t]={'MI':h,'conditional':ent(j)-ent(op[z]),'support_hist':dict(sorted(co.Counter(len(x) for x in by.values()).items())),'bayes_num':sum(max(x) for x in by.values())}
  result[z]=row
 return {'total':sum(J.values()),'cells':len(J),'F_prior':dict(sorted(co.Counter(co.Counter({(e[1],e[2]):0 for e in pri}).values()).items())),'E_mult':dict(sorted(co.Counter(pri.values()).items())), 'H_prior':{t:ent(prior[t]) for t in targets},'obs':result}
def capacity():
 out=[]
 def rec(a):
  if len(a)==8:
   if a[0]==a[4] and a[1]!=a[5] and all(a[i]!=a[i+1] for i in (0,1,2,4,5,6)): out.append(tuple(a))
   return
  for x in range(min(4,max(a)+1)+1): rec(a+[x])
 rec([0]); return out
def write_joint(j,name):
 with (G/name).open('w') as f:
  for (e,p,q),v in sorted(j.items()): f.write(json.dumps([e,p,q,v],separators=(',',':'))+'\n')
def pilot():
 t=time.monotonic(); k,s,j,p,paths=enumerate_all(4); k2,s2,j2,p2,paths2=enumerate_all(4,True)
 assert k==k2 and sorted(s)==sorted(s2) and j==j2 and p==p2 and paths==paths2
 decks=list(it.permutations(range(4))); checks=0
 for x in paths:
  counts=co.Counter(tuple(d[i] for i in x) for d in decks); r=len(set(x)); expected=math.factorial(4-r)
  assert len(counts)==math.factorial(4)//expected and all(canon(c)==canon(x) and v==expected for c,v in counts.items()) and sum(counts.values())==24
  checks+=len(counts)
 a=(0,1,0,1,0,2,3,2); b=(0,1,2,1,0,2,3,2)
 assert canon(a)!=canon(b) and mask(a)==mask(b)==(0,0)
 assert summary(j,p)['total']==49152
 times=[]
 for alt in (False,True):
  start=time.monotonic(); enumerate_all(5,alt,128); times.append(time.monotonic()-start)
 forecast=sum(times)*48000/128*10+120
 dump('PILOT.json',{'n4_keys':len(k),'paths':len(paths),'orbit_checks':checks,'cases':sum(j.values()),'joint_cells':len(j),'fixture':{'full_information_bits':1,'mask_information_bits':0,'full_bayes':'1','mask_bayes':'1/2'},'timings_128':times,'forecast_seconds':forecast,'elapsed':time.monotonic()-t})
 assert forecast<8000
if __name__=='__main__':
 if sys.argv[1]=='pilot': pilot()
 elif sys.argv[1] in ('main','second'):
  t=time.monotonic(); alt=sys.argv[1]=='second'; k,s,j,p,_=enumerate_all(5,alt); write_joint(j,'second.jsonl' if alt else 'first.jsonl'); sm=summary(j,p); f=co.Counter()
  for e,v in p.items(): f[e[1:]]+=v
  sm['F_mult']=dict(sorted(co.Counter(f.values()).items())); sm['keys']=len(k); sm['sources']=len(s); sm['capacity']=len(capacity()); sm['capacity_fibers']={str(x):v for x,v in co.Counter(mask(q) for q in capacity()).items()}; sm['seconds']=time.monotonic()-t; dump('SECOND.json' if alt else 'FIRST.json',sm)
