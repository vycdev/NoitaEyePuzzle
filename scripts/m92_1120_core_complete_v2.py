"""Complete any bounded core proof without changing an Eye census or decoder.

CP-SAT is only an exact fact-deletion oracle. Every retained-deletion witness is
literally checked, and final UNSAT still needs the independent C++literal
finite enumerator. This helper never decrypts, selects or reimports Eye text.
"""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check
from ortools.sat.python import cp_model
class CoreCP:
 def __init__(self,m,fs,n=83,A=27,B=9):
  self.model=m;self.fs=fs;self.n=n;self.A=A;self.m=cp_model.CpModel();labels=sorted({g for f in fs for g in f['edge'][:2]});self.x={g:self.m.new_int_var(0,n-1,f'x{g}') for g in labels};self.m.add_all_different([v for g,v in self.x.items() if g!=n]);cache={}
  def coord(g,c):
   if g==n or c==0:return self.x[g]
   if (g,c) not in cache:
    inv=[list(chart(m,c,n)).index(x) for x in range(n)];z=self.m.new_int_var(0,n-1,f'z{g}_{c}');self.m.add_element(self.x[g],inv,z);cache[g,c]=z
   return cache[g,c]
  self.a={}
  for f in fs:
   u,v,p,c=f['edge'];a=self.m.new_bool_var(f'f{f["id"]}');self.a[f['id']]=a;zu,zv=coord(u,p),coord(v,c)
   if zu.index==zv.index:
    # All allowed steps are nonzero, so equal physical coordinates are false.
    self.m.add(a==0)
   else:
    distance=self.m.new_int_var_from_domain(cp_model.Domain.from_values(list(steps(m,n,A))),f'd{f["id"]}');wrap=self.m.new_bool_var(f'w{f["id"]}')
    self.m.add(zv-zu==distance-n*wrap).only_enforce_if(a)
 def solve(self,fs,cap=10):
  self.m.clear_assumptions();self.m.add_assumptions([self.a[f['id']] for f in fs]);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=1120991000
  start=time.monotonic();status=solver.solve(self.m);label='SAT' if status in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'UNSAT' if status==cp_model.INFEASIBLE else 'CAPPED';out=dict(status=label,seconds=time.monotonic()-start,branches=solver.num_branches)
  if label=='SAT':
   out['assignment']=[[g,solver.value(v)] for g,v in self.x.items()];assert literal_witness(self.model,fs,out['assignment'],self.n,self.A)
  if label=='UNSAT':
   ids={var.index:k for k,var in self.a.items()};out['sufficient_ids']=[ids[i] for i in solver.sufficient_assumptions_for_infeasibility() if i in ids]
  return out

def controls():
 clock('stage5_core_completion_controls_before');rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);facts=physical_facts(x['ciphertext'],3,5);bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0];fault=physical_facts(bad,3,5)
  for kind,fs in [('plant',facts),('fault',fault),('subset',facts[::3])]:
   cp=CoreCP(r['model'],fs,n=5,A=2,B=3).solve(fs,10);ref=check(r['model'],fs,'literal',cap=10,n=5,A=2,B=3);assert cp['status']==ref['status'] and cp['status'] in ['SAT','UNSAT'];
   if cp['status']=='UNSAT' and cp.get('sufficient_ids'):
    ids=set(cp['sufficient_ids']);assert check(r['model'],[f for f in fs if f['id'] in ids],'literal',cap=10,n=5,A=2,B=3)['status']=='UNSAT'
   rows.append(dict(model=r['model'],kind=kind,CP=cp['status'],literal=ref['status']))
 write(R/'CORE_COMPLETION_V2_CONTROLS1120.json',dict(status='PASS',rows=rows,comparisons=len(rows),source=pin('scripts/m92_1120_core_complete_v2.py')))
 write(R/'CORE_COMPLETION_V2_PROTOCOL1120.json',dict(status='EXPLANATORY_PROOF_COMPLETION_ONLY',source=pin('scripts/m92_1120_core_complete_v2.py'),reason='Complete any initially bounded core certifications under the existing Stage5deadline; no Eye census/model/key/selector/gate budget changes.',algorithm='Exact CP-SAT congruence fact-assumption oracle, monotone deletion; SAT witnesses checked literally. Final whole core UNSAT must complete in the separately written frozen forward-chart literal C++enumerator. Only core proofs are updated; original bounded receipts preserved.',caps=[5,20,60],remaining_stage5_deadline=11100,Eye_imports=0,Eye_decodes=0))
 clock('stage5_core_completion_controls_complete',checks=len(rows));checkpoint('stage5 qualify exact learned fact oracle for bounded core proof completion')
