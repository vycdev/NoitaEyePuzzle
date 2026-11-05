"""Prospective raw-label BANK1 arm of the same public deck recipe.
No independent cipher coverage; at most one actual-input census for BANK1.
"""
from pd1086_common import *
RR=R/'raw_bank1';RG=G/'raw_bank1'

def freeze():
 RR.mkdir(exist_ok=True);prior=read(R/'POWER_CP1086.json');row=next(r for r in prior['rows']if r['recipe']=='BANK1');positives=[c for c in row['calls']if c['kind']=='plant'];negatives=[c for c in row['calls']if c['kind']=='null'];assert len(positives)==2 and all(c['classes']>=1 for c in positives)and all(c['status']=='COMPLETE'and c['classes']==0 for c in negatives)
 files=['pd1086_raw_first_solver.py','pd1086_cp_solver.py','pd1086_campaign.py','pd1086_eye.py','pd1086_models.py','pd1086_source.py','pd1086_raw_arm.py']
 write(R/'RAW_ARM_FREEZE1086.json',dict(before_any_fresh_recovery_plant=True,recipe='BANK1',arm='RAW_FIRST',source=pin(ROOT/'scripts/pd1086_raw_first_solver.py'),census_source=pin(ROOT/'scripts/pd1086_cp_solver.py'),files=[pin(ROOT/'scripts'/f)for f in files],cap_seconds=120,seed=1086000000,workers=1,first_power_prefixes=positives,nulls=negatives,power_justification='Each saved raw-circuit call completed its first exact feasibility solve with a legal key before later class-exhaustion capped. The rawfirstprogram is identical up to that first model and returns there. Thus2/2positivefeasibilityprefixesand2/2emptyexactnullsarealreadyobservedwithin120seconds;fullcensusUNRESOLVEDverdictsremainunchanged.No fresh owner-gate credit.',selection='FirstexactlegalCPwitness;Englishorder5scoreonsinglecandidateisreportonly. No supplied naming,classmap,book,crib,answerorplaintext reaches recovery.',source_slots=dict(pilot=17,gate=18),pilot_seed=1086500000,gate_seed=1086600000,source_law='Identicalfrozen1085joinedproselaw,18copiesandstrict1084blocknulls;freshdisjointbooksfromunusedreservedslots. Onekey/source draw, no redraw.',success='Atleast3/4pilotthen3/4freshgate;>=1007/1027correct;plantedandselectedkeysreencryptall9bodiesexactly;allresidualsconstructivelyequivalent;uniqueplaintextrequires exact. Every null must proveEMPTY. UNKNOWN fails.',schedule='Frozen as a distinct search arm ofBANK1 before any fresh cases. Run after the canonical arm; skip ifBANK1actualinputalreadyaccessed. It is not a ninth recipe or independent coverage. Exact Eye census uses unchanged raw circuit and120secondcap; one sharedBANK1accessguard.'))
 write(RR/'RECOVERY_FREEZE1086.json',dict(recipes=['BANK1'],pilot_seed=1086500000,gate_seed=1086600000,arm_freeze=pin(R/'RAW_ARM_FREEZE1086.json'),cap_seconds=120,class_cap=65536))
 clock('raw_arm_frozen_before_fresh_plants');checkpoint('freeze raw first witness BANK1 arm before all fresh cases')

