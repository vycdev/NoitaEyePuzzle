from study import *
from report import render

def setup():
 clock('Stage2 before input authentication and science freeze')
 try:os.nice(10);p='own process nice+10; serial children inherit'
 except OSError as e:p='own nice+10 denied; inherited priority: '+str(e)
 save('PRIORITY.json',dict(status=p,workers=1,threads=1,node_flags=['--single-threaded','--v8-pool-size=1'],toy='toy completed before priority request, at inherited priority'))
 files=[]
 for z in json.loads((OLD/'INPUT_CLOSURE.json').read_text())['files']:
  path=Path(z['path'].replace('/NoitaEyePuzzle-lane3/','/NoitaEyePuzzle-lane2/'));now=pin(path);assert all(now[k]==z[k] for k in ['bytes','sha256']),str(path);files.append(now)
 for path in [OLD/'source.cjs',OLD/'tc109.cjs',ROOT/'results/structure_floor_corruption_sensitivity_20261029/detector_282.cjs']:
  files.append(pin(path))
 save('INPUT_CLOSURE.json',dict(files=files,books_read_only_root='/Users/vycdev/code/NoitaEyePuzzle'))
 save('PROTOCOL.json',dict(step=386,namespace=386000000,synthetic_only=True,catalogue=pin(OUT/'CATALOG.json'),arms=CANDIDATES,baselines=BASELINES,selected_before_draw=True,source='Unchanged370 factory:271 A+BE3, EDIT_NAMESPACE271000000, nine pinned public books through main-checkout data root',no_exclusion_or_history_reader=True,action_completion='after current decoded input, swap read[a] origin with smallest origin outside U(R) only if necessary; reader unchanged; no ciphertext face or previous output consulted',pilot=dict(trials=balanced(386100000,8),n=8,EN=4,FI=4,power='same8 groups: LF4 lower E8 than K0 in >=7/8 and artificial+20 S2 detected by serialized production finalizer at exact sign p<=.05',advance='E8 median<=.30 and triangle hits>=3/8; at most3, catalogue order; no tuning'),main=dict(trials=balanced(386200000,32),n=32,EN=16,FI=16,bootstrap=2000,bootstrap_seed=386300000,pass_rule=dict(E8_max=.227,S2_band=[55,80],joint_min=12,triangle_min=12,doubles=0),partial_rule='E8 and joint pass but S2 misses, OR E8 and S2 pass and joint8..11; otherwise NONE',signal='Any arm passes every condition'),null='One own isomorph-preserving block null per original;370 algorithm with fresh386 RNG,2048 feasible proposals, histograms/openings/forks and no doubles, no mixing/uniformity certificate',rehearsal=dict(trials=balanced(386090000,2),full_export_table_report=True,branches=['SIGNAL','PARTIAL_S2','PARTIAL_JOINT','NONE','POWER_STOP','IDEAS_ONLY','TIME_LIMIT']),cap=CAP,stage1_max=3600,workers=1,threads=1,recovery_gate='unchanged98%+proven equivalence, untested'))
 local=['common.py','catalog.py','encoders.cjs','physical.py','worker.cjs','block_null.cjs','triangle.py','detector_audit.cjs','study.py','report.py','run.py','replay.py','closeout.py','PROTOCOL.json','CATALOG.json','IDEA_SEAL.json','TOY.json','TOY_PROTOCOL.json','INPUT_CLOSURE.json']
 save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_first_full_size_draw=True,pins=[pin(OUT/p) for p in local]+files))

