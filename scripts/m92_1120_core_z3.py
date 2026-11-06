"""Exact incremental arithmetic proof oracle for the remaining puzzle core."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check
import z3
z3.set_param('parallel.enable',False)
z3.set_param('smt.threads',1)
def inverse_fold(y):return 0 if y==0 else 2*y-1 if y<=13 else y+13 if y<=69 else 166-2*y
class Oracle:
 def __init__(self,m,fs,n=83,A=27,B=9):
  self.model=m;self.n=n;self.A=A;self.s=z3.Solver();labels=sorted({g for f in fs for g in f['edge'][:2]});self.x={g:z3.Int(f'x{g}') for g in labels};self.s.add(*[z3.And(x>=0,x<n) for x in self.x.values()]);self.s.add(z3.Distinct([x for g,x in self.x.items() if g!=n]));cache={};self.a={}
  def coord(g,c):
   if g==n or c==0:return self.x[g]
   if (g,c) not in cache:
    y=self.x[g]
    if m=='SYMMETRIC_RANK' and n==83:
     for _ in range(c):y=z3.If(y==0,0,z3.If(y<=13,2*y-1,z3.If(y<=69,y+13,166-2*y)))
    else:
     inv=[list(chart(m,c,n)).index(x) for x in range(n)];y=z3.Sum([z3.If(self.x[g]==x,inv[x],0) for x in range(n)])
    cache[g,c]=y
   return cache[g,c]
  vals=sorted({d for d in steps(m,n,A)}|{d-n for d in steps(m,n,A)});ranges=[]
  for v in vals:
   if ranges and v==ranges[-1][1]+1:ranges[-1][1]=v
   else:ranges.append([v,v])
  for f in fs:
   u,v,p,c=f['edge'];d=coord(v,c)-coord(u,p);a=z3.Bool(f'f{f["id"]}');self.a[f['id']]=a;legal=z3.Or([d==lo if lo==hi else z3.And(d>=lo,d<=hi) for lo,hi in ranges]);self.s.add(z3.Implies(a,legal))
 def solve(self,fs,cap=10,supplied=None):
  self.s.set(timeout=max(1,int(cap*1000)));started=time.monotonic()
  if supplied is not None:self.s.push();self.s.add(*[self.x[g]==x for g,x in supplied if g in self.x])
  st=self.s.check(*[self.a[f['id']] for f in fs]);o=dict(status='SAT' if st==z3.sat else 'UNSAT' if st==z3.unsat else 'CAPPED',seconds=time.monotonic()-started)
  if st==z3.sat:
   mo=self.s.model();o['assignment']=[[g,mo.eval(x,model_completion=True).as_long()] for g,x in self.x.items()];assert literal_witness(self.model,fs,o['assignment'],self.n,self.A)
  elif st==z3.unsat:
   ids={str(a):i for i,a in self.a.items()};o['sufficient_ids']=[ids[str(a)] for a in self.s.unsat_core()]
  else:o['reason']=self.s.reason_unknown()
  if supplied is not None:self.s.pop()
  return o

def controls():
 clock('stage5_arithmetic_controls_before');formula=[]
 for b in range(9):
  for x in range(83):
   y=x
   for _ in range(b):y=inverse_fold(y)
   assert y==list(chart('SYMMETRIC_RANK',b)).index(x);formula.append([b,x,y])
 rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0]
  for kind,cy in [('plant',x['ciphertext']),('fault',bad),('subset',x['ciphertext'])]:
   fs=physical_facts(cy,3,5);fs=fs[::3] if kind=='subset' else fs;o=Oracle(r['model'],fs,n=5,A=2,B=3).solve(fs,10);ind=check(r['model'],fs,'literal',cap=10,n=5,A=2,B=3);assert o['status']==ind['status'];rows.append(dict(model=r['model'],kind=kind,status=o['status']))
 r=next(r for r in read(R/'CONTROLS1120.json')['rows'] if r['model']=='SYMMETRIC_RANK');x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);o=Oracle('SYMMETRIC_RANK',fs).solve(fs,10,[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])]);assert o['status']=='SAT'
 bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0];bf=physical_facts(bad);o=Oracle('SYMMETRIC_RANK',bf).solve(bf,10);assert o['status']=='UNSAT'
 write(R/'CORE_ARITHMETIC_CONTROLS1120.json',dict(status='PASS',reduced_comparisons=len(rows),rows=rows,full_supplied_key=True,full_proven_fault=True,inverse_formula_cases=len(formula),formula_sha256=hashlib.sha256(json.dumps(formula).encode()).hexdigest(),source=pin('scripts/m92_1120_core_z3.py')))
 write(R/'CORE_ARITHMETIC_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',source=pin('scripts/m92_1120_core_z3.py'),algorithm='Incremental exact integer arithmetic with fact assumptions. The frozen SYMMETRIC_RANK inverse chart is the composed piecewise affine fold, checked at all747body/site pairs. Frozen step distances become four exact signed intervals; injective naming is global Distinct. SAT deletion witnesses are literally checked; final UNSAT must independently complete in the unchanged forward-chart C++literal enumerator.',deadline_awake=11100,Eye_censuses=0,Eye_decodes=0,threads=1))
 clock('stage5_arithmetic_controls_complete',reduced=len(rows),formula=len(formula));checkpoint('stage5 qualify exact incremental arithmetic core oracle')
def run():
 clock('stage5_arithmetic_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_ARITHMETIC_PROTOCOL1120.json');(G/'core_arithmetic.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');done=[]
 for row in c['rows']:
  if not row.get('core') or row['core']['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];assert m=='SYMMETRIC_RANK';initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};oracle=Oracle(m,fs);calls=[];started=time.monotonic()
  def call(sub,cap):
   left=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-120
   if left<=0:return dict(status='CAPPED',seconds=0)
   o=oracle.solve(sub,min(cap,left));calls.append(dict(facts=len(sub),status=o['status'],seconds=o['seconds'],core=len(o.get('sufficient_ids',[]))));return o
  root=call(fs,60)
  if root['status']=='UNSAT' and root.get('sufficient_ids'):
   ids=set(root['sufficient_ids']);fs=[f for f in fs if f['id'] in ids]
  for cap in [10,30,120]:
   for f in fs.copy():
    if f['id'] in nec:continue
    if (G/'STOP_CORE_ARITHMETIC').exists():raise RuntimeError('Owned helper stop requested')
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10800:break
    sub=[g for g in fs if g['id']!=f['id']];o=call(sub,cap)
    if o['status']=='UNSAT':
     ids=set(o.get('sufficient_ids',[]));smaller=[g for g in sub if g['id'] in ids];fs=smaller if smaller else sub
    elif o['status']=='SAT':nec[f['id']]=o['assignment']
    write(G/f'core_arithmetic_{m}.json',dict(facts=fs,necessary=nec,calls=calls));print('ARITHMETIC',m,len(fs),sum(g['id'] in nec for g in fs),o['status'],round(o['seconds'],3),flush=True)
   if all(f['id'] in nec for f in fs):break
  left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60);ind=check(m,fs,'literal',cap=min(900,left));necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; arithmetic proof completion only, no further Eye census or decode.')
  op=R/f'CORE_FINAL_{m}_ARITHMETIC_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status']);done.append(dict(model=m,status=proof['status'],facts=len(fs)));write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_ARITHMETIC_COMPLETION1120.json',dict(rows=done));clock('stage5_arithmetic_design_complete',model=m,status=proof['status'],facts=len(fs))
 clock('stage5_arithmetic_completion_complete');checkpoint('stage5 independent literal arithmetic minimal-core proof completion')
if __name__=='__main__':globals()[sys.argv[1]]()
