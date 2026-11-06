"""Reduced exhaustive constructor comparisons and literal fault witnesses."""
from sd1151_sourcesat import *
def main():
 clock('stage2_controls_before');training();rows=[]
 names=[r['id'] for r in read(R/'TAXONOMY1151.json')['primary']]+['QROW','TRIROW','P_ECHO']+[r['id'] for r in read(R/'TAXONOMY1151.json')['secondary']]
 for name in names:
  cases=[]
  for case in range(6):
   key=draw(name,1151020000+case);b=Builder(name,fixed_key=key,lengths=[2,4],reduced=True,source_A=2)
   err=b.m.Validate();assert not err,(name,err)
   want=set()
   for word in itertools.product(range(2),repeat=6):
    pt=[list(word[:2]),list(word[2:])];ct=encode(name,key,pt)
    if not any(x==y for row in ct for x,y in zip(row,row[1:])):want.add(word)
   got=set()
   class Capture(cp.CpSolverSolutionCallback):
    def on_solution_callback(self):
     pt,ct=b.values(self);inverse_check(name,b.keyvalue(self),pt,ct);got.add(tuple(sum(pt,[])))
   solver=cp.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.enumerate_all_solutions=True;solver.parameters.max_time_in_seconds=10
   status=solver.Solve(b.m,Capture());assert status in (cp.OPTIMAL,cp.INFEASIBLE),(name,case,status)
   assert got==want,(name,case,len(got),len(want));cases.append(dict(seed=1151020000+case,exhaustive_words=64,legal=len(got),exact=True))
  rows.append(dict(id=name,cases=cases,packets=6));print('CONTROL',name,flush=True)
  write(R/'CONSTRUCTOR_CONTROLS1151.json',dict(status='IN_PROGRESS',rows=rows))
 # Mutant removes only the no-double contract; fixed all-zero difference source then becomes SAT.
 key=draw('D_DIFFERENCE',1151029999);word=[[0,0],[0,0,0,0]];statuses=[]
 for enabled in (True,False):
  b=Builder('D_DIFFERENCE',fixed_key=key,lengths=[2,4],reduced=True,source_A=2,contract=enabled)
  for rr,pr in zip(b.aa,word):
   for a,v in zip(rr,pr):b.m.Add(a==v)
  solver=cp.CpSolver();solver.parameters.num_search_workers=1;status=solver.Solve(b.m);statuses.append(str(status))
  assert status==(cp.INFEASIBLE if enabled else cp.OPTIMAL)
 faults=read(R/'TAXONOMY1151.json')['proved_faults']
 write(R/'CONSTRUCTOR_CONTROLS1151.json',dict(status='PASS',rows=rows,packets=6*len(names),complete_words=384*len(names),disagreements=0,proved_faults=faults,no_doubles_disabled_mutant=dict(plaintext=word,production=statuses[0],mutant=statuses[1],proof='Every difference is0, so each body emits the same sigma[0]at every clock. Production rejects consecutive equality; disabling exactly that check accepts the legal physical key/source. Reduced contract intentionally omits full-size support/flatness.'),qualification='Complete fixed-key source-domain controls, not an exhaustive count of the full unknown key space. Every CP result is literally forward checked; six separate full-key draws per design. Joint unknown-key witnesses are checked separately.'))
 clock('stage2_controls_complete',packets=6*len(names))
if __name__=='__main__':main()