def rehearsal():
 clock('Stage2 before complete rehearsal')
 z,ss,qs=stage('rehearsal',386090000,2,CANDIDATES);trials=balanced(386090000,2)
 assert finalizer(rows(GEN/'rehearsal_scores.jsonl'),CANDIDATES)==z
 faults=[]
 for kind in ['missing','duplicate','S2','support','arrow','null_histogram','key','null_permutation']:
  a,b=copy.deepcopy(qs),copy.deepcopy(ss)
  if kind=='missing':a.pop();b.pop()
  elif kind=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
  elif kind=='S2':b[0]['S2']+=1
  elif kind=='support':b[0]['triangle_agreements']+=1
  elif kind=='arrow':
   row=next(q for q in a if q['H']);row['H'][0]['arrows'][0][1]=(row['H'][0]['arrows'][0][1]+1)%83
  elif kind=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
  elif kind=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
  elif kind=='null_permutation':a[1]['null_receipt']['P'][0],a[1]['null_receipt']['P'][1]=a[1]['null_receipt']['P'][1],a[1]['null_receipt']['P'][0]
  try:validate(a,b,CANDIDATES,trials)
  except (AssertionError,ValueError,IndexError,KeyError):faults.append(kind)
  else:raise AssertionError('accepted '+kind)
 # Full physical rehearsal bundle through pure final-report renderer.
 base=dict(catalog=read('CATALOG.json'),toy=read('TOY.json'),rehearsal=dict(status='PASS'),pilot=z,verdict=dict(verdict='NONE',reason='throwaway physical rehearsal',next='No research credit from rehearsal.'))
 txt=render(base);assert txt==render(json.loads(json.dumps(base)));(GEN/'physical_rehearsal_report.md').write_text(txt)
 fake=[]
 for i in range(32):
  for arm in ['K0','LF4','AS8']:
   for control in [False,True]:
    s=copy.deepcopy(ss[0]);s.update(id=arm+('_NULL' if control else ''),trial=386080000+i,control=control,stage='artificial_branch_fixture',language='en' if i<16 else 'fi',doubles=0,triangle_failures=0,closure_status='AT_LEAST')
    for k,v in FLOORS.items():s[k]=v
    s['hits']={k:True for k in FLOORS};s['joint']=True;set_counts(s,66,12);fake.append(s)
 branches={}
 for label in ['SIGNAL','PARTIAL_S2','PARTIAL_JOINT','NONE']:
  fixture=copy.deepcopy(fake)
  for s in fixture:
   if s['id']=='AS8':
    if label=='PARTIAL_S2':set_counts(s,40,8)
    elif label=='PARTIAL_JOINT' and s['trial']>=386080009:s['passages']=0;s['hits']['passages']=False;s['joint']=False
    elif label=='NONE':set_counts(s,66,30)
  p=GEN/(label.lower()+'_fixture.jsonl');stream(p,fixture);f=finalizer(rows(p),['AS8'],True)
  expected='PARTIAL' if label.startswith('PARTIAL') else label;assert f['verdict']==expected
  b=copy.deepcopy(base);b['main']=f;b['verdict']=dict(verdict=expected,reason='artificial fixture',next='Rehearsal only.');doc=render(b);assert expected in doc and table(f,'## Fresh32-group main') in doc
  (GEN/(label.lower()+'_report.md')).write_text(doc);branches[label]=f['verdict']
 for label in ['POWER_STOP','IDEAS_ONLY','TIME_LIMIT']:
  b=copy.deepcopy(base);b['verdict']=dict(verdict=label,reason='labelled rehearsal stop fixture',next='Rehearsal only.');assert label in render(b) and 'NOT RUN' in render(b);branches[label]=label
 # Exact success boundaries plus double and triangle conditions.
 c=copy.deepcopy(finalizer(fake,['AS8'],True)['cells']['AS8'])
 for s2 in [55,80]:c['S2']=s2;c['E8']=.227;c['joint']=12;c['six_floors']['triangle_agreements']=12;assert all(gate(c).values())
 c['doubles']=1;assert not gate(c)['zero_doubles'];c['doubles']=0;c['six_floors']['triangle_agreements']=11;assert not gate(c)['triangle']
 save('REHEARSAL.json',dict(status='PASS',physical_groups=2,full_export_score_table_final_report=True,rejected_faults=faults,branches=branches,production_finalizer=True,boundaries=['55','80','.227','12 joint','12 triangle','zero doubles']))
 save('STAGE2_CHECKPOINT.json',dict(status='COMPLETE',charged_seconds=clock('Stage2 full rehearsal checkpoint'),before_pilot=True,seal=pin(OUT/'STUDY_SEAL.json')))

def run():
 setup();rehearsal();checkpins();clock('Stage3 before eight-group pilot')
 z,ss,qs=stage('pilot',386100000,8,CANDIDATES);p=power(ss)
 eligible=[a for a in CANDIDATES if z['cells'][a]['E8'] is not None and z['cells'][a]['E8']<=.30 and z['cells'][a]['six_floors']['triangle_agreements']>=3]
 selected=eligible[:3] if p['passes'] else []
 save('SELECTION.json',dict(selected=selected,eligible=eligible,per_arm={a:dict(E8=z['cells'][a]['E8'],triangle_hits=z['cells'][a]['six_floors']['triangle_agreements'],eligible=a in eligible) for a in CANDIDATES},reason='Frozen E8/triangle thresholds, at most3 in catalogue order; power gate binding.',power_pass=p['passes']))
 save('STAGE3_CHECKPOINT.json',dict(status='COMPLETE',charged_seconds=clock('Stage3 pilot and selection checkpoint'),selected=selected))
 if not p['passes']:
  save('VERDICT.json',dict(verdict='POWER_STOP',reason='The mandatory pilot power check failed; main is forbidden by the task.',readable=False,next='Repeat the unchanged K0/LF4 E8 power calibration on a newly frozen cohort before another mechanism comparison.'));return
 if not selected:
  save('VERDICT.json',dict(verdict='NONE',reason='No frozen arm met both pilot E8≤.30 and triangle floor≥3/8.',readable=False,next='Trace persistent-action autokey damage on supplied synthetic K0 triangle witnesses to locate loss of overlap support.'));return
 checkpins();clock('Stage4 before main freeze')
 save('MAIN_FREEZE.json',dict(before_main_draw=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),selected=selected,settings=pin(OUT/'STUDY_SEAL.json'),selection=pin(OUT/'SELECTION.json'),trials=balanced(386200000,32)))
 m,ms,mq=stage('main',386200000,32,selected);bootstrap(ms,selected)
 next_task=('Independently replicate the passing fixed-reader action law on fresh books and keys, retaining the frozen support and S2 gates.' if m['verdict']=='SIGNAL' else 'Decompose the best fixed-reader arm’s S2 deficit into source divergence and persistent action damage using supplied synthetic states.')
 save('VERDICT.json',dict(verdict=m['verdict'],reason='Frozen32-group main complete.',winners=m['winners'],partial=m['partial'],selected=selected,readable=False,next=next_task))
 save('STAGE4_CHECKPOINT.json',dict(status='COMPLETE',charged_seconds=clock('Stage4 main and bootstrap checkpoint')))
if __name__=='__main__':run()
