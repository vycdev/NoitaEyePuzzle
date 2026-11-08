"""Exact hidden-reader/naming deck puzzle decoder, sparse rotating coordinates.

This adapts KBEAM's exact existence circuit, including its common +1 rotation.
Every reader, glyph naming and class-action slot stays hidden unless supplied.
All cells constrain shared key variables at once; no language score is used.
"""
from fd1194_model import *
from ortools.sat.python import cp_model

def solve(x):
 start=time.monotonic();m=x['model'];ct=x['ct'];crib=x.get('crib');cap=x['seconds'];n=m['n'];A=m['A'];K=m['K'];enum=x.get('enumerate',False)
 cp=cp_model.CpModel();sig=[cp.new_int_var(0,n-1,f'sig{i}')for i in range(n)]
 if not x.get('mutant'):cp.add_all_different(sig)
 rho=[cp.new_int_var_from_domain(cp_model.Domain.from_values(m['pool']),f'read{a}')for a in range(A)];cp.add_all_different(rho)
 H=[cp.new_int_var(0,K-1,f'h{c}')for c in range(m['C'])]
 fixed=x.get('key',{})
 for label,vs in [('sigma',sig),('readers',rho),('h',H)]:
  if label in fixed:
   for v,k in zip(vs,fixed[label]):cp.add(v==k)
 nodes=[dict(parent=-1,g=-1,t=-1,children={},forced=-1)];paths=[]
 for b,row in enumerate(ct):
  p=0;path=[]
  for t,g in enumerate(row):
   if g not in nodes[p]['children']:
    nodes[p]['children'][g]=len(nodes);nodes.append(dict(parent=p,g=g,t=t,children={},forced=-1))
   p=nodes[p]['children'][g];path.append(p)
   if crib and crib[b][t]>=0:
    old=nodes[p]['forced'];a=crib[b][t]
    if old>=0 and old!=a:cp.add(False)
    nodes[p]['forced']=a
  paths.append(path)
 # U_i = tau_i composed +1. E_t[x]=physical_deck_t[x-moves].
 taus=[[u[(z-1)%n]for z in range(n)]for u in m['actions']]
 changed=[z for z in range(n)if any(tau[z]!=z for tau in taus)]
 shifted={};after={0:sig};letters={}
 for v in range(1,len(nodes)):
  z=nodes[v];t=z['t'];moves=max(0,t-m['frozen']);s=moves%n;deck=after[z['parent']]
  if s not in shifted:
   shifted[s]=[]
   for a,r in enumerate(rho):
    if s==0:shifted[s].append(r)
    else:
     q=cp.new_int_var(0,n-1,f'r{a}shift{s}');cp.add_modulo_equality(q,r+s,n);shifted[s].append(q)
  a=cp.new_int_var(0,A-1,f'a{v}');letters[v]=a
  if z['forced']>=0:cp.add(a==z['forced'])
  ix=cp.new_int_var(0,n-1,f'ix{v}');cp.add_element(a,shifted[s],ix);cp.add_element(ix,deck,z['g'])
  if not z['children']:continue
  if t<m['frozen']:after[v]=deck;continue
  action=cp.new_int_var(0,K-1,f'act{v}');cp.add_element(a,[H[c]for c in m['classes']],action)
  new=deck.copy()
  for pos in changed:
   site=(pos+s)%n;q=cp.new_int_var(0,n-1,f'E{v}_{site}');new[site]=q;cp.add_element(action,[deck[(tau[pos]+s)%n]for tau in taus],q)
  after[v]=new
 setup=time.monotonic()-start;s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1194000000;s.parameters.max_time_in_seconds=max(.001,cap-setup)
 s.parameters.cp_model_presolve=True;s.parameters.symmetry_level=0
 out=dict(setup_seconds=setup,variables=len(cp.proto.variables),constraints=len(cp.proto.constraints),events=len(nodes)-1,changed_sites=changed,cap_seconds=cap,witnesses=[])
 keysets=set()
 class Collector(cp_model.CpSolverSolutionCallback):
  def on_solution_callback(self):
   keysets.add(json.dumps([[self.value(v)for v in vs]for vs in (sig,rho,H)],separators=(',',':')))
 if enum:
  s.parameters.enumerate_all_solutions=True;status=s.solve(cp,Collector())
 else:status=s.solve(cp)
 assert status!=cp_model.MODEL_INVALID,s.response_stats()
 out.update(status='SAT'if status in (cp_model.OPTIMAL,cp_model.FEASIBLE)else'UNSAT'if status==cp_model.INFEASIBLE else'CAPPED',backend=s.status_name(status),seconds=time.monotonic()-start,branches=s.num_branches,conflicts=s.num_conflicts)
 if enum:out.update(keysets=sorted(keysets),enumeration_complete=status in(cp_model.OPTIMAL,cp_model.INFEASIBLE))
 if status in(cp_model.OPTIMAL,cp_model.FEASIBLE)and not enum:
  key={label:[s.value(v)for v in vs]for label,vs in [('sigma',sig),('readers',rho),('h',H)]};pt=[[s.value(letters[v])for v in path]for path in paths]
  if not x.get('mutant'):
   assert independent(m,key,pt)==ct
   assert not crib or all(c<0 or c==a for r,q in zip(pt,crib)for a,c in zip(r,q))
  out['witnesses']=[dict(key=key,plaintext=pt,exact_reencryption=not x.get('mutant'))]
 return out

if __name__=='__main__':
 x=read(sys.argv[1]);write(sys.argv[2],solve(x))