def run():
 clock('stage5_core_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_COMPLETION_V2_PROTOCOL1120.json');census=read(R/'EYE_CENSUS1120.json');completed=[]
 for row in census['rows']:
  if not row.get('core'):continue
  initial=read(ROOT/row['core']['receipt']['path'])
  if initial['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];facts=initial['facts'].copy();necessary={v['deleted_id']:v['assignment'] for v in initial['necessity']};oracle=CoreCP(m,facts);calls=[];began=time.monotonic()
  def call(sub,cap):
   left=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-120
   if left<=0:return dict(status='CAPPED',seconds=0)
   o=oracle.solve(sub,min(cap,left));calls.append(dict(facts=len(sub),status=o['status'],seconds=o['seconds'],branches=o.get('branches')));return o
  root=call(facts,60)
  if root['status']=='UNSAT' and root.get('sufficient_ids'):
   sub=[f for f in facts if f['id'] in root['sufficient_ids']]
   # Sufficient assumptions are a valid smaller UNSAT subset; preserve all
   # previous necessity witnesses that remain relevant after shrinking.
   if sub:facts=sub
  for cap in [5,20,60]:
   for f in facts.copy():
    if f['id'] in necessary:continue
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10800:break
    sub=[g for g in facts if g['id']!=f['id']];o=call(sub,cap)
    if o['status']=='UNSAT':
     ids=set(o.get('sufficient_ids',[]));smaller=[g for g in sub if g['id'] in ids];facts=smaller if smaller else sub
    elif o['status']=='SAT':necessary[f['id']]=o['assignment']
    write(G/f'core_completion_v2_{m}.json',dict(facts=facts,necessary=necessary,calls=calls))
   print('CORE_COMPLETION',m,'facts',len(facts),'necessary',sum(f['id'] in necessary for f in facts),flush=True)
   if all(f['id'] in necessary for f in facts):break
  left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60);ind=check(m,facts,'literal',cap=min(900,left));nec=[dict(deleted_id=f['id'],assignment=necessary[f['id']]) for f in facts if f['id'] in necessary]
  for v in nec:assert literal_witness(m,[f for f in facts if f['id']!=v['deleted_id']],v['assignment'])
  minimal=ind['status']=='UNSAT' and len(nec)==len(facts)
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=facts,original_facts=initial['original_facts'],necessity=nec,independent_literal=ind,checks=calls,seconds=time.monotonic()-began,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same fixed model and physical facts; explanatory proof completion only, no extra Eye census/decode.')
  op=R/f'CORE_FINAL_{m}_V2_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(facts),type=proof['type'],independent=ind['status']);completed.append(dict(model=m,status=proof['status'],facts=len(facts)))
  write(R/'EYE_CENSUS1120.json',census);write(R/'CORE_COMPLETION_V2_1120.json',dict(rows=completed,all_minimal=all(x['status']=='DELETION_MINIMAL_CERTIFIED' for x in completed)));clock('stage5_core_completion_design_complete',model=m,status=proof['status'],facts=len(facts))
 clock('stage5_core_completion_complete');checkpoint('stage5 complete independent literal minimal-core proofs')
if __name__=='__main__':globals()[sys.argv[1]]()
