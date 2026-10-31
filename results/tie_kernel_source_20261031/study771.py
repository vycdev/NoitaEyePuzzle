print('771_STUDY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common771 import *
def stage0():
 clock('stage0_start');native()
 save('START.json',dict(start_utc=START.isoformat(),deadline_utc=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),delivery_reserve_seconds=1500,namespace=771000000,worker_limit=2,clock='UTC elapsed conservatively charged awake on supplied never-sleeping Mac'))
 files=[ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp',ROOT/'results/flat_arm_redteam_20261030/core751.cpp']
 for folder,names in [('near_copy_source_20261031',['study767.py','common767.py','audit767.py','worker767.cjs','count767.cpp','frontier767.py']),('whole_window_source_20261031',['source757.cjs','laws757.cjs','common757.py','stage2757.py']),('map_corner_redteam_20261031',['run759.py','source759.py','stages759.py','decision759.py','core759.cpp'])]:files +=[ROOT/'results'/folder/n for n in names]
 inherited=load(OLD/'INPUT_PINS.json');save('INPUT_PINS.json',dict(status='PASS',files=[dict(path=str(f.relative_to(ROOT)),sha256=sha(f),bytes=f.stat().st_size)for f in files],inherited=inherited,unchanged_imports=['common767','audit767','run759','source759','stages759','decision759']))
 # Regenerate eight balanced frontier trials from unedited767 source/key code.
 targets={}
 for q in stream(OLD/'generated/frontier/packets.jsonl'):
  if q['id']!='WHOLE_L36_B210__K0':continue
  if len(targets)<8:targets[q['trial']]=q
  else:break
 receipts=[]
 with Node(OLD/'worker767.cjs')as node:
  for t,q in targets.items():
   s=node.call(dict(mode='source',law='WHOLE_L36_B210',trial=t));s.update(index=q['index'],w=2);source_check(s);assert independent_plain(s['pt'])['largest']<=5
   k=node.call(dict(mode='keys',A=s['A'],trial=t))['K0'];regen=W.packet(s,k,q['id'],q['stage']);
   if digest(regen)!=digest(q):print('REPLAY_DIFF',[(x,digest(regen.get(x)),digest(q.get(x)))for x in set(regen)|set(q)if digest(regen.get(x))!=digest(q.get(x))],flush=True)
   assert digest(regen)==digest(q)
   r=measured(q);nq=W.null_packet(q);nr=measured(nq);assert nr['doubles']==0
   receipts.append(dict(trial=t,object_hash=digest(q),source_hash=digest(s),row_hash=digest(r),null_hash=digest(nq),roundtrip_characters=1027))
 counts={}
 rr=list(stream(OLD/'generated/frontier/rows.jsonl'))
 for law in ['WHOLE_L36_B140','WHOLE_L36_B210','OVERLAP_L36_B140']:
  for m in ['K0','R_6_3']:
   v=[r for r in rr if r['id']==law+'__'+m and not r['control']];counts[law+'__'+m]=dict(n=len(v),CM5=sum(r['CM5']for r in v),NOBIN5=sum(r['NOBIN5']for r in v),S2_band=sum(r['gates']['S2_band']for r in v),S2=D.describe([r['S2']for r in v]),n5=dict(collections.Counter(r['component_sizes'].count(5)for r in v)),bins=[D.describe([r['bins'][k]for r in v])for k in range(5)])
 pooled={m:{k:sum(counts[law+'__'+m][k]for law in ['WHOLE_L36_B140','WHOLE_L36_B210'])for k in ['n','CM5','NOBIN5','S2_band']}for m in ['K0','R_6_3']}
 save('STAGE0_REPLAY.json',dict(status='PASS',regenerated=receipts,frontier_counts=counts,whole_pooled=pooled,owner_claims=dict(K0=dict(CM5=4,NOBIN5=14,S2_band=51),R_6_3=dict(CM5=1,NOBIN5=4,S2_band=23)),physical_codec='759 separate inverse physical decoder in every packet',null='759 own-null channel replay',original_sources='767 donor/whole-window and separate largest checks',count_scope='B140+B210 are 128 blocks total per machine; no main pooling'))
 from control771 import run
 run();checkpoint(0,status='PASS')
def kernel():
 from kernel771 import run
 native();run()
def capacity():
 from capacity771 import run
 run()
def sources():
 from source771 import run
 native();run()
def frontier():
 from campaign771 import frontier as run
 run()
def pilot():
 from campaign771 import pilot as run
 run()
def seal_precohort():
 from control771 import fixture
 from campaign771 import eligible,rank
 from decision771 import seal,state,validate
 rr=[r for r in fixture()if r['id']=='TILE_FIX__K0'][:100]
 checks=[]
 for band,small,want in [(25,10,True),(24,10,False),(25,9,False)]:
  vv=copy.deepcopy(rr)
  for i,r in enumerate(vv):r['gates']['S2_band']=i<band;r['largest']=5 if i<small else 6
  assert eligible(vv)==want;checks.append(dict(band=band,small=small,eligible=want))
 assert rank(rr,0)<rank(rr,1)
 r=load(P/'REPAIRS.json');r['pre_no_value']=[dict(event='HISTORICAL_NAMESPACE',detail='Unchanged759 import resets EDIT_NAMESPACE for767; replay uses759 environment while fresh draws use771; no fresh cipher cohort had started.'),dict(event='STORAGE_DEFAULT',detail='Inherited save default bound old directory; three tracked historical receipts restored byte-for-byte immediately and one own accidental untracked receipt removed; git status confirms old directory clean; task-local save wrapper added.'),dict(event='BRANCH_KEY_SCHEMA',detail='K0_BRANCH stores tables rather than actions; report-only kernel uses direct plaintext/ciphertext observation recount.'),dict(event='BRANCH_BOOL_INDEX',detail='NumPy bool index corrected to integer before fresh cipher; saved report-only kernel redrawn deterministically from same packets; no fresh values changed.')];save('REPAIRS.json',r);s=state()if False else load(P/'CONTROL_LEDGER.json');s['repairs']=r;s['items']['frontier_gate_rank']=dict(role='VERDICT',status='DONE',receipt='FRONTIER_CONTROL.json');seal(s);save('FRONTIER_CONTROL.json',dict(status='PASS',share_boundaries=checks,stable_tie_order=True));save('CONTROL_CHECKLIST.json',dict(status='DONE',items=s['items']))
 save('PROTOCOL.json',dict(start=START.isoformat(),namespace=771000000,stage_caps_minutes=[20,30,25,25,20,15,70],reserve_delivery_minutes=25,validation_minutes=20,main=dict(primary_n=3072,null_n=1536,baseline_n=2048,report_n=1024),shrink=['drop report-only','baseline1024','primary2048/null1024 => INCOMPLETE'],labels=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NO_ELIGIBLE_ARM','NULL_REACHES','FULL','CLEAN_CM5','CLEAN_NONE'],main_fence='769 commit visible on origin or2026-10-31T12:45:00Z',repairs='two post-cohort no-value, two logic with fresh redraws, three format; pre-cohort no-value uncapped',targets_exposed=dict(S2=66,bins=[4,11,17,34],histogram={'2':41,'3':17,'4':35,'5':18},R=363,J=111,passages=18,closures=69,merged_windows=12,merged_closures=7),off_menu=['solver','new machine/key law','K0 selection except frozen751 report-only K0_LOW','raw Eye','near-copy edits','other fences']))
 save('PRE_COHORT_SEAL.json',dict(status='SEALED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={f.name:sha(f)for f in P.iterdir()if f.suffix in ['.py','.cjs','.cpp']},settings=sha(P/'SETTINGS.json'),controls=sha(P/'CONTROL_LEDGER.json'),source_prediction=sha(P/'SOURCE_PREDICTION_SEAL.json')))
def main():
 from campaign771 import main as run
 run()
def validation():
 from validate771 import run
 run()
def preflight():
 from validate771 import preflight as run
 run()
def supplement():
 from supplement771 import run
 run()
def transitive():
 from transitive771 import run
 run()
def prepare():
 from maintenance771 import prepare as run
 run()
def report():
 from deliver771 import report as run
 run()
def package():
 from package771 import run
 run()
def rebuild_controls():
 from rebuild771 import run
 native();run()
def source_bounds():
 from maintenance771 import source_bounds as run
 run()
def eye_receipts():
 from eye_receipts771 import run
 run()
def delay_theory():
 from delay771 import run
 run()
def merge_control():
 from merge771 import run
 run()
def low_availability():
 from maintenance771 import low_availability as run
 run()
def saved_low():
 from low771 import run
 run()
def main_adapter():
 from maintenance771 import main_adapter as run
 run()
def repair1():
 from repair771 import run
 run()
def repaired_adapters():
 from power771 import serialized_parity
 serialized_parity()
 from maintenance771 import main_adapter
 main_adapter()
def repair2():
 from repair2771 import run
 run()
def restore_reports():
 from restore771 import run
 run()
def resume():
 from resume771 import run
 run()
def recover_validate():
 from reportcap771 import run
 run()
 from validate771 import run
 run()
def finish_validation():
 from validationfinish771 import run
 run()
def finish_low():
 from finishlow771 import run
 run()
def closeout():
 from finishlow771 import run as decide_low
 decide_low()
 from package771 import run as package_all
 package_all()
 from deliver771 import report as write_report
 write_report()
 from replay771 import run as replay_objects
 replay_objects()
def refresh_delivery():
 from package771 import run as package_all
 package_all()
 from deliver771 import report as write_report
 write_report()
if __name__=='__main__':globals()[sys.argv[1]]()
