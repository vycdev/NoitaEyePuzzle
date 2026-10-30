#!/usr/bin/env python3
import json, sys, pathlib, hashlib, itertools, math, statistics, bisect
from fractions import Fraction as F

def dump(p,x): pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def load(p): return json.loads(pathlib.Path(p).read_text())
def h(t): return hashlib.sha256(bytes.fromhex(t)).hexdigest()
def masks(t):
 a=bytes.fromhex(t); return [sum(1<<i for i,v in enumerate(a) if v==j) for j in range(3)]
def dist(a,b):
 x=masks(a);y=masks(b); n=len(bytes.fromhex(a)); return n-max(sum((x[j]&y[p[j]]).bit_count() for j in range(3)) for p in itertools.permutations(range(3)))
def pool(rows,radius=9):
 if len({r['seed'] for r in rows})!=len(rows): raise ValueError('duplicate seed')
 allc={}; draws=sum(r['draws'] for r in rows)
 if any(r['draws']<0 for r in rows): raise ValueError('negative draws')
 for i,r in enumerate(rows):
  seen=set()
  for c in r['classes']:
   t=c['tokens']; assert h(t)==c['sha256'];
   if t in seen: raise ValueError('duplicate class')
   seen.add(t); source=F(c['source']); mass=F(c['conditional']);
   if source<0 or mass<0: raise ValueError('negative mass')
   if t not in allc: allc[t]={'source':source,'mass':[F(0)]*len(rows)}
   assert allc[t]['source']==source
   allc[t]['mass'][i]=mass
 ts=sorted(allc); sources=[allc[t]['source'] for t in ts]
 raw=[[sources[j]*allc[t]['mass'][i]*rows[i]['draws'] for j,t in enumerate(ts)] for i in range(len(rows))]
 weights=[sum((raw[i][j] for i in range(len(rows))),F(0)) for j in range(len(ts))]
 # One global alignment across all positions. Exactly compute all permutations of the observed alphabet.
 mm=[masks(t) for t in ts]; perms=list(itertools.permutations(range(3))); lens=[len(bytes.fromhex(t)) for t in ts]; balls=[]
 for i,t in enumerate(ts):
  ball=[]
  for j,u in enumerate(ts):
   if lens[i]!=lens[j]: raise ValueError('length mismatch')
   best=max(sum((mm[i][a]&mm[j][p[a]]).bit_count() for a in range(3)) for p in perms)
   if lens[i]-best<=radius: ball.append(j)
  balls.append(ball)
 def choose(w):
  eligible=[i for i in range(len(ts)) if w[i]>0]
  return min(eligible,key=lambda i:(-sum((w[j] for j in balls[i]),F(0)),ts[i])) if eligible else None
 pick=choose(weights); picks=[choose(w) for w in raw]; total=sum(weights,F(0))
 def fs(x): return str(x)
 return {'draws':[r['draws'] for r in rows], 'seeds':[r['seed'] for r in rows], 'tokens':ts,'hashes':[h(t) for t in ts], 'sources':list(map(fs,sources)), 'conditional':[[fs(allc[t]['mass'][i]) for t in ts] for i in range(len(rows))], 'raw':[[fs(v) for v in w] for w in raw], 'weights':list(map(fs,weights)), 'total':fs(total), 'balls':balls,'selected':pick,'seed_selected':picks,'draw_total':draws,'normalized_defined':bool(total and draws)}

def vectors(n):
 def rec(left,k,p):
  if k==1:
   v=p+[left]; m=math.factorial(n)
   for x in v:m//=math.factorial(x)
   yield v,m
  else:
   for x in range(left+1):yield from rec(left-x,k-1,p+[x])
 return list(rec(n,n,[]))
def wquant(pairs,q):
 pairs=sorted(pairs); total=sum(m for _,m in pairs); rank=q*(total-1); lo=math.floor(rank); hi=math.ceil(rank); cum=0; vals=[]
 for value,m in pairs:
  old=cum; cum+=m
  if old<=lo<cum: a=value
  if old<=hi<cum: b=value; break
 return a+(b-a)*(rank-lo)
def bootstrap(p,plant,vs):
 if p['selected'] is None or plant is None:return None
 raw=[[F(v) for v in row] for row in p['raw']]; total=[sum(row,F(0)) for row in raw]
 selected=p['balls'][p['selected']]; planted=p['balls'][plant]
 a=[sum((row[j] for j in selected),F(0)) for row in raw]; b=[sum((row[j] for j in planted),F(0)) for row in raw]
 scale=max(total); af=[float(v/scale) for v in a]; bf=[float(v/scale) for v in b]; tf=[float(v/scale) for v in total]
 vals=[]
 for v,m in vs:
  den=sum(k*x for k,x in zip(v,tf));
  if den==0: return None
  vals.append((sum(k*(x-y) for k,x,y in zip(v,af,bf))/den,m))
 ds=[float((a[i]-b[i])/total[i]) for i in range(len(total)) if total[i]]
 return {'interval':[wquant(vals,.025),wquant(vals,.975)],'seed_sd':statistics.stdev(ds) if len(ds)>1 else None,'delta':float((sum(a)-sum(b))/sum(total)),'selected_mass':float(sum(a)/sum(total)),'plant_mass':float(sum(b)/sum(total))}
