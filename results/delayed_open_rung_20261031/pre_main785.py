print('785_PRE_MAIN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,ctypes,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from laws785 import *
from consumers785 import *
clock('pre_main_before')
assert read('CNF_ADMISSION.json')['label']=='CNF_ADMITS';assert len(read('CNF_ADMISSION.json')['rows'])==4
repairs=read('REPAIRS.json');repairs[0].update(clock_seconds=353.0,cohort_generated=False);repairs[1].update(clock_seconds=390.0,kind='bookkeeping',reason='Unexecuted finite-model static correction: blank test must distinguish an integer from a finite variable; no CNF or measured value existed')
repairs += [dict(phase='post_draw_pre_search',kind='no_value',counted=True,clock_seconds=493.67,reason='Faulty cap-as-solve consumer hit a None grade before adapter validation. Made missing-grade handling explicit, reran all serialized fixtures and faults unchanged.'),dict(phase='post_draw_pre_search',kind='no_value',counted=True,clock_seconds=530.0,reason='Historical rig wrapper called solve instead of nonincremental KissatQueries.solve_limited; no class produced. Changed interface call only; both original240 CPU caps retained and fresh rig runs passed.'),dict(phase='post_draw_pre_search',kind='no_value',counted=True,clock_seconds=580.0,reason='Node authentication control had left735 nominal6 clamping at effective4 for N11/A4. Selected first within-bank and first complement pair as frozen k2 requires, regenerated control-only Node rows; all256 independently replay. No study packet changed.'),dict(phase='pre_search',kind='bookkeeping',counted=False,reason='Kissat404 binding is nonincremental and has no statistics. Reused pinned774 fresh-native-query adapter before any new-law CNF pilot; conflicts remain UNMEASURED.'),dict(phase='pre_search',kind='resource_deviation',counted=False,reason='Authentication/backend probe overlapped the historical rig and planted-witness build for about1.4wall seconds, briefly giving three numerical children; then witness and rig overlapped. No process was modified outside this task. All subsequent searches use one CNF and one sampler dispatcher. Recorded as a resource-rule deviation, not hidden by idle-supervisor accounting.')]
save('REPAIRS.json',repairs);st=ledger(D/'CONTROL_LEDGER.json');st['repairs']={kind:sum(r.get('counted',False) and r['kind']==kind for r in repairs) for kind in ['logic','no_value','formatting']};seal(st)
# Recompute the historical action-support bounds, correcting the metadata term:
#91.55/104.92 include initial labelling, not recipe ordering.
model=load('count_model785',OLD/'generated/code/model518.py');baseline=[]
for a in [3,4]:
 n=11;m=2;domain=model.transposition_domain(n,m);unlab=math.factorial(n)*math.perm(n,a)*domain**a;baseline.append(dict(n=n,a=a,action_domain=domain,without_initial_deck_bits=math.log2(unlab),with_initial_deck_bits=math.log2(unlab*math.factorial(n)),qualification='upper support before no-double constraints; initial labelled deck counted separately'))
counts=read('DESCRIPTION_COUNTS.json');counts['model518_reference']=baseline
for a in [27,30]:
 for k in [4,6,8]:
  def M(n,j):return math.factorial(n)//(math.factorial(n-2*j)*2**j*math.factorial(j))
  n=83;act=M(a,k//2)*M(n-a,k//2);bank=a*n*math.comb(n-a,a)//(n-a);key=math.factorial(n)*bank*act**a;counts['rows'].append(dict(cell='N83_I',n=n,a=a,k=k,actions_per_letter=act,action_bits=math.log2(act),ordered_cyclic_banks=bank,labelled_keys=key,key_bits=math.log2(key)))
save('DESCRIPTION_COUNTS.json',counts)
# Action-only orbit census, separate from the larger set including blank S.
orbit=[]
for law in ['R','I']:
 for n,alphabets,k in [(11,[3,4],2),(83,[27,30],6)]:
  for a in alphabets:
   for z in range(128):
    p=dict(n=n,a=a,k=k,d=3,law=law);key=draw(p,random.Random(785090000+z));seen={0};todo=[0]
    while todo:
     x=todo.pop()
     for U in key['actions']:
      if U[x] not in seen:seen.add(U[x]);todo.append(U[x])
    orbit.append(dict(law=law,n=n,a=a,z=z,orbit=len(seen),rejected=False))
save('ACTION_ONLY_ORBITS.json',orbit)
check=read('CONTROL_CHECKLIST.json')
receipts={'action_counts':'DESCRIPTION_COUNTS.json','rail_shortcut':'SHORTCUT.json','flatness':'FLATNESS.json','earlier_rungs':'EARLIER_RUNGS.json','forecast':'FORECAST.json'}
for row in check:
 if row['name'] in receipts:row.update(status='DONE',receipt=receipts[row['name']])
 elif row['kind']=='DESCRIPTIVE':row.update(status='LATE_DESCRIPTIVE',receipt='planned census/projection result; zero verdict weight')
 elif row['kind']=='VERDICT':row['receipt']=[row['receipt'],'DECODER_CONTROLS.json','CATALOGUE_IDENTITY.json','PLANTED_WITNESS_SAT.json','CNF_ADMISSION.json','INSTRUMENT_GATE.json']
save('CONTROL_CHECKLIST.json',check)
pins=read('INPUT_PINS.json');extra=['results/low_density_discovery_20261031/generated/code/encoder476.py','results/low_density_discovery_20261031/generated/code/sat555.py','results/fair_packet_redteam_20261031/generated/backend/methods753.py','results/solver_portfolio_eye_20261031/direct749.py','results/lazy_deck_search_20261031/ARITHMETIC.json','results/fair_packet_redteam_20261031/BITS_LATE_DESCRIPTIVE.json','results/fair_packet_redteam_20261031/FLATNESS_LATE_DESCRIPTIVE.json']
for path in extra:
 if path not in [r['path'] for r in pins]:pins.append(dict(path=path,sha256=sha(REPO/path),bytes=(REPO/path).stat().st_size))
save('INPUT_PINS.json',pins)
save('PRE_COHORT_CONTROL_COMPLETION.json',dict(checklist=sha(D/'CONTROL_CHECKLIST.json'),real_adapter_rehearsal=sha(D/'LABEL_REHEARSAL.json'),state=sha(D/'CONTROL_LEDGER.json'),passed=True,checkpoint=clock('stage3_and_stage4_checkpoint')))
