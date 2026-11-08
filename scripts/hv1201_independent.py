"""Independent finite-domain M1 legality encoder, no native solver dependency.

Prouhet ranks are a six-row digit-count table; shared permutation, source
coordinates, one-letter clock memory, and each cell are explicit constraints.
No source-text, opening-tree, or language constraints are imposed.
"""
from hv1201_model import *
from ortools.sat.python import cp_model

def solve(x):
 c=x['config'];A=c['alphabet'];m=cp_model.CpModel();serial=itertools.count()
 def var(lo,hi,name):return m.new_int_var(lo,hi,name+str(next(serial)))
 def domain(vs,name):return m.new_int_var_from_domain(cp_model.Domain.from_values(vs),name)
 def element(idx,arr,lo,hi,name):
  out=var(lo,hi,name);m.add_element(idx,arr,out);return out
 p=domain(c['periods'],'period');k=domain(c['ranks'],'rank');u=domain(c['multipliers'],'multiplier');eidx=var(0,len(c['powers'])-1,'poweridx');shift=domain(c['shifts'],'shift');off=[domain(v,'offset'+str(b))for b,v in enumerate(c['body_offsets'])]
 tau=[var(0,2,'tau')for _ in range(A)];sigma=[var(0,82,'sigma')for _ in range(83)];m.add_all_different(sigma)
 if x.get('sigma'):
  for a,b in zip(sigma,x['sigma']):m.add(a==b)
 supplied=x.get('supplied')
 if supplied:
  for v,f in [(p,'period'),(k,'rank'),(u,'multiplier'),(shift,'shift')]:m.add(v==supplied[f])
  m.add(eidx==c['powers'].index(supplied['power']))
  for a,b in zip(off,supplied['offsets']):m.add(a==b)
 for a,v in x.get('tau_fixed',{}).items():m.add(tau[int(a)]==v)
 if x.get('tau')is not None:
  for a,b in zip(tau,x['tau']):m.add(a==b)
 pk=var(0,138,'pk');m.add_multiplication_equality(pk,[p,k])
 source=[]
 for a in range(A):
  power=element(eidx,[pow(a+1,e,83)for e in c['powers']],0,82,'power');prod=var(0,82*82,'prod');m.add_multiplication_equality(prod,[u,power]);sx=var(0,82,'source');m.add_modulo_equality(sx,prod+shift,83);source.append(sx)
 rankrows=[(r,z,rankmap(r)[z])for r in range(1,7)for z in range(83)]
 prev=None;pt=[];active=x.get('active_letters',list(range(A)));crib=x.get('crib',[])
 for b,raw in enumerate(x['ct']):
  if not c['carry']:prev=None
  row=raw[::-1]if c['reverse']else raw;letters=[]
  for t,g in enumerate(row):
   a=domain(active,'letter');letters.append(a)
   if b<len(crib)and t<len(crib[b])and crib[b][t]>=0:m.add(a==crib[b][t])
   mem=element(prev,tau,0,2,'memory')if prev is not None else 0
   # Add a fixed positive multiple of each possible period, avoiding negative modulo.
   base=t if t<49 else t-ALIGN[b]+off[b]
   phase=var(0,max(c['periods'])-1,'phase');shiftbase=var(0,12000,'shiftbase');m.add(shiftbase==base+mem+100*p);m.add_modulo_equality(phase,shiftbase,p)
   h=var(0,160,'h');m.add(h==phase+pk);rem=var(0,5,'rem');m.add_modulo_equality(rem,h,6);r=var(1,6,'digitclass');m.add(r==rem+1)
   sx=element(a,source,0,82,'sx');z=var(0,82,'z');m.add_modulo_equality(z,sx+7*h+5,83);s=var(0,82,'site');m.add_allowed_assignments([r,z,s],rankrows)
   if t>=49 and b:
    ex=2*b+1
    while math.gcd(ex,82)!=1:ex+=1
    s=element(s,[(pow((j+3*b)%83,ex,83)+b*b)%83 for j in range(83)],0,82,'chart')
   m.add_element(s,sigma,int(g));prev=a
  pt.append(letters[::-1]if c['reverse']else letters)
 solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=x['seconds'];solver.parameters.num_search_workers=1;solver.parameters.random_seed=1201
 solver.parameters.max_memory_in_mb=5600
 start=time.monotonic();allkeys=[]
 class Keys(cp_model.CpSolverSolutionCallback):
  def on_solution_callback(self):allkeys.append(dict(active_tau=[self.value(tau[a])for a in active],plaintext=[[self.value(a)for a in row]for row in pt]))
 if x.get('enumerate'):
  solver.parameters.enumerate_all_solutions=True;status=solver.solve(m,Keys())
 else:status=solver.solve(m)
 out=dict(status='SAT'if status in(cp_model.OPTIMAL,cp_model.FEASIBLE)else'UNSAT'if status==cp_model.INFEASIBLE else'CAPPED',seconds=time.monotonic()-start,engine='independent_CP_SAT',solver_status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts,model_variables=len(m.proto.variables),model_constraints=len(m.proto.constraints))
 if x.get('enumerate'):out['complete_keys']=allkeys;out['enumeration_complete']=status in(cp_model.OPTIMAL,cp_model.INFEASIBLE)
 if status==cp_model.MODEL_INVALID:out['validation']=m.validate();out['status']='ERROR'
 if out['status']=='SAT':out.update(key=dict(period=solver.value(p),rank=solver.value(k),multiplier=solver.value(u),power=c['powers'][solver.value(eidx)],shift=solver.value(shift),offsets=[solver.value(v)for v in off]),tau=[solver.value(v)for v in tau],sigma=[solver.value(v)for v in sigma],plaintext=[[solver.value(v)for v in row]for row in pt])
 return out
if __name__=='__main__':
 x=read(sys.argv[1]);out=solve(x);write(sys.argv[2],out)
