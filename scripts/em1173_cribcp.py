"""Small-coefficient exact crib equations, preserving all legal completions."""
from em1173_linear import *
def sample(spec,tag,seconds=30,samples=3):
 entry=time.monotonic();rows=equations(spec)
 if not rows:
  write(G/f'outputs/{tag}.linear.json',dict(equations=0,rank=0,dimension=110,forced={},rref=[],pivots=[],free=list(range(110)),solutions=[],statuses=['NO_CRIB_RANDOM_STARTS'],seconds=time.monotonic()-entry));return
 from ortools.sat.python import cp_model as cp
 red,piv=rref(rows);free=[i for i in range(110) if i not in piv];forced={str(p):red[k][-1] for k,p in enumerate(piv) if sum(x!=0 for x in red[k][:-1])==1};ct=spec['ciphertext'];cr=spec.get('crib',[[] for _ in ct]);seen=sorted({ct[j][t] for j,body in enumerate(cr) for t,a in enumerate(body) if a is not None})
 model=cp.CpModel();rs=[model.NewIntVar(1,56,f'r{a}') for a in range(27)];ys={g:model.NewIntVar(0,82,f'y{g}') for g in seen};model.AddAllDifferent(list(ys.values()))
 for j,body in enumerate(cr):
  for t,a in enumerate(body):
   if a is None:continue
   if t==0:model.Add(ys[ct[j][t]]==a)
   elif body[t-1] is not None:
    wrap=model.NewBoolVar(f'w{j}_{t}');model.Add(ys[ct[j][t]]-ys[ct[j][t-1]]==rs[body[t-1]]+a-83*wrap)
 rng=random.Random(spec.get('search_seed',1173000000));out=[];statuses=[]
 for sample in range(samples):
  left=seconds-(time.monotonic()-entry)
  if left<.1:break
  # Random objectives affect branch order, not constraints or exact legality.
  model.Maximize(sum(rng.randrange(-10,11)*a for a in rs));solver=cp.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=left/(samples-sample);solver.parameters.stop_after_first_solution=True;solver.parameters.random_seed=1173000+sample;status=solver.Solve(model);statuses.append(solver.StatusName(status))
  if status not in (cp.FEASIBLE,cp.OPTIMAL):continue
  v=[solver.Value(x) for x in rs]+[-1]*83
  for g,x in ys.items():v[27+g]=solver.Value(x)
  unused=[y for y in range(83) if y not in v[27:]];rng.shuffle(unused)
  for g in range(83):
   if v[27+g]<0:v[27+g]=unused.pop()
  assert sorted(v[27:])==list(range(83));assert all((sum(a*b for a,b in zip(row[:-1],v))-row[-1])%83==0 for row in rows);out.append(v)
 result=dict(equations=len(rows),rank=len(piv),dimension=len(free),forced=forced,rref=red,pivots=piv,free=free,solutions=out,statuses=statuses,seconds=time.monotonic()-entry,sampling='Exact signed small-coefficient crib equations with Boolean ring wrap; singleworker CP stops atfirstfeasibleperrandomobjective; unusednamingcompletedbypermutation. Notuniform/exhaustive.')
 write(G/f'outputs/{tag}.linear.json',result)
if __name__=='__main__':sample(read(sys.argv[1]),sys.argv[2],float(sys.argv[3]),int(sys.argv[4]))
