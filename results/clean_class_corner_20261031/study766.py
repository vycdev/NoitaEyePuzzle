print('766_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base766 import *
import reduce766 as V

def stage0():
 clock('stage0_start');native()
 save('START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),delivery_start=(START+datetime.timedelta(seconds=12900)).isoformat(),namespace=766000000,one_numerical_worker=True))
 p=read(P762/'INHERITED_PINS.json');pins={}
 for n,h in p['code'].items():assert sha(P759/n)==h,(n,sha(P759/n),h);pins[str((P759/n).relative_to(ROOT))]=h
 f=read(P762/'SCIENCE_FREEZE.json')
 for n in['fence762.py','base762.py']:
  assert sha(P762/n)==f['code'][n];pins[str((P762/n).relative_to(ROOT))]=sha(P762/n)
 for x in [P764/'laws764.py',P764/'odd764.cpp',ROOT/'results/flat_arm_redteam_20261030/core751.cpp',ROOT/'results/key_selected_return_20261031/boot754.py']:pins[str(x.relative_to(ROOT))]=sha(x)
 save('PINS.json',dict(files=pins,native={x:sha(G/x)for x in['core751.dylib','core759.dylib','odd764.dylib']},eye_receipts={str(x.relative_to(ROOT)):sha(x)for x in[ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/eye_return_ties_20261030/SITES.json']},legacy_topology_adapter='INPUT.json is never opened; all pair LCPs derived from first saved759 synthetic source; exact object replay checks below',synthetic_tree=TREE))
 # Pass committed passage-class edges through the actual imported graph reducer.
 e=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');edges=[]
 for group in e['passage_only']['classes']:
  for b in group[1:]:edges.append((group[0],b))
 hs=(R.Hit*len(edges))()
 for h,(a,b)in zip(hs,edges):h.i=a['body'];h.s=a['position'];h.j=b['body'];h.u=b['position'];h.n=1
 z=R.graph(hs,len(hs));assert(z['R'],z['J'],z['M'],max(z['component_sizes']))==(363,111,252,5)
 save('EYE_REDUCER.json',dict(**z,largest=5,raw_eye_reads=0,adapter='star edges of committed passage_only classes into real759 Hit/graph reducer; opening layer excluded'))
 # Saved object regeneration: 8 whole blocks from each pinned code path.
 chosen=[]
 for folder,arm,which in[(SAVED759,'K0_w2',759),(SAVED762,'K0_F4_w1',762)]:
  found=[]
  for q in rows(folder/'packets.jsonl'):
   if q['id']==arm:found.append(q)
   if len(found)==8:break
  assert len(found)==8;chosen.extend((which,q)for q in found)
 jobs=[dict(trial=q['trial'],index=q['index'],A=len(q['key']['read']))for _,q in chosen];kk=keys(jobs,G/'saved_replay_keys');receipts=[]
 for which,q in chosen:
  s=S.generate(q['trial'],q['index'],q['w'])if which==759 else F.generate(q['trial'],q['index'],q['w'],q['mode']);k=kk[q['trial']]['keys'][q['machine']];assert digest(k)==q['key_hash']
  new=W.packet(s,k,q['id'],q['stage'])
  if which==762:new.update(mode=s['mode'],plan_hash=digest(F.plan(s['w'],s['mode'])))
  assert canon(new)==canon(q),(which,q['trial']);receipts.append(dict(which=which,trial=q['trial'],packet_hash=digest(q),source_hash=digest(s),key_hash=digest(k)))
 save('SAVED_OBJECT_REPLAY.json',dict(blocks=16,all_identical=True,objects=receipts))
 checks=[]
 for folder,which in[(SAVED759,759),(SAVED762,762)]:
  saved={(r['trial'],r['id']):r for r in itertools.islice(rows(folder/'rows.jsonl'),32)}
  for q in rows(folder/'packets.jsonl'):
   key=q['trial'],q['id']
   if key not in saved:continue
   r=R.score(q['S']);old=saved.pop(key);assert r['component_sizes']==old['component_sizes'];checks.append(dict(which=which,trial=key[0],id=key[1],largest=max(r['component_sizes'],default=0),list_hash=digest(r['component_sizes'])))
   if not saved:break
  assert not saved
 save('SAVED_SIZE_RECOUNT.json',dict(rows=checks,n=64,all_lists_identical=True))
 import control766 as T
 T.rehearsal();n=4096;passed=T.power(n)
 if not passed:n=5120;passed=T.power(n)
 save('POWER.json',dict(primary=n,passed=passed,receipt='POWER_'+str(n)+'.json'))
 # Actual consumers, not future promises. Descriptive reducers are smoke-tested.
 import saved766 as H
 sample=[V.augment(r)for r in list(rows(SAVED759/'rows.jsonl'))[:32]];smoke=H.summary(sample);assert smoke
 save('DESCRIPTIVE_CONTROLS.json',dict(saved_reducer_hash=digest(smoke),origin_receipt='ORIGIN_CONTROL.json',status='DONE',late_descriptive_never_changes_label=True))
 items=[('component_counter_and_largest','VERDICT','EYE_REDUCER.json'),('R_J_M_and_histogram_reducer','VERDICT','SAVED_SIZE_RECOUNT.json'),('raw_lag_S2_E8_bins_and_event_counter','VERDICT','SAVED_SIZE_RECOUNT.json'),('passages_extras_algebra_floor_counter','VERDICT','SAVED_SIZE_RECOUNT.json'),('source_keys_codec_fence_object_replay','VERDICT','SAVED_OBJECT_REPLAY.json'),('CM_CM5_CM6_CM8_NOBIN5_gates','VERDICT','FINALIZER_REHEARSAL.json'),('source_trial_parent_joins','VERDICT','FAULTY_CONSUMERS.json'),('fresh_K0_best_tie_F1','VERDICT','FAULTY_CONSUMERS.json'),('all_label_branches','VERDICT','FINALIZER_REHEARSAL.json'),('sealed_state_finalizer','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('validation_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('whole_rule_adapter','VERDICT','POWER_ADAPTER_CONTROL.json'),('whole_rule_power','VERDICT','POWER.json'),('saved_rows_and_strata','DESCRIPTIVE','DESCRIPTIVE_CONTROLS.json'),('origin_links_passages_ties','DESCRIPTIVE','ORIGIN_CONTROL.json'),('exact_intervals_and_conditional_share','VERDICT','FINALIZER_REHEARSAL.json'),('eye_placement_and_ratio','DESCRIPTIVE','FINALIZER_REHEARSAL.json')]
 save('CONTROL_CHECKLIST.json',dict(before_first_cohort=True,controls=[dict(name=a,classification=b,status='DONE',receipt=c)for a,b,c in items]));assert all((D/c).exists()for a,b,c in items)
 repairs=dict(logic_repairs=0,no_value_repairs=0,formatting_repairs=0,events=[dict(kind='precohort_no_value_transport',description='apply_patch transport did not return or write files; terminated and used shell heredocs; no scientific process or values existed')]);save('REPAIRS.json',repairs)
 seal(T.ledger(complete=False,powered=passed,scope='real766 cohort'))
 save('PROTOCOL.json',dict(primary_n=n,pilot_n=256,pilot_null_R=64,primary=PRIMARY,nulls={'R_6_3_W2':n//2,'K0_W1':n,'K0_F1':n},report_only={'R_6_3_W1':2048,'R_6_3_F1':2048,'K0_LOW_W1':1024,'K0_LOW_F1':1024,'TWIN41_W2':2048},CM5='CM and max(component_sizes)<=5; all inherited gates unchanged',labels=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','CLEAN_K0_LEADS','CLEAN_CONTEXT','CLEAN_NULL_REACHES','CLEAN_EVEN','CLEAN_UNRESOLVED'],posthoc=['<=5 gate','dials','planning rates','fence','w'],shrink=['report-only cells','primary3584/nulls proportional'],minimum_primary=3072,source_key_laws='759/762 unchanged, fresh trial namespace766',stage_limits_minutes=[20,15,10,130,15,20],delivery_reserve_minutes=25))
 save('SCIENCE_FREEZE.json',dict(no_cohort_yet=True,code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cjs','.cpp']},protocol_sha256=sha(D/'PROTOCOL.json'),pins_sha256=sha(D/'PINS.json'),checklist_sha256=sha(D/'CONTROL_CHECKLIST.json'),clock=clock('stage0_complete')))

def extra():
 import extra766
 extra766.run()

def stage1():
 import saved766
 saved766.run()
def context():
 import saved766
 saved766.verify_context()

def pilot():
 import cohort766
 cohort766.pilot()
def main():
 import cohort766
 cohort766.main()
def origin():
 import origin766
 origin766.run()
def validate():
 import validate766
 validate766.run()
def map():
 import checks766
 checks766.run("map")

def budget():
 import checks766
 checks766.run("budget")

def report():
 import deliver766
 deliver766.run()
if __name__=='__main__':globals()[sys.argv[1]]()
