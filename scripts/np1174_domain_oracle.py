"""Independent complete finite-domain oracle for propagation and matching."""
from np1174_controls import native_case
from np1174_solver import *
rows=[]
for seed in range(1174202000,1174202120):
 rng=random.Random(seed);N=5;P=2;domains=[rng.randrange(1,32) for _ in range(N)];ph=[];supports=[]
 for p in range(P):
  masks=[[rng.randrange(1,32) for _ in range(N)] for _ in range(3)];s=np.zeros((3,N,2),dtype=np.uint64);s[:,:,0]=masks;ph.append((list(range(N)),list(range(3)),s));supports.append(masks)
 brute=set()
 for ids in itertools.product(range(3),repeat=P):
  for q in itertools.permutations(range(N)):
   if all(domains[g]>>q[g]&1 and all(supports[p][ids[p]][g]>>q[g]&1 for p in range(P)) for g in range(N)):brute.add((ids,q))
 got=native_case(N,ph,'domain_'+str(seed),domains=domains);actual={(tuple(x['ids']),tuple(x['q'])) for x in got['solutions']};assert actual==brute,(seed,len(actual),len(brute));rows.append(dict(seed=seed,solutions=len(brute),pass_exact_set=True))
write(R/'DOMAIN_ORACLE1174.json',dict(cases=len(rows),tuples_per_case=1080,unsat_cases=sum(r['solutions']==0 for r in rows),multi_solution_cases=sum(r['solutions']>1 for r in rows),rows=rows));print('PASS',len(rows),flush=True)
