from base778 import *
import independent778 as I
import reduce778 as V
def ledger(**kw):
 z=dict(controls_done=True,failed_control=False,complete=True,source_failed=False,instrument=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,precohort_no_value=[{'issue':'Independent zero-delay encoder indexed history before overriding current letter. Fixed before any fresh cipher cohort; saved replay rerun.','values_existed':False}],bookkeeping=[])
 z.update(kw);return z
def seal_at(z,folder):
 save('CONTROL_LEDGER.json',z,folder);(folder/'CONTROL_LEDGER.sha256').write_text(sha(folder/'CONTROL_LEDGER.json')+'\n')
def fixture(label,n=64):
 out=[]
 def positive(a,i):
  if label=='W1BX_LEADS':return a=='R63_W1_BX'and i<16
  if label=='W1BX_K0':return a=='K0_W1'and i<16
  if label=='NULL_REACHES':return a.endswith('_NULL')and i==0
  if label=='W1BX_EVEN':return(i<16 if a=='R63_W1_BX'else 16<=i<32 if a in ['K0_W1','K0_F1']else False)
  if label=='W1BX_LEAN':return a=='R63_W1_BX'and i<6
  return False
 for i in range(n):
  for a in PRIMARY:
   _,w,d,sh,mode=SPECS[a.removesuffix('_NULL')];ss=[2]*41+[3]*17+[4]*35+[5]*18;lag=[0]*64
   lag[0]=4 if positive(a,i)else 14;lag[4]=11;lag[8]=17;lag[16]=34;lag[32]=17
   r=dict(trial=778000000+i,index=i,ordinal=i,id=a,stage='fixture',control=a.endswith('_NULL'),language='en'if i%2==0 else'fi',book='fixture'+str(i%2),packet_hash=digest([i,a]),source_hash=digest([i,w,d,mode]),component_sizes=ss,lag=lag,event_bins=[4,9,13,30,17],rank_bins=[0]*5,closure_status='EXACT',doubles=0,triangle_failures=0,closure_nodes=0,merged_windows=12,M=12,graph_M=252,X=6,closures_m=7,short_survival=[True]*3,w=w,back=d,back_short=sh,mode=mode,back_variant='BX'if d else'unchanged',source_tag=canon([w,d,sh,mode]),plan_hash=V.REF.planhash(w,d,sh,mode),R=363,J=111,class_histogram={'2':41,'3':17,'4':35,'5':18},S2=sum(lag[:32]),E8=sum(lag[:8])/sum(lag[:32]),bins=[sum(lag[x:y])for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]],**FLOORS)
   r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']]);out.append(REF.augment(r))
 by={(r['trial'],r['id']):r for r in out}
 for r in out:
  if r['control']:r['parent_hash']=by[r['trial'],'R63_W1_BX']['packet_hash']
 return out
def adapter_source(s,arm):
 _,w,d,sh,mode=SPECS[arm]
 assert(s['w'],s['back'],s['back_short'],s['mode'])==(w,d,sh,mode),'source dose/fence'
 assert s['source_tag']==canon([w,d,sh,mode])and s['plan_hash']==digest(plan(w,d,sh,mode))
 if d:I.check_source(s)
 return True
