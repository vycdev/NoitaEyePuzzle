"""new2088: independent M1-3 puzzle encoder with shared inverse glyph sites.

For a bijective glyph naming sigma, q[g]=sigma^{-1}(g). A cell's physical
site equals the one shared q[g], avoiding a fresh83-entry sigma element at
all1027 cells. This is the same puzzle model, not a narrower source prior.
"""
from sk1205_model import *
from ortools.sat.python import cp_model

def solve(x):
 start=time.monotonic();c=x['config'];A=c['alphabet'];r=c['r'];assert r==3 and not c['carry'];m=cp_model.CpModel();serial=itertools.count()
 def var(lo,hi,name):return m.new_int_var(lo,hi,name+str(next(serial)))
 def domain(vs,name):return m.new_int_var_from_domain(cp_model.Domain.from_values(vs),name+str(next(serial)))
 def element(idx,arr,lo,hi,name):
  out=var(lo,hi,name);m.add_element(idx,arr,out);return out
 p=domain(c['periods'],'P');k=domain(c['ranks'],'rank');u=domain(c['multipliers'],'u');ei=var(0,len(c['powers'])-1,'eidx');shift=domain(c['shifts'],'shift');offset=[domain(v,'offset')for v in c['body_offsets']];tau=[var(0,r-1,'tau')for _ in range(A)]
 inv=[var(0,82,'inverseGlyph')for _ in range(83)];m.add_all_different(inv)
 if x.get('sigma'):
  for s,g in enumerate(x['sigma']):m.add(inv[g]==s)
 if x.get('supplied'):
  kk=x['supplied']
  for v,f in[(p,'period'),(k,'rank'),(u,'multiplier'),(shift,'shift')]:m.add(v==kk[f])
  m.add(ei==c['powers'].index(kk['power']))
  for a,b in zip(offset,kk['offsets']):m.add(a==b)
 if x.get('tau')is not None:
  for a,b in zip(tau,x['tau']):m.add(a==b)
 for a,b in x.get('tau_fixed',{}).items():m.add(tau[int(a)]==b)
 pk=var(0,max(c['periods'])*max(c['ranks']),'Pk');m.add_multiplication_equality(pk,[p,k]);source=[]
 for a in range(A):
  aa=element(ei,[pow(a+1,e,83)for e in c['powers']],0,82,'sourcePower');prod=var(0,82*82,'uPower');m.add_multiplication_equality(prod,[u,aa]);s=var(0,82,'sourceSite');m.add_modulo_equality(s,prod+shift,83);source.append(s)
 rankrows=[(rr,z,rankmap(rr)[z])for rr in range(1,7)for z in range(83)];pt=[];active=x.get('active_letters',list(range(A)));crib=x.get('crib',[])
 for b,row in enumerate(x['ct']):
  rr=[];prev=None
  for t,g in enumerate(row):
   a=domain(active,'letter');rr.append(a)
   if b<len(crib)and t<len(crib[b])and crib[b][t]>=0:m.add(a==crib[b][t])
   mem=element(prev,tau,0,r-1,'memory')if prev is not None else 0;base=t if t<49 else t-ALIGN[b]+offset[b]
   positive=var(0,12000,'positiveClock');m.add(positive==base+mem+100*p);phase=var(0,max(c['periods'])-1,'phase');m.add_modulo_equality(phase,positive,p);h=var(0,max(c['periods'])*(max(c['ranks'])+1)-1,'h');m.add(h==phase+pk);rem=var(0,5,'hmod6');m.add_modulo_equality(rem,h,6);rank=var(1,6,'digitClass');m.add(rank==rem+1)
   sx=element(a,source,0,82,'source');z=var(0,82,'z');m.add_modulo_equality(z,sx+7*h+5,83);s=var(0,82,'site');m.add_allowed_assignments([rank,z,s],rankrows)
   if t>=49 and b:
    ex=2*b+1
    while math.gcd(ex,82)!=1:ex+=1
    s=element(s,[(pow((j+3*b)%83,ex,83)+b*b)%83 for j in range(83)],0,82,'chart')
   m.add(s==inv[g]);prev=a
  pt.append(rr)
 solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=max(.01,x['seconds']-(time.monotonic()-start));solver.parameters.num_search_workers=1;solver.parameters.random_seed=12052088;solver.parameters.max_memory_in_mb=5600
 allkeys=[]
 class Keys(cp_model.CpSolverSolutionCallback):
  def on_solution_callback(self):allkeys.append(dict(active_tau=[self.value(tau[a])for a in active],plaintext=[[self.value(a)for a in row]for row in pt]))
 if x.get('enumerate'):
  assert x.get('sigma'),'Fix inverse glyphs in reduced enumeration to quotient unused completions';solver.parameters.enumerate_all_solutions=True;status=solver.solve(m,Keys())
 else:status=solver.solve(m)
 out=dict(status='SAT'if status in(cp_model.OPTIMAL,cp_model.FEASIBLE)else'UNSAT'if status==cp_model.INFEASIBLE else'CAPPED',seconds=time.monotonic()-start,engine='new2088_shared_inverse_glyph_CP_SAT',solver_status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts,model_variables=len(m.proto.variables),model_constraints=len(m.proto.constraints),model_build_seconds=time.monotonic()-start-solver.wall_time)
 if x.get('enumerate'):out.update(complete_keys=allkeys,enumeration_complete=status in(cp_model.OPTIMAL,cp_model.INFEASIBLE))
 if status==cp_model.MODEL_INVALID:out.update(status='ERROR',validation=m.validate())
 if out['status']=='SAT':
  sigma=[-1]*83
  for g,q in enumerate(inv):sigma[solver.value(q)]=g
  out.update(key=dict(period=solver.value(p),rank=solver.value(k),multiplier=solver.value(u),power=c['powers'][solver.value(ei)],shift=solver.value(shift),offsets=[solver.value(a)for a in offset]),tau=[solver.value(a)for a in tau],sigma=sigma,plaintext=[[solver.value(a)for a in row]for row in pt]);check(out,c,x['ct'])
 return out
if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1])))
