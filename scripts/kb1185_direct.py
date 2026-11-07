"""Independent physical-deck replay, without rotated coordinates or prefix merging."""
from kb1185_model import *
from ortools.sat.python import cp_model

def solve(m,ct,cap=60,supplied=None,fixed_h=None):
 start=time.monotonic();n=m['n'];model=cp_model.CpModel();init=[model.new_int_var(0,n-1,f'card{x}') for x in range(n)];model.add_all_different(init);H=[model.new_int_var(0,m['K']-1,f'map{a}') for a in range(m['A'])]
 if supplied is not None:
  for x,g in enumerate(supplied):model.add(init[x]==g)
 if fixed_h is not None:
  for a,c in enumerate(fixed_h):model.add(H[a]==c)
 all_letters=[]
 for b,row in enumerate(ct):
  deck=init.copy();letters=[]
  for t,g in enumerate(row):
   a=model.new_int_var(0,m['A']-1,f'letter{b}_{t}');letters.append(a);model.add_element(a,[deck[x] for x in m['bank']],g)
   if t+1==len(row):continue
   c=model.new_int_var(0,m['K']-1,f'action{b}_{t}');model.add_element(a,H,c);bo=[model.new_bool_var(f'is{b}_{t}_{k}') for k in range(m['K'])];model.add_exactly_one(bo)
   for k in range(m['K']):model.add(c==k).only_enforce_if(bo[k])
   new=[]
   for x in range(n):
    sources=[deck[u[x]] for u in m['actions']]
    if all(v.index==sources[0].index for v in sources):new.append(sources[0]);continue
    z=model.new_int_var(0,n-1,f'deck{b}_{t}_{x}');new.append(z)
    for k,v in enumerate(sources):model.add(z==v).only_enforce_if(bo[k])
   deck=new
  all_letters.append(letters)
 setup=time.monotonic()-start;s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.001,cap-setup);s.parameters.random_seed=1185900000;st=s.solve(model);out=dict(status='SAT' if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if st==cp_model.INFEASIBLE else 'UNKNOWN',backend=s.status_name(st),seconds=time.monotonic()-start,setup_seconds=setup,witnesses=[],variables=len(model.proto.variables),constraints=len(model.proto.constraints),no_prefix_merge=True,no_rotating_coordinates=True)
 assert st!=cp_model.MODEL_INVALID
 if out['status']=='SAT':
  w=dict(h=[s.value(x) for x in H],naming=[s.value(x) for x in init],plaintext=[[s.value(a) for a in row] for row in all_letters]);assert scalar(m,w['plaintext'],w['naming'],w['h'])==ct;out['witnesses'].append(w)
 return out
if __name__=='__main__':
 x=read(sys.argv[1]);write(sys.argv[2],solve(x['model'],x['ciphertext'],x['seconds'],x.get('supplied'),x.get('fixed_h')))
