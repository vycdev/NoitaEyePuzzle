"""Complete explanatory core proofs; never changes frozen recipe/census rules.

The first bounded pass is preserved. Standard monotonic deletion needs one
pass: a SAT witness after deleting f remains valid after deleting other facts.
This removes the original minimizer's unnecessary restarts and final reruns.
"""
from m91w1117_sources import *
from m91w1117_core import *
def check(m,facts,engine='cert',cap=15,n=83,A=27,B=9,supplied=None):
 start=time.monotonic();data=core_packet(m,facts,n,A,B)
 args=[str(G/engine),str(cap)]
 if supplied is not None:
  args.append('supplied');data+=str(len(supplied))+'\n'+'\n'.join(f'{g} {x}' for g,x in supplied)+'\n'
 raw=subprocess.check_output(args,input=data,text=True,timeout=cap+10);o=json.loads(raw);o['seconds']=time.monotonic()-start
 if o['status']=='SAT':assert literal_witness(m,facts,o['assignment'],n,A)
 return o
def prepare():
 clock('stage3_core_supplement_controls_before')
 for name in ['cert','literal']:subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/f'scripts/m91w1117_{name}.cpp'),'-o',str(G/name)],check=True)
 rows=[]
 for r in read(R/'CONTROLS1117.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);m=r['model'];ct=x['ciphertext'];facts=physical_facts(ct,3,5);fault=copy.deepcopy(ct);fault[0][1]=fault[0][0];bad=physical_facts(fault,3,5)
  # All full physical keys were already exhaustively enumerated independently.
  for kind,fs,expected in [('plant',facts,'SAT'),('fault',bad,'UNSAT')]:
   for name in ['cert','literal']:
    o=check(m,fs,name,cap=30,n=5,A=2,B=3);assert o['status']==expected
    rows.append(dict(model=m,kind=kind,engine=name,status=o['status'],nodes=o['nodes']))
  full=read(ROOT/r['full']['artifact']['path']);ff=physical_facts(full['ciphertext'])
  for name in ['cert','literal']:
   supplied=[(g,full['naming'].index(g)) for g in range(83)]+[(83,full['q'])]
   o=check(m,ff,name,cap=30,supplied=supplied);assert o['status']=='SAT'
   rows.append(dict(model=m,kind='full_supplied_key_1027chars',engine=name,status=o['status'],nodes=o['nodes'],key_supplied=True))
 write(R/'CORE_SUPPLEMENT_CONTROLS1117.json',dict(status='PASS',comparisons=len(rows),rows=rows,source_pins=[pin(ROOT/'scripts/m91w1117_cert.cpp'),pin(ROOT/'scripts/m91w1117_literal.cpp')],independence='Reference constructs each edge by literally walking each source step and applying forward chart arrays. It exhausts finite coordinate assignments with exact support/injectivity pruning; no production inverse decoder or native graph constructor is used.'))
 write(R/'CORE_SUPPLEMENT_PROTOCOL1117.json',dict(status='PROOF_COMPLETION_ONLY_BEFORE_SUPPLEMENT_CALLS',reason='Frozen initial180secondminimizer plus60secondPythonreference cap produced incomplete explanatory cores for some DEAD JUMP recipes. Their full Eye key censuses already completed zero; no model/key/decoder/language budget is retuned.',algorithm='Start at the previously proved UNSAT subset. Standard one-pass deletion: UNSAT drops a fact; SAT retains it with its literal witness. SAT under deletion is monotone, so earlier witnesses remain valid after further fact removal. Retry capped checks with more proof time. Check final UNSAT using separately written forward-step literal C++enumeration and all necessity witnesses literally in Python.',max_seconds_per_recipe=1100,overall_stage3_awake_deadline=8700,per_check_caps=[10,45,120],no_extra_Eye_census=True,no_Eye_decode=True,no_new_recovery_or_gate_credit=True,original_bounded_receipts_preserved=True,sources=[pin(ROOT/f'scripts/m91w1117_{n}') for n in ['cert.cpp','literal.cpp','certify.py']]))
 clock('stage3_core_supplement_controls_complete',checks=len(rows));checkpoint('stage3 qualify supplemental exact literal core proof tools')
def run():
 clock('stage3_core_supplement_before');pushed_path=R/'CORE_SUPPLEMENT_PROTOCOL1117.json'
 data=subprocess.check_output(['git','show','origin/main:'+str(pushed_path.relative_to(ROOT))]);assert hashlib.sha256(data).hexdigest()==sha(pushed_path)
 census=read(R/'EYE_CENSUS1117.json');completed=[]
 for row in census['rows']:
  original=read(ROOT/row['core']['receipt']['path'])
  if original['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];began=time.monotonic();facts=original['facts'].copy();needed={};calls=[];deadline=min(1100,8700-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-30)
  assert deadline>0
  def call(fs,cap=10,engine='cert'):
   remaining=deadline-(time.monotonic()-began)
   if remaining<=0:return dict(status='CAPPED',seconds=0,nodes=0)
   o=check(m,fs,engine,cap=min(cap,remaining));calls.append(dict(engine=engine,facts=len(fs),facts_sha256=hashlib.sha256(json.dumps([f['id'] for f in fs]).encode()).hexdigest(),status=o['status'],seconds=o['seconds'],nodes=o['nodes']));return o
  root=call(facts,60)
  if root['status']=='CAPPED':root=call(facts,60,'core')
  assert root['status']=='UNSAT',(m,root)
  # Original SAT necessity witnesses, if any, also remain valid on this subset.
  for nec in original.get('necessity',[]):
   if literal_witness(m,[f for f in facts if f['id']!=nec['deleted_id']],nec['assignment']):needed[nec['deleted_id']]=nec['assignment']
  for cap in [10,45,120]:
   for f in facts.copy():
    if f['id'] in needed:continue
    if time.monotonic()-began>deadline-60:break
    fs=[g for g in facts if g['id']!=f['id']];o=call(fs,cap)
    if o['status']=='UNSAT':facts=fs
    elif o['status']=='SAT':needed[f['id']]=o['assignment']
    write(G/f'core_progress_{m}.json',dict(facts=facts,needed=needed,checks=calls,seconds=time.monotonic()-began))
   print('CORE_SUPPLEMENT',m,'facts',len(facts),'necessary',sum(f['id'] in needed for f in facts),'seconds',round(time.monotonic()-began,3),flush=True)
   if all(f['id'] in needed for f in facts):break
  remaining=max(1,deadline-(time.monotonic()-began));ind=call(facts,min(180,remaining),'literal')
  necessity=[dict(deleted_id=f['id'],assignment=needed[f['id']]) for f in facts if f['id'] in needed]
  for nec in necessity:assert literal_witness(m,[f for f in facts if f['id']!=nec['deleted_id']],nec['assignment'])
  minimal=len(necessity)==len(facts) and ind['status']=='UNSAT'
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',type=original['type'],original_facts=original['original_facts'],facts=facts,necessity=necessity,independent_literal=dict(ind,literal=True,implementation='independently written forward-step C++finite literal enumeration',source=pin(ROOT/'scripts/m91w1117_literal.cpp')),checks=calls,seconds=time.monotonic()-began,prior_bounded_receipt=row['core']['receipt'],scope='Proof completion of the same frozen physical exclusion. No new Eye census or decode; no model/gate changes.')
  op=R/f'CORE_FINAL_{m}_1117.json';write(op,proof)
  row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(facts),type=proof['type'],independent=ind['status']);completed.append(dict(model=m,status=proof['status'],facts=len(facts),seconds=proof['seconds']))
  write(R/'EYE_CENSUS1117.json',census);write(R/'CORE_SUPPLEMENT1117.json',dict(rows=completed,all_minimal=all(r['status']=='DELETION_MINIMAL_CERTIFIED' for r in completed)))
  clock('stage3_core_supplement_recipe_complete',model=m,status=proof['status'],facts=len(facts))
 clock('stage3_core_supplement_complete');checkpoint('stage3 complete deletion-minimal independent literal core proofs')
if __name__=='__main__':globals()[sys.argv[1]]()