def preflight():
 clock('stage0_controls_before');native();seal(ledger(complete=False));folder=G/'control';folder.mkdir(exist_ok=True);checks=[]
 overrides={'FAILED_CONTROL':dict(failed_control=True),'INCOMPLETE':dict(complete=False),'NO_SOURCE':dict(source_failed=True),'INSTRUMENT_WEAK':dict(instrument=False),'UNPOWERED':dict(powered=False)}
 for label in V.LABELS:
  rs=fixture(label);save(label+'.json',rs,folder);rs=read(folder/(label+'.json'));expected=dict(collections.Counter(r['id']for r in rs));V.validate(rs,'fixture',expected)
  seal_at(ledger(**overrides.get(label,{})),folder);z=V.tables(rs,'fixture',expected);got=V.finalizer(z['decision'],folder);assert got==label,(label,got)
  checks.append(dict(label=label,rows=len(rs),row_hash=digest(rs),table_hash=digest(z),render_hash=digest(V.renderer(z,got))))
 save('FINALIZER_REHEARSAL.json',dict(all_pass=True,fixtures=checks,frozen_row_order='trial ascending, PRIMARY order',actual_serialized_adapter_finalizer_and_renderer=True))
 rs=fixture('W1BX_LEADS');expected=dict(collections.Counter(r['id']for r in rs));faults=[]
 def reject(name,fn):
  try:fn()
  except(AssertionError,ValueError,KeyError):faults.append(dict(name=name,rejected=True));return
  raise AssertionError('fault escaped '+name)
 def mutate(name,fn):
  bad=json.loads(canon(rs));fn(bad);reject(name,lambda:V.validate(bad,'fixture',expected))
 mutate('w2 text in w1 cell',lambda a:a[0].update(w=2,source_tag=canon([2,3,False,'unfenced'])))
 mutate('BACK applied to K0',lambda a:a[1].update(back=3))
 mutate('fence applied to R63_W1_BX',lambda a:a[0].update(mode='F4'))
 mutate('legacy graph rank read as M',lambda a:a[0].update(M=252))
 mutate('n5 by class size at most5',lambda a:a[0].update(n5=len(a[0]['component_sizes'])))
 def exclusive(a):
  r=a[0];r['lag']=[0]*64;r['lag'][0]=4;r['lag'][4]=11;r['lag'][8]=30;r.update(S2=45,E8=15/45,bins=[4,11,30,0,0]);r.update(REF.augment(r));r['gates']['S2_band']=False
 mutate('exclusive S2 boundary45',exclusive);mutate('unmatched null',lambda a:a[3].update(parent_hash='wrong'))
 def wrongjoin():
  bad=json.loads(canon(rs));bad[1]['index']=1;V.join(bad,'R63_W1_BX','K0_W1')
 reject('pairing across trials',wrongjoin);mutate('pilot pooled into main',lambda a:a[0].update(stage='pilot'));mutate('775 rows pooled into main',lambda a:a[0].update(trial=775200000))
 reject('dropped trial kept in one cell',lambda:V.validate(rs,'fixture',expected,{r['trial']for r in rs if r['trial']!=778000000}))
 required=I.additions(3)
 def equality_consumer(actual):assert sorted(actual)==sorted(required)
 reject('window spared twice',lambda:equality_consumer(required[3:]));reject('spared leadin added',lambda:equality_consumer(required+[(I.OFF[7]+66,I.OFF[8]+64)]))
 # A deliberately wrong final consumer applies40% to total rows; the actual
 # finalizer must still return EVEN for16:16 discordances in64 total rows.
 ev=V.decision(fixture('W1BX_EVEN'));seal_at(ledger(),folder);correct=V.finalizer(ev,folder)
 faulty=all(ev['pairs']['R63_W1_BX:'+a]['CMm5']['n10']/64>=.4 for a in ['K0_W1','K0_F1'])
 assert correct=='W1BX_EVEN'and not faulty;faults.append(dict(name='EVEN40percent on all blocks',rejected=True,actual=correct,faulty='W1BX_LEAN'))
 # Measured repair ledger is consumed, not a fixture default.
 seal_at(ledger(logic_repairs=3),folder);assert V.finalizer(ev,folder)=='FAILED_CONTROL';faults.append(dict(name='sealed actual repair count',rejected=True))
 save('FAULTY_CONSUMERS.json',dict(all_pass=True,tests=faults,real_wrong_consumers=True))
 verdict=['S2 inclusive','raw bins','R','J','M merged_windows','closures_m','triangle','noncommuting','largest','n5 exactly5','doubles','MF','CMm','CMm5','null channel parent join','no24 whole-trial drop','trial intersection','label precedence','40percent discordances','source dose/fence/spare','pilot/main/saved separation','repair ledger','finalizer','renderer','validator']
 descriptive=['CM','CM5','CM5F','CMm5F','RUN5','FS5','NOBINm','NOBIN5F','event/rank bins','histogram and distance','Eye midranks','largest paths/overruns','book/language strata','old/merged first failure','MF S2 bin1 bin2 R J chain','arithmetic','paired exact repeats']
 save('CONTROL_CHECKLIST.json',dict(before_first_cohort=True,controls=[dict(name=x,classification='VERDICT',status='DONE',receipt='FINALIZER_REHEARSAL.json'if x in ['finalizer','renderer','validator','label precedence']else'FAULTY_CONSUMERS.json')for x in verdict]+[dict(name=x,classification='DESCRIPTIVE',status='DONE',receipt='FINALIZER_REHEARSAL.json',qualification='Complete serialized adapter and renderer rehearsal; fresh tables have zero decision weight')for x in descriptive]))
 save('PROTOCOL.json',dict(start=START.isoformat(),namespace=778000000,primary=PRIMARY,report=REPORT,specs={a:SPECS[a]for a in PRIMARY[:-1]+REPORT},labels=V.LABELS,allocations=dict(primary=8192,report_pair=4096,fence=2048),frozen_shrink_order=['R63_F1_BX NOT_RUN','R63_BX/R63_W2 to2048','primaries to6144','primaries to4096 if required by time; below4096 INCOMPLETE'],rate_not_doubled=True,posthoc=['w1 cell','BACK3X','spared window','merged card','n5','RUN5','40percent'],Eye_exposed=dict(S2=66,E8=15/66,R=363,J=111,passages=18,M=12,closures_m=7,bins=[4,11,17,34,17],histogram={'2':41,'3':17,'4':35,'5':18}),score_rule='Lead review only. REBUILD_FAULT or W1BX_LEADS: Context+2 Letter-dependent-2; EVEN:+1/-1; combined cap+2/-2; K0 stands/rest5steps; all else0. No Eye run/key bits.'))
 save('PRECOHORT_SEAL.json',dict(utc=clock('stage0_controls_seal')['utc'],code={p.name:sha(p)for p in D.glob('*.py')},checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),ledger_hash=sha(D/'CONTROL_LEDGER.json')))
 checkpoint('stage0_controls',all_pass=True);return dict(all_pass=True)