def namespaces():
 import pd1086_campaign as campaign
 import pd1086_raw_first_solver as raw
 import pd1086_cp_solver as census
 import pd1086_source as source
 import pd1086_eye as eye
 for p in [RR,RG,*[RG/x for x in ['inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
 raw.G=RG;census.G=RG
 def solve(m,ct,label,**kw):return raw.solve(m,ct,'raw_'+label,**kw)
 def sources(slot,label):
  phase='gate'if label.endswith('_gate')else'pilot';rows=source.sources(18 if phase=='gate'else 17,'RAW_BANK1_'+phase);current=R/f'RAW_BANK1_{phase}_SOURCE1086.json';old=set();prior=[]
  for p in sorted(R.glob('*_SOURCE1086.json')):
   if p==current:continue
   prior.append(pin(p))
   for b in read(p)['books']:old.update([b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']])
  seen=set()
  for b in rows:
   hs={b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']};assert not hs&(old|seen),'Own-cohort source hash collision before any raw-arm plant';seen.update(hs)
  write(RR/f'FRESHNESS_{phase}1086.json',dict(status='PASS',before_any_cohort_plant=True,books=[b['book']for b in rows],prior_source_manifests=prior,raw_normalized_collapsed_and_newline_hashes_disjoint=True));checkpoint(f'raw BANK1 {phase} own-source separation before plants');return rows
 ns=dict(campaign.__dict__);ns.update(R=RR,G=RG,solve=solve,sources=sources)
 defs(ROOT/'scripts/pd1086_campaign.py',{'score_set','prepare','run','grade'},ns)
 ens=dict(eye.__dict__);ens.update(R=R,G=RG,solve=lambda m,ct,label,**kw:census.solve(m,ct,'raw_'+label,**kw),RAW_R=RR)
 nodes=[n for n in ast.parse((ROOT/'scripts/pd1086_eye.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ['load_eye','eye','readout']]
 text=ast.unparse(ast.Module(body=nodes,type_ignores=[])).replace("gate = R / f'{name}_gate_GRADE1086.json'", "gate = RAW_R / f'{name}_gate_GRADE1086.json'").replace("pin(R / 'RECOVERY_FREEZE1086.json')", "pin(RAW_R / 'RECOVERY_FREEZE1086.json')")
 assert "gate = RAW_R /"in text,'Raw gate path must be bound before any input access'
 exec(compile(text,'prospectively_frozen_raw_eye_roles','exec'),ens);return ns,ens

def merge_journal():
 p=RG/'calls.jsonl'
 if not p.exists():return
 dst=G/'calls.jsonl';old=dst.read_text()if dst.exists()else'';known={json.loads(s)['label']for s in old.splitlines()};fresh=[s for s in p.read_text().splitlines()if json.loads(s)['label']not in known]
 if fresh:
  with dst.open('a')as f:f.write('\n'.join(fresh)+'\n')

def action(which,phase=None):
 ns,ens=namespaces()
 if which in ['prepare','run','grade']:
  ns[which]('BANK1',phase)
  if which=='prepare':
   p=RR/f'BANK1_{phase}_INPUT_SEAL1086.json';x=read(p);x.update(arm='RAW_FIRST',source_manifest=pin(R/f'RAW_BANK1_{phase}_SOURCE1086.json'));write(p,x);checkpoint(f'raw BANK1 {phase} bind disjoint source manifest')
  if which=='grade':
   gp=RR/f'BANK1_{phase}_GRADE1086.json';grade=read(gp);calls=read(RR/f'BANK1_{phase}_OUTPUT_SEAL1086.json')['calls']
   for row in grade['rows']:
    own=[c for c in calls if c['i']==row['i']];row['within_frozen_call_budget']=len(own)==2 and all(c['call']['seconds']<=120 for c in own);row['success']=row['success']and row['within_frozen_call_budget'];row['null_empty']=row['null_empty']and row['within_frozen_call_budget']
   grade['successes']=sum(r['success']for r in grade['rows']);grade['passed']=grade['successes']>=3 and all(r['null_empty']for r in grade['rows']);grade['strict_call_budget_checked']=True;write(gp,grade);checkpoint(f'raw BANK1 {phase} seal strict120second budget grading')
 else:ens[which]('BANK1')
 merge_journal()

def qualify():
 import pd1086_raw_first_solver as raw
 raw.G=RG;RG.mkdir(parents=True,exist_ok=True)
 for sub in ['inputs','outputs','answers']:(RG/sub).mkdir(exist_ok=True)
 checks=[]
 for name in ['TOPDECK','H27']:
  for n in [7,8]:
   x=read(G/f'controls/cp_oracle_{name}_{n}.json');o,c=raw.solve(x['recipe'],x['ciphertext'],f'raw_control_{name}_{n}',cap=30);assert o['status']=='SAT'and tuple(map(tuple,o['witnesses'][0]['text']))in{tuple(map(tuple,v))for v in x['expected']};checks.append(c)
 for name in ['TOPDECK','PORT7','MOD3','H27']:
  x=read(G/f'controls/full_{name}.json');o,c=raw.solve(x['recipe'],x['ciphertext'],f'raw_supplied_{name}',cap=30,supplied=x['naming'],given_classmap=x['classmap']);assert o['status']=='SAT'and o['witnesses'][0]['text']==x['plaintext'];checks.append(c)
 write(RR/'CONTROLS_RAW1086.json',dict(status='PASS',checks=checks,complete_class_sets_parent=pin(R/'CONTROLS_CP1086.json'),prefix_qualification=pin(R/'RAW_ARM_FREEZE1086.json')))
 merge_journal();checkpoint('qualify raw first witness adapter before fresh cases')

def go():
 clock('raw_arm_before');f=read(R/'RAW_ARM_FREEZE1086.json')
 if(R/'BANK1_EYE_ACCESS1086.json').exists():
  write(RR/'STATUS1086.json',dict(status='SKIPPED_SHARED_ACTUAL_ACCESS_GUARD',extra_actual_calls=0));return
 for x in f['files']:assert sha(ROOT/x['path'])==x['sha256'],x['path']
 qualify()
 if clock('raw_arm_budget_check')+13*120+1200>12600:
  write(RR/'STATUS1086.json',dict(status='NOT_STARTED_TASK_TIME_LIMIT',blocker='Frozenpilot,gate/Eyeand20minutecloseoutreservedonotfit210minutes.'));return
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(RG/'score')],check=True)if RG.exists()else None
 if not(RG/'score').exists():
  RG.mkdir(parents=True,exist_ok=True);subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(RG/'score')],check=True)
 for phase in ['pilot','gate']:
  if phase=='gate'and not read(RR/'BANK1_pilot_GRADE1086.json')['passed']:break
  if phase=='gate'and clock('raw_gate_budget_check')+13*120+1200>12600:
   write(RR/'STATUS1086.json',dict(status='GATE_NOT_STARTED_TASK_TIME_LIMIT'));break
  for step in ['prepare','run','grade']:subprocess.run([PY,str(ROOT/'scripts/pd1086_raw_arm.py'),step,phase],check=True)
 if(RR/'BANK1_gate_GRADE1086.json').exists()and read(RR/'BANK1_gate_GRADE1086.json')['passed']:
  subprocess.run([PY,str(ROOT/'scripts/pd1086_raw_arm.py'),'eye'],check=True)
  if(R/'BANK1_EYE_CLASS_SEAL1086.json').exists():subprocess.run([PY,str(ROOT/'scripts/pd1086_raw_arm.py'),'readout'],check=True)
 merge_journal();clock('raw_arm_complete');checkpoint('record frozen raw BANK1 recovery arm')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='go':go()
 else:action(*sys.argv[1:])
