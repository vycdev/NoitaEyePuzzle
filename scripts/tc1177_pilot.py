"""Synthetic-only frozen power pilot, with exact contradiction localization."""
from tc1177_common import *
from tc1177_run import call
from tc1177_menu import parent
from tc1177_sources import TREE

def conditioned(seed):
 rng=random.Random(seed);offset=[sum(L[:i])for i in range(9)];P=list(range(sum(L)))
 def root(x):
  while P[x]!=x:P[x]=P[P[x]];x=P[x]
  return x
 def join(x,y):P[root(y)]=root(x)
 for i,j,k in TREE:
  for t in range(k):join(offset[i]+t,offset[j]+t)
 mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 for t,yes in enumerate(mask):
  if yes:join(t,offset[1]+t)
 edges=collections.defaultdict(set)
 def neq(a,b):
  a,b=root(a),root(b);assert a!=b;edges[a].add(b);edges[b].add(a)
 for i,j,k in TREE:neq(offset[i]+k,offset[j]+k)
 for t,yes in enumerate(mask):
  if not yes:neq(t,offset[1]+t)
 for b,n in enumerate(L):
  for t in range(n-1):neq(offset[b]+t,offset[b]+t+1)
 vals={}
 for i in range(sum(L)):
  g=root(i)
  if g not in vals:
   banned={vals[a]for a in edges[g]if a in vals};vals[g]=rng.choice([v for v in range(83)if v not in banned])
 return [[vals[root(offset[b]+t)]for t in range(n)]for b,n in enumerate(L)]
def prefix(ct,n):
 out=[]
 for row in ct:
  if n<=0:break
  out.append(row[:n]);n-=len(out[-1])
 return out

def localize(ct,seconds=120,**kw):
 from tc1177_decoder import solve
 tick=time.monotonic();N=sum(map(len,ct));trace=[]
 z=solve(ct,seconds=max(.01,seconds-.2),**kw);trace.append(dict(horizon=N,status=z['status'],seconds=z['total_seconds'],nodes=z.get('nodes')))
 if z['status']!='UNSAT':return z|dict(first_death=None,first_death_interval=[1,N]if z['status']=='CAPPED'else None,trace=trace)
 lo=0;hi=N
 while hi-lo>1:
  room=seconds-(time.monotonic()-tick)
  if room<.05:break
  mid=(lo+hi)//2;zz=solve(prefix(ct,mid),seconds=max(.01,room-.02),**kw);trace.append(dict(horizon=mid,status=zz['status'],seconds=zz['total_seconds'],nodes=zz.get('nodes')))
  if zz['status']=='SAT':lo=mid
  elif zz['status']=='UNSAT':hi=mid
  else:break
 return z|dict(first_death=hi if hi-lo==1 else None,first_death_interval=[lo+1,hi],largest_certified_sat=lo,trace=trace)

def worker(spec):return localize(**spec)
def main():
 clock('stage2_pilot_before');assert read(R/'CONTROLS1177.json')['status']=='PASS'
 protocol=dict(caps=120,solver_seconds=118,plants=[1169100000,1169100001],iid_seeds=list(range(1177600000,1177600008)),opening_seeds=list(range(1177600100,1177600108)),PASS='Both exposed1169plants SAT; every iid and opening-conditioned string independently refuted below1027cells. Contradiction cell exact only when bisection closes; caps unknown.',model='Naming-hidden A27 TOFFOLI19, no supplied letters; exact images and Hall plus complete finite branching',code=[pin(ROOT/p)for p in ['scripts/tc1177_engine.cpp','scripts/tc1177_decoder.py','scripts/tc1177_pilot.py']],binary=pin(G/'engine.dylib'))
 write(R/'PILOT_FREEZE1177.json',protocol);rows=[]
 jobs=[]
 for i in range(2):jobs.append((f'plant{i}',None,read(ROOT/f'generated/m100_1169/inputs/ladder_TOFFOLI19_{i}.json')['ct']))
 for i in range(8):
  seed=1177600000+i;r=random.Random(seed);jobs.append((f'iid{i}',seed,[[r.randrange(83)for _ in range(n)]for n in L]))
 for i in range(8):
  seed=1177600100+i;jobs.append((f'opening{i}',seed,conditioned(seed)))
 for tag,seed,ct in jobs:
  z=call(dict(ct=ct,seconds=118),f'pilot_{tag}',120,engine='pilot_worker');row=dict(kind=tag,seed=seed,status=z['status'],first_death=z.get('first_death'),interval=z.get('first_death_interval'),trace=z.get('trace'),output=pin(G/f'outputs/pilot_{tag}.json'));rows.append(row);write(R/'PILOT1177.json',dict(status='RUNNING',rows=rows));print('PILOT',canon(row),flush=True)
 passed=all(r['status']=='SAT'for r in rows[:2])and all(r['status']=='UNSAT'and r.get('interval',[1,1027])[1]<1027 for r in rows[2:]);write(R/'PILOT1177.json',dict(status='PASS'if passed else'CRIBFREE_WEAK1177',rows=rows));clock('stage2_complete',pilot='PASS'if passed else'CRIBFREE_WEAK1177')
if __name__=='__main__':main()
