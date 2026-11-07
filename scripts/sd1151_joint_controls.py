"""Exact reduced joint key/source sets over two complete legal key choices."""
from sd1151_sourcesat import *
from sd1151_reference import reference
def flatten(x):
 if isinstance(x,dict):return sum((flatten(x[k]) for k in sorted(x)),[])
 if isinstance(x,list):return sum(map(flatten,x),[])
 return [x]
def main():
 clock('joint_controls_before');training();rows=[]
 names=['T_POLY','H_IID','F2','F3','F_WIDE','CA_LINEAR','CA_REV','CA_RULE30','B_RUNNING','QROW','TRIROW','P_ECHO','CK_CT_LAST','C_ECHO','E_ECHO']
 for name in names:
  cases=[]
  for case in range(6):
   keys=[draw(name,1151040000+case*2+j) for j in range(2)]
   if name=='F_WIDE':
    keys=[dict(tables=[[0]*6889,[0]*6889]) for _ in range(2)];keys[1]['tables'][0][0]=1;keys[1]['tables'][1][0]=2
   for k in keys:
    if isinstance(k,dict) and 'sigma' in k:k['sigma']=list(range(83))
   b=Builder(name,lengths=[2,4],reduced=True,source_A=2);sel=b.var(0,1,'selector');flat=flatten(b.key)
   mapped=keys
   if name=='CA_LINEAR':
    from sd1151_linear import basis_from_state
    mapped=[dict(stream_basis=basis_from_state(k['state'])) for k in keys]
   for x,a,c in zip(flat,flatten(mapped[0]),flatten(mapped[1])):
    if isinstance(x,int):assert x==a==c
    else:
     if a==c:b.m.Add(x==a)
     else:b.m.AddAllowedAssignments([sel,x],[(0,a),(1,c)])
   want=set()
   for j,key in enumerate(keys):
    for word in itertools.product(range(2),repeat=6):
     pt=[list(word[:2]),list(word[2:])];ct=reference(name,key,pt);assert encode(name,key,pt)==ct
     if not any(x==y for rr in ct for x,y in zip(rr,rr[1:])):want.add((j,word))
   got=set()
   class Capture(cp.CpSolverSolutionCallback):
    def on_solution_callback(self):
     pt,ct=b.values(self);j=self.Value(sel);assert reference(name,keys[j],pt)==ct;got.add((j,tuple(sum(pt,[]))))
   s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.enumerate_all_solutions=True;s.parameters.max_time_in_seconds=60;status=s.Solve(b.m,Capture())
   assert status in (cp.OPTIMAL,cp.INFEASIBLE),(name,case,status);assert got==want,(name,case,len(got),len(want))
   cases.append(dict(case=case,legal=len(got),key_source_pairs=128,exact=True))
  rows.append(dict(id=name,cases=cases));write(R/'JOINT_CONTROLS1151.json',dict(status='IN_PROGRESS',rows=rows));print('JOINT',name,flush=True)
 write(R/'JOINT_CONTROLS1151.json',dict(status='PASS',rows=rows,packets=90,exhaustive_key_source_pairs=11520,disagreements=0,scope='Six exact joint key/source sets per listed mechanism, two complete keys and64sourcewords each. These finite key subspaces test shared key choice, not a census of the full83-site key domain.'))
 clock('joint_controls_complete')
if __name__=='__main__':main()