def freeze():
 clock('stage3_freeze_before');assert read(D/'REBUILD.json')['label']in ['REBUILD_AGREES','REBUILD_SLIP','REBUILD_FAULT'];assert not read(D/'ARITHMETIC_REBUILD.json')['discrepancies']
 assert read(D/'775_OBJECT_REPLAY.json')['all_equal'];assert(D/'GIANT_PATH_SUMMARY.json').exists()
 for c in read(D/'CONTROL_CHECKLIST.json')['controls']:assert c['status']=='DONE'and(D/c['receipt']).exists()
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(D/'physical778.cpp'),'-o',str(G/'physical778.dylib')],check=True,env=os.environ)
 s=state();s['precohort_no_value'].append(dict(issue='Missing scipy.stats binom import in power helper. Fixed and rerun before any fresh cohort.',values_existed=False));s['powered']=read(D/'POWER.json')['powered'];seal(s)
 save('SCIENCE_FREEZE.json',dict(utc=clock('science_frozen')['utc'],before_first_fresh_cohort=True,code={p.name:sha(p)for p in D.glob('*')if p.suffix in ['.py','.cpp','.cjs']},reference_hashes=read(D/'PINS.json'),ledger_hash=sha(D/'CONTROL_LEDGER.json'),checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),independent_checks=dict(counter_rows=read(D/'REBUILD.json')['checked'],arithmetic_discrepancies=0,object_replay_trials=8),fence_source_audit=read(D/'FENCE_SOURCE_AUDIT.json')['status']))
 checkpoint('stage3_freeze',ready=True);return dict(ready=True)
def ready():
 preflight()
 s=state();s['precohort_no_value']+= [dict(issue='Isolated BACK/F4 plan cache after optional-cell source assertion; source values were not returned before the fix.',values_existed=False),dict(issue='Two pre-cohort reset jobs accidentally wrote the same control-fixture ledger. One rehearsal assertion failed. Both jobs ended; the entire controls replay was then rerun serially before fresh data.',values_existed=False)]
 seal(s);return freeze()
