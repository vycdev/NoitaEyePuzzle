"""Independent literal small-puzzle enumeration versus the integer model."""
from nc1227_engine import *
def brute(obs,kind,lens,n):
 order=math.lcm(*lens);best=100;bestV=None
 trans=[]
 for q in range(order):trans.append(perm(lens,q))
 if kind=='D83':trans += [[(q-z)%n for z in range(n)]for q in range(n)]
 for names in itertools.permutations(range(n)):
  inv={g:i for i,g in enumerate(names)}
  for ps in itertools.product(trans,repeat=len(obs)):
   V={c for w,row in enumerate(obs)for g,h,c in row if ps[w][inv[g]]!=inv[h]}
   if len(V)<best:best=len(V);bestV=V
 return best,bestV
def main():
 clock('small_oracle',True);rng=random.Random(3122900000);rows=[]
 for i in range(30):
  n=5;kind,lens=[('C83',[5]),('D83',[5]),('C41_42',[2,3]),('C27_28_28',[1,2,2]),('MULTIPLY',[1,4])][i%5]
  obs=[[(rng.randrange(n),rng.randrange(n),(w,t))for t in range(3)]for w in range(2)];pool={c for r in obs for g,h,c in r}
  expected,V=brute(obs,kind,lens,n);m,x,p,v,sp=cpmodel(obs,kind,pool,alphabet=n,lens_override=lens);m.minimize(sum(v.values()));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=5;status=s.solve(m);assert status==cp_model.OPTIMAL,(i,s.status_name(status));got=int(round(s.objective_value));assert got==expected,(i,got,expected)
  key=extract(s,x,p,sp,kind,n,lens);vv={c for c,z in v.items()if s.value(z)};assert witness(obs,key,vv)
  rows.append(dict(i=i,kind=kind,minimum=got));print('oracle',i,kind,got,flush=True)
 dump('ORACLE1227',dict(status='PASS',cases=30,rows=rows,method='Independent enumeration of every small glyph naming and every pair of public transports; direct cost evaluation.'))
if __name__=='__main__':main()
