"""Exact incremental Boolean support-clause oracle for puzzle core proofs."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
class Oracle:
 def __init__(self,m,fs,n=83,A=27,B=9):
  self.model=m;self.n=n;self.A=A;self.pool=IDPool();self.labels=sorted({g for f in fs for g in f['edge'][:2]});self.x={g:[self.pool.id(('x',g,k)) for k in range(n)] for g in self.labels};self.a={f['id']:self.pool.id(('f',f['id'])) for f in fs};cnf=[]
  for row in self.x.values():cnf.append(row);cnf+=CardEnc.atmost(row,1,vpool=self.pool,encoding=EncType.seqcounter).clauses
  for k in range(n):
   col=[row[k] for g,row in self.x.items() if g!=n]
   if len(col)>1:cnf+=CardEnc.atmost(col,1,vpool=self.pool,encoding=EncType.seqcounter).clauses
  for f in fs:
   u,v,p,c=f['edge'];a=self.a[f['id']];rows=[set() for _ in range(n)];ph=chart(m,p,n);ch=chart(m,c,n)
   for state in range(n):
    x=state if u==n else ph[state]
    for d in steps(m,n,A):rows[x].add(ch[(state+d)%n])
   if u==v:
    cnf += [[-a,-self.x[u][x]] for x in range(n) if x not in rows[x]]
   else:
    for x in range(n):cnf.append([-a,-self.x[u][x]]+[self.x[v][y] for y in sorted(rows[x])])
    for y in range(n):cnf.append([-a,-self.x[v][y]]+[self.x[u][x] for x in range(n) if y in rows[x]])
  self.s=Solver(name='g3',bootstrap_with=cnf,use_timer=True);self.clauses=len(cnf);self.variables=self.pool.top
 def solve(self,fs,budget=10000,supplied=None,hint=None):
  assumptions=[self.a[f['id']] for f in fs]
  if supplied is not None:assumptions += [self.x[g][x] for g,x in supplied if g in self.x]
  if hint:self.s.set_phases([self.x[g][x] for g,x in hint if g in self.x])
  self.s.conf_budget(budget);start=time.monotonic();st=self.s.solve_limited(assumptions=assumptions);o=dict(status='SAT' if st is True else 'UNSAT' if st is False else 'CAPPED',seconds=time.monotonic()-start,conflict_budget=budget,stats=self.s.accum_stats())
  if st is True:
   values=set(v for v in self.s.get_model() if v>0);o['assignment']=[[g,next(k for k,v in enumerate(row) if v in values)] for g,row in self.x.items()];assert literal_witness(self.model,fs,o['assignment'],self.n,self.A)
  elif st is False:
   ids={v:k for k,v in self.a.items()};o['sufficient_ids']=[ids[v] for v in self.s.get_core() if v in ids]
  return o
 def close(self):self.s.delete()

def controls():
 clock('stage5_boolean_controls_before');rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0]
  for kind,cy in [('plant',x['ciphertext']),('fault',bad),('subset',x['ciphertext'])]:
   fs=physical_facts(cy,3,5);fs=fs[::3] if kind=='subset' else fs;oracle=Oracle(r['model'],fs,n=5,A=2,B=3);o=oracle.solve(fs,10000);ind=check(r['model'],fs,'literal',cap=10,n=5,A=2,B=3);assert o['status']==ind['status'];oracle.close();rows.append(dict(model=r['model'],kind=kind,status=o['status']))
 r=next(r for r in read(R/'CONTROLS1120.json')['rows'] if r['model']=='SYMMETRIC_RANK');x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);oracle=Oracle('SYMMETRIC_RANK',fs);o=oracle.solve(fs,10000,supplied=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])]);assert o['status']=='SAT';oracle.close()
 bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0];fs=physical_facts(bad);oracle=Oracle('SYMMETRIC_RANK',fs);o=oracle.solve(fs,10000);assert o['status']=='UNSAT';oracle.close()
 write(R/'CORE_BOOLEAN_CONTROLS1120.json',dict(status='PASS',reduced_comparisons=len(rows),rows=rows,full_supplied_key=True,full_proven_fault=True,source=pin('scripts/m92_1120_core_boolean.py')))
 write(R/'CORE_BOOLEAN_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',source=pin('scripts/m92_1120_core_boolean.py'),algorithm='One-hot coordinate variables; exact binary support clauses in both directions; sequential at-most-one naming/coordinate cardinalities. Fact assumptions permit incremental conflict reuse. SAT witnesses checked literally; final UNSAT requires unchanged independent forward-chart literal enumeration.',conflict_budgets=[2000,20000,200000],deadline_awake=11100,no_further_Eye_census_or_decode=True,threads=1))
 clock('stage5_boolean_controls_complete',checks=len(rows)+2);checkpoint('stage5 qualify exact Boolean support core oracle')
def run():
 clock('stage5_boolean_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_BOOLEAN_PROTOCOL1120.json');(G/'core_boolean.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');done=[]
 for row in c['rows']:
  if not row.get('core') or row['core']['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};oracle=Oracle(m,fs);calls=[];started=time.monotonic();hint=None
  def call(sub,budget):
   o=oracle.solve(sub,budget,hint=hint);calls.append(dict(facts=len(sub),status=o['status'],seconds=o['seconds'],conflict_budget=budget,stats=o['stats'],core=len(o.get('sufficient_ids',[]))));return o
  root=call(fs,20000)
  if root['status']=='UNSAT' and root.get('sufficient_ids'):
   ids=set(root['sufficient_ids']);fs=[f for f in fs if f['id'] in ids]
  for budget in [2000,20000,200000]:
   for f in fs.copy():
    if f['id'] in nec:continue
    if (G/'STOP_CORE_BOOLEAN').exists():raise RuntimeError('Owned helper stop requested')
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10800:break
    sub=[g for g in fs if g['id']!=f['id']];o=call(sub,budget)
    if o['status']=='UNSAT':
     ids=set(o.get('sufficient_ids',[]));smaller=[g for g in sub if g['id'] in ids];fs=smaller if smaller else sub
    elif o['status']=='SAT':nec[f['id']]=o['assignment'];hint=o['assignment']
    write(G/f'core_boolean_{m}.json',dict(facts=fs,necessary=nec,calls=calls));print('BOOLEAN',m,len(fs),sum(g['id'] in nec for g in fs),o['status'],round(o['seconds'],3),flush=True)
   if all(f['id'] in nec for f in fs):break
  oracle.close();left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60);ind=check(m,fs,'literal',cap=min(900,left));necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; Boolean proof completion only, no further Eye census or decode.')
  op=R/f'CORE_FINAL_{m}_BOOLEAN_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status']);done.append(dict(model=m,status=proof['status'],facts=len(fs)));write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_BOOLEAN_COMPLETION1120.json',dict(rows=done));clock('stage5_boolean_design_complete',model=m,status=proof['status'],facts=len(fs))
 clock('stage5_boolean_completion_complete');checkpoint('stage5 independent literal Boolean minimal-core proof completion')
if __name__=='__main__':globals()[sys.argv[1]]()
