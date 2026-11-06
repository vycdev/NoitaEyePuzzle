"""Linear-sized exact fold-chart encoding for the remaining puzzle proof."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check
from ortools.sat.python import cp_model

def fold(y):return 0 if y==0 else 2*y-1 if y<=13 else y+13 if y<=69 else 166-2*y
class Oracle:
 def __init__(self,m,fs,n=83,A=27,B=9,fixed=None):
  self.model=m;self.n=n;self.A=A;self.m=cp_model.CpModel();labels=sorted({g for f in fs for g in f['edge'][:2]});self.x={g:self.m.new_int_var(0,n-1,f'x{g}') for g in labels};self.m.add_all_different([x for g,x in self.x.items() if g!=n]);chains={g:[x] for g,x in self.x.items()};self.flags={};cache={};self.a={}
  def coord(g,c):
   if g==n or c==0:return self.x[g]
   if m=='SYMMETRIC_RANK' and n==83:
    while len(chains[g])<=c:
     k=len(chains[g]);y=chains[g][-1];z=self.m.new_int_var(0,82,f'z{g}_{k}');bs=[self.m.new_bool_var(f'b{g}_{k}_{j}') for j in range(4)];self.m.add_exactly_one(bs)
     for j,(lo,hi,expression) in enumerate([(0,0,0),(1,13,2*y-1),(14,69,y+13),(70,82,166-2*y)]):
      self.m.add(y>=lo).only_enforce_if(bs[j]);self.m.add(y<=hi).only_enforce_if(bs[j]);self.m.add(z==expression).only_enforce_if(bs[j])
     chains[g].append(z);self.flags[g,k]=bs
    return chains[g][c]
   if (g,c) not in cache:
    inv=[list(chart(m,c,n)).index(x) for x in range(n)];z=self.m.new_int_var(0,n-1,f'z{g}_{c}');self.m.add_element(self.x[g],inv,z);cache[g,c]=z
   return cache[g,c]
  signed=sorted({d for d in steps(m,n,A)}|{d-n for d in steps(m,n,A)})
  for f in fs:
   u,v,p,c=f['edge'];a=self.m.new_bool_var(f'f{f["id"]}');self.a[f['id']]=a;d=self.m.new_int_var_from_domain(cp_model.Domain.from_values(signed),f'd{f["id"]}');self.m.add(coord(v,c)-coord(u,p)==d).only_enforce_if(a)
  if fixed:
   for g,x in fixed:
    if g in self.x:self.m.add(self.x[g]==x)
 def solve(self,fs,cap=30,hint=None):
  self.m.clear_assumptions();self.m.add_assumptions([self.a[f['id']] for f in fs]);self.m.clear_hints()
  if hint:
   p=dict(hint)
   for g,x in p.items():
    if g in self.x:self.m.add_hint(self.x[g],x)
   for (g,k),bs in self.flags.items():
    if g not in p:continue
    y=p[g]
    for _ in range(k-1):y=fold(y)
    which=0 if y==0 else 1 if y<=13 else 2 if y<=69 else 3
    for j,b in enumerate(bs):self.m.add_hint(b,int(j==which))
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=1120997000;solver.parameters.repair_hint=True;solver.parameters.hint_conflict_limit=10000
  start=time.monotonic();st=solver.solve(self.m);o=dict(status='SAT' if st in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'UNSAT' if st==cp_model.INFEASIBLE else 'CAPPED',seconds=time.monotonic()-start,branches=solver.num_branches)
  if o['status']=='SAT':o['assignment']=[[g,solver.value(x)] for g,x in self.x.items()];assert literal_witness(self.model,fs,o['assignment'],self.n,self.A)
  if o['status']=='UNSAT':
   ids={a.index:k for k,a in self.a.items()};o['sufficient_ids']=[ids[i] for i in solver.sufficient_assumptions_for_infeasibility() if i in ids]
  return o

def controls():
 clock('stage5_fold_controls_before');rows=[]
 for b in range(9):
  for x in range(83):
   y=x
   for _ in range(b):y=fold(y)
   assert y==list(chart('SYMMETRIC_RANK',b)).index(x)
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0]
  for kind,cy in [('plant',x['ciphertext']),('fault',bad),('subset',x['ciphertext'])]:
   fs=physical_facts(cy,3,5);fs=fs[::3] if kind=='subset' else fs;o=Oracle(r['model'],fs,n=5,A=2,B=3).solve(fs,10);ref=check(r['model'],fs,'literal',cap=10,n=5,A=2,B=3);assert o['status']==ref['status'];rows.append(dict(model=r['model'],kind=kind,status=o['status']))
 r=next(r for r in read(R/'CONTROLS1120.json')['rows'] if r['model']=='SYMMETRIC_RANK');x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);o=Oracle('SYMMETRIC_RANK',fs,fixed=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])]).solve(fs,20);assert o['status']=='SAT';bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0];fs=physical_facts(bad);o=Oracle('SYMMETRIC_RANK',fs).solve(fs,20);assert o['status']=='UNSAT'
 write(R/'CORE_FOLD_CONTROLS1120.json',dict(status='PASS',reduced=18,rows=rows,full_supplied=True,proven_fault=True,formula_cases=747,source=pin('scripts/m92_1120_core_fold.py')))
 write(R/'CORE_FOLD_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',source=pin('scripts/m92_1120_core_fold.py'),algorithm='Compose the exact inverse fold through shared linear/reified branch chains; exact signed-step domains and global injective naming. Hints affect search only. Every SAT witness checked literally, final UNSAT independently checked by unchanged forward-chart literal enumeration.',caps=[30,90],deadline_awake=11100,threads=1,Eye_censuses=0,Eye_decodes=0))
 clock('stage5_fold_controls_complete');checkpoint('stage5 qualify exact shared affine-fold core encoding')
def run():
 clock('stage5_fold_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_FOLD_PROTOCOL1120.json');(G/'core_fold.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');row=next(r for r in c['rows'] if r['model']=='SYMMETRIC_RANK');initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};oracle=Oracle('SYMMETRIC_RANK',fs);hint=next(iter(nec.values())) if nec else None;calls=[];started=time.monotonic()
 root=oracle.solve(fs,60,hint=hint);calls.append(dict(kind='root',**{k:v for k,v in root.items() if k!='assignment'}))
 if root['status']=='UNSAT' and root.get('sufficient_ids'):
  ids=set(root['sufficient_ids']);fs=[f for f in fs if f['id'] in ids]
 for cap in [30,90]:
  for f in fs.copy():
   if f['id'] in nec:continue
   if (G/'STOP_CORE_FOLD').exists():raise RuntimeError('Owned helper stop requested')
   left=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-90
   if left<=0:break
   sub=[g for g in fs if g['id']!=f['id']];o=oracle.solve(sub,min(cap,left),hint=hint)
   if o['status']=='UNSAT':
    ids=set(o.get('sufficient_ids',[]));smaller=[g for g in sub if g['id'] in ids];fs=smaller if smaller else sub
   elif o['status']=='SAT':nec[f['id']]=o['assignment'];hint=o['assignment']
   calls.append(dict(deleted_id=f['id'],facts=len(sub),**{k:v for k,v in o.items() if k!='assignment'}));write(G/'core_fold_progress.json',dict(facts=fs,necessary=nec,calls=calls));print('FOLD',len(fs),sum(g['id'] in nec for g in fs),o['status'],round(o['seconds'],3),flush=True)
  if all(f['id'] in nec for f in fs):break
 if [f['id'] for f in fs]==[f['id'] for f in initial['facts']]:ind=dict(initial['independent_literal'],reused_unchanged_factset=True)
 else:
  left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-45);ind=check('SYMMETRIC_RANK',fs,'literal',cap=min(300,left))
 necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs);proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; exact fold proof completion only, no Eye census or decode.')
 op=R/'CORE_FINAL_SYMMETRIC_RANK_FOLD_1120.json';write(op,proof)
 if ind['status']=='UNSAT':row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status'])
 else:row['candidate_core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),necessity=len(necessity),independent=ind['status'])
 write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_FOLD_COMPLETION1120.json',dict(status=proof['status'],facts=len(fs),necessary=len(necessity)));clock('stage5_fold_completion_complete',status=proof['status'],facts=len(fs),necessary=len(necessity));checkpoint('stage5 independently verify final affine-fold core proof attempt')
if __name__=='__main__':globals()[sys.argv[1]]()
