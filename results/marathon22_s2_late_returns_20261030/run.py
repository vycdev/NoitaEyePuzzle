from study import *
import copy

def freeze():
 clock('Stage3 before pilot protocol freeze')
 protocol=dict(step=370,namespace=370000000,synthetic_only=True,main_data_root='/Users/vycdev/code/NoitaEyePuzzle',source='Unchanged271 A+BE3 with exact opening trie, nine pinned books; EDIT_NAMESPACE271000000, fresh trial IDs; no source intervention.',arms=ARMS,selection=read('CATALOG.json')['selected'],added_key_bits=0,main=dict(n=32,english=16,finnish=16,seeds=balanced(370200000,32),success=dict(S2_median_band=[55,80],E8_median_max=.227,joint_six_floor_minimum=4,zero_doubles=True,floors='No one-sided exact paired floor deterioration test rejects at .05 after Holm across all six floors times the surviving candidate arms. This operational no-detected-worsening rule is not a zero-margin noninferiority proof.'),S2_test='Exact one-sided paired sign test for positive arm-minus-LF4 S2, remove exact zero ties, Holm over all main candidate arms; report even though the success band is the binding S2 criterion.',pareto='Minimize absolute median S2 distance from66 and E8; maximize joint six-floor pass rate and ten-item card coverage. No run/mask endpoint.'),pilot=dict(n=8,english=4,finnish=4,seeds=balanced(370100000,8),separation='Project n32 exact paired-sign power from empirical pilot positive/negative/tie probabilities, at conservative alpha .05/4. Advance each arm with projected power>=.8 and more positive than negative differences. If none, PILOT_STOP. No E8/floor screen or parameter tuning at pilot.'),plant=dict(shift=20,namespace=370050000,replicates=2048,planned_groups=32,method='Artificial LF4 S2 count shift+20 in late available lag cells; balanced whole-group resamples enter serialized production finalizer, detect at conservative .0125; exact one-sided95 detection lower bound>=.8. Not a physical cipher plant.'),null='One own null for every original; all original detected block kernels under common feasible relabelling, exact per-body histograms, opening+fork sites fixed, no doubles;2048 feasible transposition proposals plus residual shuffle. Not mixing-certified, no independent negative-control p-value.',budgets=dict(total_awake=12600,stage1_max=2700,stage2_max=2400,delivery_reserve=600),verdicts=['CANDIDATE','PARTIAL','NONE','PILOT_STOP','IDEAS_ONLY'],recovery_gate='98% plus proven equivalence remains unchanged and untested',scopes='No Eye input/read/hash/fit; published scalar references only. No13-run/mask analysis, lane371 or prohibited running-step paths.')
 save('PROTOCOL.json',protocol)
 files=['common.py','catalog.py','encoders.cjs','physical.py','source.cjs','tc109.cjs','block_null.cjs','worker.cjs','study.py','run.py','report.py','replay.py','CATALOG.json','IDEA_SEAL.json','TOY.json','TOY_AUDIT.json','TOY_PROTOCOL.json','REFERENCES.json','PROTOCOL.json','INPUT_CLOSURE.json','BOOK_PINS.json']
 save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_first_full_size_draw=True,pins=[pin(OUT/f) for f in files]+read('INPUT_CLOSURE.json')['files']))

