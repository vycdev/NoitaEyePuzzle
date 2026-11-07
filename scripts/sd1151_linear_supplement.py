"""Equivalent linear-coordinate compiler controls and bounded source witnesses."""
from sd1151_sourcesat import *
from sd1151_linear import *
from sd1151_backtrack import construct
from sd1151_reference import verify,reference

def main():
 clock('linear_compiler_before');checks_=[]
 for case in range(6):
  keys=[draw('CA_LINEAR',1151098500+2*case+j) for j in range(2)];b=Builder('CA_LINEAR',lengths=[2,4],reduced=True,source_A=2);select=b.var(0,1,'selector');bases=[basis_from_state(k['state']) for k in keys]
  for i,x in enumerate(b.key['stream_basis']):b.m.AddAllowedAssignments([select,x],[(0,bases[0][i]),(1,bases[1][i])])
  got=set()
  class Capture(cp.CpSolverSolutionCallback):
   def on_solution_callback(self):
    pp,ct=b.values(self);j=self.Value(select);assert b.keyvalue(self)==keys[j];assert reference('CA_LINEAR',keys[j],pp)==ct;got.add((j,tuple(sum(pp,[]))))
  s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.enumerate_all_solutions=True;status=s.Solve(b.m);s.Solve(b.m,Capture());want=set()
  for j,k in enumerate(keys):
   for word in itertools.product(range(2),repeat=6):
    pp=[list(word[:2]),list(word[2:])];ct=reference('CA_LINEAR',k,pp)
    if not any(a==b for rr in ct for a,b in zip(rr,rr[1:])):want.add((j,word))
  assert got==want;checks_.append(dict(case=case,complete_key_source_pairs=128,legal=len(got),equal=True))
 rows=[]
 for case in range(4):
  seed=1151098900+case;key=nice_key(seed);z,r=construct('CA_LINEAR',key,[book_pool()[0]],seconds=15,seed=seed,leaf_limit=4)
  if z:
   verify(z);p=G/'witnesses/CA_LINEAR_G_NAT.json';write(p,z);r.update(verdict='WITNESS',artifact=pin(p),grammar='G_NAT');rows.append(dict(id='CA_LINEAR',**r));print('CA_SUPPLEMENT_WITNESS',flush=True);break
  rows.append(dict(id='CA_LINEAR',verdict='CAP',**r));print('CA_SUPPLEMENT_CAP',case,r.get('prunes'),flush=True)
 write(R/'LINEAR_COMPILER_CONTROLS1151.json',dict(status='PASS',packets=6,checks=checks_,key_bijection='Internal83clock coordinates are mapped bijectively to the original physical83-cell seed. No key space, encoder, alphabet, grammar, null, count or success rule changed. Dedicated six complete5^5reduced-state packets and two proved faults remain in LINEAR_CONTROLS1151.'))
 write(R/'SOURCE_SUPPLEMENT3_1151.json',dict(rows=rows,profile='Clock values equal t mod83at all synthetic copied coordinates50..93, with the remaining unconstrained clock coordinates independently drawn. This is a legal source-existence witness subspace, never the uniform-key power builder. All original capped calls remain recorded.'))
 clock('linear_compiler_complete')
if __name__=='__main__':main()
