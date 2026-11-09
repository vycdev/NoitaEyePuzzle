"""Exact legal-host release objective, never a chart-family substitution."""
from s3c1230_release_model import *
from s3c1230_data import corpus
from s3c1230_verify import physical
PROV=read(G/'pins/tie_provenance.json');TARGETS=sorted({tuple(e['target'])for e in PROV if e['kind']=='copy'});VAR={tuple(c)for v in skeleton()['variants'].values()for c in v};POOLS={'P_ALL':TARGETS,'P_S3':[c for c in TARGETS if c in VAR]}
class DSU:
 def __init__(self):self.p={}
 def find(self,a):
  a=tuple(a);self.p.setdefault(a,a)
  if self.p[a]!=a:self.p[a]=self.find(self.p[a])
  return self.p[a]
 def join(self,a,b):
  a,b=self.find(a),self.find(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
def release_plant(d,lang,seed,count,pool):
 rng=random.Random(seed)
 for attempt in range(10000):
  V=set(rng.sample(POOLS[pool],count));uf=DSU()
  for e in PROV:
   if not(e['kind']=='copy'and tuple(e['target'])in V):uf.join(e['source'],e['target'])
  if all(uf.find(e['source'])!=uf.find(e['target'])for e in PROV if e['kind']=='copy'and tuple(e['target'])in V):break
 else:raise RuntimeError('VARIANT_SELECTION_CAP')
 raw={};provenance=[]
 for b,n in enumerate(L):
  book,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);provenance.append(dict(book=book,offset=off,length=n))
  for t,c in enumerate(s[off:off+n]):raw[b,t]=ABC.index(c)
 vals={uf.find(c):raw[uf.find(c)]for c in raw};neq={(uf.find(e['source']),uf.find(e['target']))for e in PROV if e['kind']=='copy'and tuple(e['target'])in V}
 for _ in range(1000):
  bad=[(a,b)for a,b in neq if vals[a]==vals[b]]
  if not bad:break
  for a,b in bad:vals[b]=rng.choice([x for x in range(27)if x!=vals[a]])
 assert all(vals[a]!=vals[b]for a,b in neq)
 pt=[[vals[uf.find((b,t))]for t in range(n)]for b,n in enumerate(L)];k,sigma=draw(seed+900000,d);ct=encode(d,k,sigma,pt)
 return dict(host=d,ct=ct,pool=POOLS[pool]),dict(plaintext=pt,key=k,sigma=sigma,V=sorted(V),language=lang,count=count,pool=pool,provenance=provenance)
def valid_ties(pt,V):
 V=set(map(tuple,V));return all(pt[e['source'][0]][e['source'][1]]==pt[e['target'][0]][e['target'][1]]for e in PROV if not(e['kind']=='copy'and tuple(e['target'])in V))
def solve_release(spec,cap):
 tick=time.monotonic();d=spec['host'];attempts=[];best=None;global_lower=10**9;keys=spec.get('keys',d['orientation_keys']);unknown=False
 for k in keys:
  left=cap-(time.monotonic()-tick)
  if left<.05:unknown=True;global_lower=0;break
  built,rr=construct_release(spec,k)
  if built is None:attempts.append(dict(key=k,status='ROOT_UNSAT'));continue
  m,xs,aa,v=built;s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1230;s.parameters.max_time_in_seconds=max(.01,min(left,cap/len(keys)));st=s.solve(m);name=s.status_name(st)
  lb=math.ceil(s.best_objective_bound-1e-6)if st!=cp_model.INFEASIBLE else None;attempts.append(dict(key=k,status=name,lower=lb,seconds=s.wall_time,branches=s.num_branches,conflicts=s.num_conflicts))
  if lb is not None:global_lower=min(global_lower,lb)
  if st not in (cp_model.OPTIMAL,cp_model.INFEASIBLE):unknown=True
  if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
   inv=[s.value(x)for x in xs];sigma=[inv.index(x)for x in range(83)];pt=[[s.value(a)for a in row]for row in aa];V=sorted(c for c,z in v.items()if s.value(z));assert valid_ties(pt,V);assert encode(d,k,sigma,pt)==spec['ct'];o=dict(key=k,sigma=sigma,plaintext=pt,V=V,cost=len(V),exact_reencryption=True)
   if best is None or o['cost']<best['cost']:best=o
   if not V:return dict(status='OPTIMAL',k_min=0,lower=0,upper=0,witness=best,seconds=time.monotonic()-tick,attempts=attempts)
 if global_lower==10**9 and len(attempts)==len(keys):return dict(status='NO_SOLUTION_AT_COST_CAP'if spec.get('max_cost')is not None else'INFEASIBLE',lower=spec['max_cost']+1 if spec.get('max_cost')is not None else None,upper=None,k_min=None,seconds=time.monotonic()-tick,attempts=attempts)
 upper=best['cost']if best else None;lower=min(global_lower,upper)if upper is not None else global_lower
 exact=upper is not None and lower==upper and len(attempts)==len(keys)
 return dict(status='OPTIMAL'if exact else'UNKNOWN',k_min=upper if exact else None,lower=lower,upper=upper,witness=best,seconds=time.monotonic()-tick,attempts=attempts)
if __name__=='__main__':write(sys.argv[2],solve_release(read(sys.argv[1]),float(sys.argv[3])))