def classify(n,discovered,agreement,different,reversal,non98,lower,delta,sd):
 if not discovered:return 'DISCOVERY'
 if n==8 and non98 and agreement>=7 and lower is not None and lower>0:return 'STABLE-INFORMATION'
 if different or reversal:return 'NOISE'
 if n==4 and agreement==4 and non98 and lower is not None and lower>0 and sd is not None and delta is not None and delta>sd:return 'INFORMATION'
 return 'UNRESOLVED'

def controls(out):
 def c(t,s,m):return {'tokens':t.hex(),'sha256':hashlib.sha256(t).hexdigest(),'source':str(s),'conditional':str(m)}
 a=bytes([0]*20); b=bytes([0]*19+[1]); z=bytes([0]*10+[1]*10)
 rows=[{'seed':i,'draws':i+1,'classes':[c(a,1,F(i+1,10)),c(b,1,F(1,10)),c(z,0,1)]} for i in range(4)]
 d=pathlib.Path(out);d.mkdir(parents=True,exist_ok=True); dump(d/'fixture.json',rows);p=pool(load(d/'fixture.json'),1);dump(d/'pool.json',p)
 assert p['selected']==0 and p['balls'][0]==p['balls'][1] and sum(rows[i]['draws']*F(i+1,10) for i in range(4))==F(p['weights'][0]);
 assert pool([{'seed':1,'draws':2,'classes':[]}])['selected'] is None
 assert not pool([{'seed':1,'draws':0,'classes':[c(a,1,1)]}])['normalized_defined']
 for bad in [rows+[rows[0]], [dict(rows[0],classes=rows[0]['classes']*2)]]:
  try:pool(bad);raise AssertionError('duplicate accepted')
  except ValueError:pass
 v=vectors(4); assert len(v)==35 and sum(m for _,m in v)==256
 x=bootstrap(p,1,v); assert x['interval']==[0.0,0.0]
 # Explicit ordered samples versus compressed CDF and linear interpolation.
 pairs=[(sum(k*(i+1) for i,k in enumerate(kv)),m) for kv,m in v]
 ordered=sorted(sum(i+1 for i in q) for q in itertools.product(range(4),repeat=4))
 for q in (0,.025,.5,.975,1):
  at=q*255; expected=ordered[math.floor(at)]+(ordered[math.ceil(at)]-ordered[math.floor(at)])*(at-math.floor(at));assert wquant(pairs,q)==expected
 tests=[((8,False,8,False,False,True,1,1,0),'DISCOVERY'),((8,True,7,True,False,True,.1,1,0),'STABLE-INFORMATION'),((8,True,7,True,False,True,0,1,0),'NOISE'),((8,True,8,False,True,True,0,1,0),'NOISE'),((4,True,4,False,False,True,.1,2,1),'INFORMATION'),((4,True,4,False,False,True,.1,1,1),'UNRESOLVED'),((8,True,8,False,False,True,.1,2,1),'STABLE-INFORMATION'),((8,True,8,False,False,False,.1,2,1),'UNRESOLVED')]
 for args,expect in tests: assert classify(*args)==expect
 # Serialized arithmetic sensitivity: 64 rational fixtures each change gap after rehashing.
 changed=0
 for i in range(64):
  r=[{'seed':j,'draws':j+1,'classes':[c(a,1,F(1,2)),c(z,1,F(1,4))]} for j in range(4)]
  dump(d/'case.json',r); old=pool(load(d/'case.json'),1); o=bootstrap(old,1,v)['delta']
  for row in r:row['classes'][0]['conditional']=str(F(3,4))
  dump(d/'case.json',r); new=pool(load(d/'case.json'),1); n=bootstrap(new,1,v)['delta']; assert n>o; changed+=1
 dump(d/'report.json',{'64_changed_gaps':changed,'toy_ordered':256,'classifier_branches':len(tests),'shared_ball_distinct_centres':True,'empty_undefined':True})
 print(json.dumps(load(d/'report.json')))

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='controls':controls(sys.argv[2])
 elif mode=='pool':
  rows=load(sys.argv[2]); tag=int(sys.argv[3]); p=pool(sorted([r for r in rows if r['tag']==tag],key=lambda r:r['replicate']));dump(sys.argv[4],p);print(tag,len(p['tokens']),p['selected'],p['seed_selected'])
 elif mode=='vectors':
  v=vectors(8);assert len(v)==6435 and sum(m for _,m in v)==8**8;dump(sys.argv[2],v);print(len(v),sum(m for _,m in v))
