print('762_STUDY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base762 import *
import fence762 as F
import decision762 as V
from watch762 import child
LOW=None
def low_keys():
 global LOW
 if LOW is not None:return LOW
 path=R.LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'
 result={'en':[],'fi':[]}
 if not path.exists():save('LOW_AUDIT.json',dict(status='NOT_RUN',blocker='named lane3 packet file absent'));LOW=result;return result
 for q in rows(path):
  if q['id']=='K0_LOW' and not q['control']:result[q['language']].append(dict(saved_trial=q['trial'],key=q['key']))
 assert all(len(result[l])>=512 for l in result)
 checks=[]
 for lang in ['en','fi']:
  for ix in range(4):
   q=result[lang][ix];k=q['key'];A=len(k['read']);N=83
   assert A==(27 if lang=='en' else 30) and sorted(k['deck'])==list(range(N)) and len(set(k['read']))==A
   assert k['d']==0 and k['kind']=='K0' and sorted(k['S'])==list(range(N))
   assert len(k['regionF'])==41 and len(k['regionN'])==42 and set(k['regionF']).isdisjoint(k['regionN']) and set(k['read'])<=set(k['regionF'])
   assert k['predicted_total']<150 and k['accepted_key_trial']>0
   for tape,action in zip(k['tapes'],k['actions']):
    z=list(range(N))
    for x,y in tape:z[x],z[y]=z[y],z[x]
    assert action==[k['S'][p] for p in z]
    assert len(tape)==8 and all(0<=x<N and 0<=y<N and x!=y for x,y in tape)
   assert all(k['actions'][a][p]!=k['read'][a] for a in range(A) for p in k['read'])
   checks.append(dict(language=lang,index=ix,saved_trial=q['saved_trial'],key_hash=digest(k)))
 LOW=result
 save('LOW_AUDIT.json',dict(status='DONE',checks=checks,keys_available={l:len(z) for l,z in result.items()},assignment='Within each language, stream-order saved original K0_LOW key number index//2 assigned to alternating-language step762 trial index; identical key reused at F4(2) and fresh unfenced source index. No key selected on new map outputs.',bulk_copied=False))
 return result
def get_low(index):return low_keys()['en' if index%2==0 else 'fi'][index//2]['key']
def initial():
 clock('stage0_start')
 save('START.json',dict(start_utc=START.isoformat(),hard_deadline=(START+datetime.timedelta(seconds=12600)).isoformat(),delivery_start=(START+datetime.timedelta(seconds=11100)).isoformat(),one_worker_thread=True))
 files=['source759.py','run759.py','stages759.py','decision759.py','core759.cpp','keys759.cjs','validate759.py']
 save('INHERITED_PINS.json',dict(code={n:sha(OLD/n) for n in files},binaries={n:sha(OLD/'generated'/n) for n in ['core759.dylib','core751.dylib']},bootstrap=sha(ROOT/'results/key_selected_return_20261031/boot754.py'),eye_receipts={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'results/eye_return_ties_20261030/SITES.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/eye_map_source_20261030/INPUT.json']}))
 count={}
 for mode,w in [('base',0),('unfenced',2),('selection',2),('F4',1),('F4',2),('F4',3),('wrong_fork',2)]:
  p=S.plan(0) if mode=='base' else F.plan(w,mode);ids,groups=F.bfs_classes(p['sites']);assert groups==p['groups']
  bins=F.bins_from_ids(ids);count[mode+'/'+str(w)]=dict(bins=bins,wanted=p['wanted'],realized=p['realized'],loss=len(p['loss']),fenced=len(p.get('fenced',[])),plan_hash=digest(p),early=[list(x) for x in sorted(F.bfs_early(p['sites']))])
 save('CLOSURE_RECOUNT.json',dict(independent='adjacency BFS, every same-clock pair at its own fork',counts=count))
 assert count['selection/2']['bins'][0]==17
 assert count['F4/2']['bins'][0]==4
 # Unfenced source and plan are literally the unchanged inherited functions.
 saved=[]
 for s in rows(OLD/'generated/main/sources.jsonl'):
  if s['w']==2:saved.append(s)
  if len(saved)==8:break
 replay=[]
 for old in saved:
  new=S.generate(old['trial'],old['index'],2);assert canon(new)==canon(old)
  replay.append(dict(trial=old['trial'],hash=digest(old)))
 save('UNFENCED_REPLAY.json',dict(plan_hash=digest(S.plan(2)),source_objects=8,canonical_identical=True,objects=replay))
 low_keys()
 ss=[]
 for i in range(8):
  s=F.generate(762010000+i,i,2);ss.append(s)
 save('generated/source_fixtures.json',ss)
 save('SOURCE_FIXTURES.json',dict(sources=8,all_separate_BFS_and_hard_pass=True,hashes=[digest(s) for s in ss],base_sites=83,extra_imposed_early=0))
 clock('stage0_source_pins_complete')
def make_keys(stage,n,base):
 folder=G/stage;folder.mkdir(exist_ok=True);jobs=[dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet'])) for i in range(n)];jobfile=folder/'key_jobs.json';jobfile.write_text(canon(jobs));out=folder/'keys.jsonl'
 child(['node',str(OLD/'keys759.cjs'),str(jobfile),str(out),str(folder/'key_pins.json')],'keys_'+stage)
 return {q['trial']:q for q in rows(out)}
def packet(s,k,arm,stage):
 q=W.packet(s,k,arm,stage);q['mode']=s['mode'];q['plan_hash']=digest(F.plan(s['w'],s['mode']));return q
def null_packet(q):
 n=W.null_packet(q);n['mode']=q['mode'];n['plan_hash']=q['plan_hash'];return n
def measured(q):
 r=W.measured(q);r.update(mode=q['mode'],plan_hash=q['plan_hash']);r['joint_bin12']=r['bins'][0]<=6 and r['bins'][1]>=8;r['CM_E8']=r['CM'] and abs(r['E8']-.227)<=.03;return r
def controls():
 import controls762 as T
 T.rehearse();R.native();keys=make_keys('precohort',2,762040000);payload=[]
 for i,t in enumerate(keys):
  s=F.generate(t,i,2)
  for machine in ['K0','R_6_3']:
   q=packet(s,keys[t]['keys'][machine],machine+'_F4_w2','precohort');qn=null_packet(q)
   for x in [q,qn]:payload.append(dict(q=x,r=measured(x)))
   for pt,ct in zip(q['pt'],q['S']):Q759.independent_physical(q['key'],pt,ct)
 save('generated/precohort_pipeline.json',payload);rr=[x['r'] for x in read(G/'precohort_pipeline.json')];V.validate(rr,'precohort');a=V.tables(rr);b=V.tables([measured(x['q']) for x in read(G/'precohort_pipeline.json')]);assert canon(a)==canon(b)
 for x in payload:
  assert x['r']['event_bins']==Q759.distinct_slow(x['q']['S'])[0]
  assert all(x['r'][f]==v for f,v in Q759.bfs_recount(x['q']).items())
 save('PIPELINE_CONTROL.json',dict(physical_originals=4,own_nulls=4,scores_replayed=8,slow_events_BFS=8,tables_identical=True,table_hash=digest(a),key_constructor_pin=sha(OLD/'keys759.cjs'),constructor_dependencies=read(G/'precohort/key_pins.json')))
 powered=T.power();primary=3072
 if not powered:primary=4096;powered=T.power(4096,1024)
 s=T.ledger();s['powered']=powered;seal(s)
 save('POWER.json',dict(primary=primary,null_n=1024,passed=powered,receipt='POWER_'+str(primary)+'.json'))
 items=[('closure_and_BFS_fence','VERDICT','CLOSURE_RECOUNT.json'),('unfenced_plan_and_8_source_objects','VERDICT','UNFENCED_REPLAY.json'),('separate_source_hard_check','VERDICT','SOURCE_FIXTURES.json'),('K0_LOW_law_and_assignment','DESCRIPTIVE','LOW_AUDIT.json'),('keys_and_codec','VERDICT','PIPELINE_CONTROL.json'),('null_channel_and_parent_transport','VERDICT','PIPELINE_CONTROL.json'),('passages_extras_algebra_5_floors','VERDICT','PIPELINE_CONTROL.json'),('raw_lag_bins_S2_E8','VERDICT','PIPELINE_CONTROL.json'),('BFS_R_J_M','VERDICT','PIPELINE_CONTROL.json'),('distinct_event_counter','DESCRIPTIVE','PIPELINE_CONTROL.json'),('gate_adapter_CM_E_NOBIN_E8','VERDICT','FINALIZER_REHEARSAL.json'),('all_joins_and_common_block_S2','VERDICT','FAULTY_CONSUMERS.json'),('scalar_and_rate_reducer_exact_intervals','VERDICT','FINALIZER_REHEARSAL.json'),('first_failure_and_histogram_reducer','DESCRIPTIVE','FINALIZER_REHEARSAL.json'),('all_label_branches','VERDICT','FINALIZER_REHEARSAL.json'),('sealed_ledger_finalizer','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('serialized_validation_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('whole_rule_exact_tests_power_adapter','VERDICT','POWER_ADAPTER_CONTROL.json'),('whole_rule_power','VERDICT','POWER.json'),('report_only_tie_origin_reducer','DESCRIPTIVE','CONTROL_EXTENSION.json'),('saved_stratum_reducer','DESCRIPTIVE','CONTROL_EXTENSION.json')]
 # The descriptive reducers are implemented and exercised on the fixture pipeline.
 import reports762 as H
 ext=H.tie_origins([x['q'] for x in payload if not x['q']['control']]);save('CONTROL_EXTENSION.json',dict(tie_origin_fixture_hash=digest(ext),stratum_fixture=H.saved_pair_summary([fixture for fixture in rr], 'R_6_3_F4_w2','K0_F4_w2'),status='DONE'))
 save('CONTROL_CHECKLIST.json',dict(controls=[dict(name=n,classification=c,status='DONE',receipt=p) for n,c,p in items],before_first_cohort=True))
 for n,c,p in items:assert (D/p).exists()
 save('PROTOCOL.json',dict(step=762,start_utc=START.isoformat(),cap_seconds=12600,delivery_reserve_seconds=1500,namespace=762000000,source='759 unchanged, only F4 closure rejection new; natural ties untouched',fence_depth=4,primary_w=2,primary_n=primary,null_n=1024,report_n=768,low_n=1024,pilot_n=256,pilot_null=64,labels_first_match=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','FENCE_INEFFECTIVE','FENCE_CONTEXT','FENCE_K0','FENCE_EVEN','FENCE_SHRINKS','FENCE_NULL_REACHES','FENCE_UNRESOLVED'],ratio='3*K0<R63 for context',even_interval='exact95 n10/(n10+n01) strictly within(.20,.80)',tests='exact paired binomial one-sided p<.01, own-null by parent hash',shrink=['drop LOW unfenced','drop all other report-only cells','primary2560/null768'],CM='759 unchanged',posthoc=['fence','depth4','w2 primary','one-third ratio','(.20,.80)'],exposed=['83 sites','map','bins','S2','Eye E8 .227','all supplied 759 figures'],no_raw_eye=True))
 code=[p for p in D.glob('*.py')];save('SCIENCE_FREEZE.json',dict(code={p.name:sha(p) for p in code},protocol_sha256=sha(D/'PROTOCOL.json'),ledger_sha256=sha(D/'CONTROL_LEDGER.json'),clock=clock('stage0_complete'),no_cohort_yet=True))

def stage1():
 import reports762
 reports762.stage1()
def pilot():
 import cohort762
 cohort762.pilot()
def main():
 import cohort762
 cohort762.main()
def validate():
 import validate762
 validate762.validate()
def report():
 import deliver762
 deliver762.report()
def budget():
 import runpy
 os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
 rc=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='budget762')['main']();assert rc==0
 save('DELIVERY_CHECKS.json',dict(artifact_budget_exit=rc,shared_ledger_edited=False,research_map_build='NOT_RUN lane1 owns',clock=clock('artifact_budget_complete')))
if __name__=='__main__':globals()[sys.argv[1]]()