def rehearsal():
 z,ss=stage('rehearsal',370090000,2,CANDIDATES)
 qs=rows(GEN/'rehearsal_packets.jsonl');trials=balanced(370090000,2)
 # Real physical exporter -> closed score stream -> full main finalizer -> report.
 closed=json.loads(json.dumps(z));assert closed==finalizer(rows(GEN/'rehearsal_scores.jsonl'),CANDIDATES)
 from report import text_table
 text=text_table(closed,'Two-group serialization rehearsal')
 (GEN/'rehearsal_report.md').write_text(text)
 assert text==text_table(json.loads(json.dumps(finalizer(ss,CANDIDATES))),'Two-group serialization rehearsal')
 assert finalizer(ss,CANDIDATES,True)==json.loads(json.dumps(finalizer(json.loads(json.dumps(ss)),CANDIDATES,True)))
 faults=[]
 for name in ['missing','duplicate','S2','null_histogram','key','null_block']:
  a=copy.deepcopy(qs);b=copy.deepcopy(ss)
  if name=='missing':a.pop();b.pop()
  elif name=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
  elif name=='S2':b[0]['S2']+=1
  elif name=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
  elif name=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
  elif name=='null_block':a[1]['null_receipt']['P'][0],a[1]['null_receipt']['P'][1]=a[1]['null_receipt']['P'][1],a[1]['null_receipt']['P'][0]
  rejected=False
  try:validate(a,b,CANDIDATES,trials)
  except (AssertionError,ValueError,IndexError):rejected=True
  assert rejected,name;faults.append(name)
 # Score-only boundary fixtures exercise every finalizer decision, with explicit labels.
 fake=[]
 for i in range(32):
  for a in ['LF4','K0','TC4']:
   for null in [False,True]:
    s=copy.deepcopy(ss[0]);s.update(id=a+('_NULL' if null else ''),trial=370080000+i,control=null,language='en' if i<16 else 'fi',S2=40 if a=='LF4' else 66,E8=.20,hits={k:True for k in FLOORS},joint=True)
    fake.append(s)
 f=finalizer(json.loads(json.dumps(fake)),['TC4'],True);assert f['verdict']=='CANDIDATE'
 for s in fake:
  if s['id']=='TC4':s['E8']=.30
 assert finalizer(json.loads(json.dumps(fake)),['TC4'],True)['verdict']=='PARTIAL'
 for s in fake:
  if s['id']=='TC4':s['S2']=30
 assert finalizer(json.loads(json.dumps(fake)),['TC4'],True)['verdict']=='NONE'
 save('REHEARSAL.json',dict(status='PASS',physical_groups=2,full_export_closed_scores_report_main_finalizer=True,rejected_faults=faults,artificial_score_only_boundaries=['CANDIDATE','PARTIAL','NONE'],pins=[pin(GEN/'rehearsal_report.md'),pin(OUT/'REHEARSAL_CLOSED_SEAL.json')]))
 clock('Stage3 full rehearsal checkpoint')

def run():
 try:os.nice(10);priority='own controller nice+10; child inherits'
 except OSError as e:priority='own nice request denied; inherited priority: '+str(e)
 save('PRIORITY.json',dict(workers=1,numerical_threads=1,node_flags=['--single-threaded','--v8-pool-size=1'],status=priority))
 assert read('TOY_AUDIT.json')['status']=='PASS' and all(v['survives'] for v in read('TOY.json')['arms'].values())
 freeze();rehearsal();checkpins()
 z,ss=stage('pilot',370100000,8,CANDIDATES);selected=power_pilot(ss)
 save('SELECTION.json',dict(selected=selected,reason='Frozen sign-power rule only; no pilot E8/floor-based selection.',power=pin(OUT/'POWER.json')))
 clock('Stage3 power pilot checkpoint')
 if not selected:save('VERDICT.json',dict(verdict='PILOT_STOP',reason='No candidate separates from LF4 at projected n32 sign power .8, or artificial+20 control fails.',main='NOT RUN: pilot power gate',readable=False));return
 checkpins();used=clock('Stage4 before main freeze')
 forecast=read('PILOT_VALIDATION.json')['seconds']*4*2
 assert CAP-used-600>forecast,'time cap prevents frozen main'
 save('MAIN_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_main_draw=True,selected=selected,seeds=read('PROTOCOL.json')['main']['seeds'],n=32,forecast_twice_pilot_extrapolation_seconds=forecast,available_after_reserve=CAP-used-600,science_seal=pin(OUT/'STUDY_SEAL.json'),selection=pin(OUT/'SELECTION.json'),power=pin(OUT/'POWER.json')))
 z,ss=stage('main',370200000,32,selected);save('FRONTIER.json',dict(objectives=read('PROTOCOL.json')['main']['pareto'],rows=z['frontier']))
 save('VERDICT.json',dict(verdict=z['verdict'],winners=z['winners'],selected=selected,reason='Frozen32-group main complete.',failed_conditions={a:[k for k,v in z['gates'][a].items() if not v] for a in selected},readable=False,interpretation=z['floor_test_interpretation']))
 clock('Stage4 main checkpoint')

if __name__=='__main__':run()
