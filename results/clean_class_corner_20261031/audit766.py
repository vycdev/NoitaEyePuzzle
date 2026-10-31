print('766_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base766 import *

def premain():
 clock('premain_time_accounting_start');assert read(D/'PILOT_GATE.json')['passed'];old=read(D/'MAIN_ALLOCATION.json');tt=read(D/'PILOT_TIMING.json')['components'];n=read(D/'PROTOCOL.json')['primary_n'];before=sha(G/'pilot/rows.jsonl');now=clock('premain_budget_check');cap=14400-now['awake_seconds']-3600
 # Account for ALL remaining time before shrinking primary (owner lesson757).
 # Origin15 + validation20 + delivery25 remain reserved. No measured value,
 # scientific setting, key/source law, gate or label is read for allocation.
 a=dict(n=n,nulls={'R_6_3_W2':n//2,'K0_W1':n,'K0_F1':n},report=read(D/'PROTOCOL.json')['report_only'],shrink=[])
 def forecast(a):
  orig=4*a['n']+sum(a['report'].values());null=sum(a['nulls'].values());z={k:a['n']*tt['source_'+k]/256 for k in['W2','W1','F1']};z.update(codec=orig*tt['codec']/1024,counter=orig*tt['counter']/1024,null_channel=null*tt['null_channel']/64,null_counter=null*tt['null_counter']/64);return z
 for change in[None,'report','primary3584']:
  if change=='report':a['report']={k:0 for k in a['report']};a['shrink'].append('all report-only cells NOT_RUN')
  if change=='primary3584':a['n']=3584;a['nulls']={'R_6_3_W2':1792,'K0_W1':3584,'K0_F1':3584};a['shrink'].append('primary3584/nulls proportional')
  comp=forecast(a);double=2*sum(comp.values())
  if double<=cap:break
 a.update(component_forecast_seconds=comp,forecast_doubled_seconds=double,available_main_seconds_including_unused_stages=cap,borrowed_seconds_above_nominal130min=max(0,double-7800),time_only_no_value_selection=True)
 if a['n']==4096:powered=read(D/'POWER_4096.json')['passed']
 else:
  receipt=D/('POWER_'+str(a['n'])+'.json')
  if not receipt.exists():
   import control766 as T
   real=state();T.power(a['n']);seal(real)
  powered=read(receipt)['passed']
 s=state();s['powered']=powered;seal(s);save('MAIN_ALLOCATION_PROPOSAL.json',old);save('MAIN_ALLOCATION.json',a);assert sha(G/'pilot/rows.jsonl')==before
 repair=read(D/'REPAIRS.json');repair['events'].append(dict(kind='bookkeeping',values_unchanged=True,description='Before main, corrected time accounting to borrow unused earlier-stage minutes before any primary reduction, as required by lesson757; scientific files and all pilot bytes unchanged',pilot_rows_sha256=before));save('REPAIRS.json',repair)
 save('PREMAIN_TIME_AUDIT.json',dict(old_proposal=old,final=a,pilot_rows_before_after_sha256=before,powered=powered,origin_validation_delivery_reserve_seconds=3600,only_timing_and_allocation_bookkeeping=True,clock=clock('premain_time_accounting_complete')))

def power_rebuild():
 clock('power_rebuild_start');import control766 as T
 real=state();save('ledger_before_power_rebuild.json',real,G);empty=G/'empty_power_rebuild';empty.mkdir(exist_ok=True);origsave=T.save;origclock=T.clock
 def saveempty(name,obj):save(name,obj,empty)
 T.save=saveempty;receipts=[]
 for p in sorted(D.glob('POWER_[0-9]*.json')):
  old=read(p);n=old['n'];T.power(n,old['reps']);new=read(empty/p.name);assert canon(old)==canon(new);receipts.append(dict(path=p.name,input_reps_asserted_first=old['reps'],n=n,canonical_identical=True,sha256=sha(empty/p.name)))
 T.save=origsave;T.clock=origclock;seal(real);save('POWER_EMPTY_REBUILD.json',dict(receipts=receipts,all_canonical_identical=True,measured_ledger_restored=True));clock('power_rebuild_complete')


def literal_source_graph(pt):
 # Source-only exact repeated passages, same opening cuts and minimum length24
 # as the frozen cross-body detector; ciphertext detector is never modified.
 cut=[0]*9
 for j in range(1,9):cut[j]=max(R.lcp(pt[i],pt[j])for i in range(j))
 hits=[]
 for i,j in itertools.combinations(range(9),2):
  for d in range(1-L[i],L[j]):
   begin=max(cut[i],cut[j]-d);end=min(L[i],L[j]-d);s=begin
   while s<end:
    if pt[i][s]!=pt[j][s+d]:s+=1;continue
    t=s+1
    while t<end and pt[i][t]==pt[j][t+d]:t+=1
    if t-s>=24:hits.append((i,j,s,s+d,t-s))
    s=t
 hs=(R.Hit*len(hits))()
 for h,(i,j,s,u,n)in zip(hs,hits):h.i=i;h.j=j;h.s=s;h.u=u;h.n=n
 z=R.graph(hs,len(hits));return dict(passages=len(hits),largest=max(z['component_sizes'],default=0),**z)

def descriptive():
 clock('source_copy_graph_start');native();wanted=[]
 for r in rows(SAVED751/'rows.jsonl'):
  if not r['control']and r['C5']and r['trial']not in wanted:wanted.append(r['trial'])
  if len(wanted)==8:break
 vals=[];seen=set()
 for q in rows(SAVED751/'packets.jsonl'):
  if q['control']or q['trial']not in wanted or q['trial']in seen:continue
  seen.add(q['trial']);vals.append(dict(trial=q['trial'],language=q['language'],source_hash=q['source_hash'],literal_source_passage_graph=literal_source_graph(q['pt'])))
  if len(vals)==8:break
 assert len(vals)==8;save('PROSE_SOURCE_COPY_GRAPHS.json',dict(status='LATE_DESCRIPTIVE',label_weight=0,selection='first eight distinct saved751 C5 trial IDs in serialized row order; source paired across original arms',definition='Before encryption, maximal exact literal cross-body repeated runs length>=24 after the frozen detector opening cuts; merge aligned position-copy edges through real759 graph reducer. This measures repeated-passage source classes, distinct from global letter multiplicity.',eye_maximum=5,cases=vals))
 print('PROSE_COPY_GRAPHS',canon([{k:v for k,v in x.items()if k!='literal_source_passage_graph'}|{'largest':x['literal_source_passage_graph']['largest'],'R':x['literal_source_passage_graph']['R'],'J':x['literal_source_passage_graph']['J']}for x in vals]),flush=True)
 clock('source_copy_graph_complete')


def final_audit():
 clock('delivery_final_audit_start',delivery=True);low_assignments();import scipy
 z=read(D/'MAIN_TABLES.json');facts={}
 for a in PRIMARY+['TWIN41_W2','R_6_3_W2_NULL','K0_W1_NULL','K0_F1_NULL']:
  g=z['groups'][a+'/all'];facts[a]=dict(n=g['n'],largest=g['scalar']['largest'],**{f:g['events'][f]for f in['CM','CM5','NOBIN5','small5','small6','small8']})
 c={b:z['comparisons']['R_6_3_W2:'+b+'/all']['events']['CM5']for b in['K0_W2','K0_W1','K0_F1','R_6_3_W2_NULL']};best=read(D/'FINAL_LABEL.json')['K0_best'];nk=z['comparisons'][best+':'+best+'_NULL/all']['events']['CM5']
 saved=read(D/'SAVED_COUNTS.json')['cells'];pooled={a:dict(n=sum(saved[s][arm]['n']for s,arm in[("752",a),("759",a+'_w2'),("764",a)]),CM5=sum(saved[s][arm]['CM5']['count']for s,arm in[("752",a),("759",a+'_w2'),("764",a)]))for a in['K0','R_6_3']}
 f3=[max(r['component_sizes'],default=0)for r in rows(SAVED762/'rows.jsonl')if r['id']=='R_6_3_F4_w3'and r['CM']];assert len(f3)==13
 desc=dict(status='LATE_DESCRIPTIVE',label=read(D/'FINAL_LABEL.json'),primary_and_selected_report=facts,paired_CM5=c,K0_best_own_null=nk,saved_context_all_confirmed=read(D/'OWNER_COUNTS_CHECK.json')['all_confirmed'],saved_unfenced_W2_pooled_CM5=pooled,saved_F4_w3_selected_largest=dict(n=len(f3),minimum=min(f3),maximum=max(f3)),origins=read(D/'ORIGINS.json'),STARTUP_STALL_count=sum(r['event']=='STARTUP_STALL'for r in rows(D/'WATCHDOG.jsonl'))if(D/'WATCHDOG.jsonl').exists()else 0)
 save('FINAL_FACTS.json',desc)
 save('RUNTIME.json',dict(python=sys.version,executable=sys.executable,numpy=np.__version__,scipy=scipy.__version__,platform=list(os.uname()),numerical_thread_caps={k:os.environ.get(k)for k in['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']},native_watchdog='762 algorithm, task/entry paths changed',bootstrap_sha256=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
 save('FINAL_CODE_PINS.json',dict(files={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cjs','.cpp']},science_freeze='PRECOHORT_SEAL.json',postcohort_helpers=['audit766.py','audit_watch766.cpp','resume766.py','resume_watch766.cpp','format_editor766.py'],scope='time-only allocation bookkeeping, cache-authenticated no-value resume, exact existing-power rebuild and late descriptive/metadata; frozen source/counter/gate/finalizer/origin modules unchanged'))
 clocks=list(rows(D/'CLOCK.jsonl'));first=lambda s:min(r['awake_seconds']for r in clocks if r['stage']==s);last=lambda s:max(r['awake_seconds']for r in clocks if r['stage']==s)
 spans=dict(stage0_including_setup_and_final_extension=last('precohort_extra_complete'),stage1=last('saved_context_check_complete')-first('stage1_start'),stage2=last('stage2_complete')-first('stage2_start'),stage3_including_stalls=last('stage3_complete')-first('stage3_start'),stage4=last('stage4_complete')-first('stage4_start'),validation=last('validation_complete')-first('validation_start'))
 save('STAGE_BUDGET_AUDIT.json',dict(envelopes_seconds=spans,limits_seconds=dict(stage0=1200,stage1=900,stage2=600,stage3_nominal=7800,stage4=900,validation=1200),main_unused_stage_borrow_receipt='PREMAIN_TIME_AUDIT.json',hard_cap=14400,delivery_reserve=1500,clock=clock('delivery_final_audit_complete',delivery=True)))
 print('FINAL_FACTS',canon({k:v for k,v in desc.items()if k!='origins'}),flush=True)


def fault_algorithms():
 clock('supplementary_fault_validation_start');import control766 as T;import reduce766 as V
 rr=T.fixture();base=V.tables(rr,'fixture');eye=read(D/'EYE_REDUCER.json');checks=[]
 def expect_rejection(name,fn,detail=None):
  try:fn();caught=False
  except(AssertionError,KeyError):caught=True
  assert caught,name;checks.append(dict(name=name,caught=True,detail=detail))
 # Wrong reducers execute on the real committed passage graph, not injected counts.
 u=R.UF()
 for a,b in S.MAP:u.union(a,b)
 groups=u.components();wrong_sizes=sorted(map(len,groups));wrong=dict(R=sum(wrong_sizes),J=len(wrong_sizes),M=sum(wrong_sizes)-len(wrong_sizes),component_sizes=wrong_sizes,class_histogram={str(k):v for k,v in collections.Counter(wrong_sizes).items()})
 bad=dict(rr[0]);bad.update(wrong);expect_rejection('singleton_inclusive_component_reducer',lambda:V.validate([bad]),{k:wrong[k]for k in['R','J','M']})
 wrong_largest=max(collections.Counter(eye['component_sizes']).values());assert wrong_largest!=eye['largest'];bad=V.augment(rr[0]);bad['largest']=wrong_largest;expect_rejection('histogram_count_max_instead_of_size_max',lambda:V.validate([bad]),dict(wrong=wrong_largest,correct=eye['largest']))
 edges=list(S.MAP)+[(OFF[i]+t,OFF[j]+t)for i,j,f in S.TREE for t in range(f)];hs=(R.Hit*len(edges))()
 for h,(a,b)in zip(hs,edges):
  i=max(i for i,o in enumerate(OFF)if o<=a);j=max(i for i,o in enumerate(OFF)if o<=b);h.i=i;h.j=j;h.s=a-OFF[i];h.u=b-OFF[j];h.n=1
 wrong_open=R.graph(hs,len(edges))
 def eye_adapter_assert():assert(wrong_open['R'],wrong_open['J'],wrong_open['M'],max(wrong_open['component_sizes']))==(363,111,252,5)
 expect_rejection('actual_opening_plus_passage_graph',eye_adapter_assert,{k:wrong_open[k]for k in['R','J','M']})
 aug=[V.augment(r)for r in rr];av,bv=V.join(aug,'R_6_3_W2','K0_F1');correct=paired([x['CM5']for x in av],[x['CM5']for x in bv]);wrong=paired([x['CM5']for x in av],[x['CM5']for x in reversed(bv)]);assert correct!=wrong and any(x['trial']!=y['trial']for x,y in zip(av,reversed(bv)));checks.append(dict(name='reverse_index_join_wrong_trial',caught=True,correct=correct,wrong=wrong))
 # A real pooling reducer doubles a serialized cohort; the production stage adapter rejects it.
 pilot=json.loads(canon(rr))
 for r in pilot:r['trial']+=10000;r['stage']='pilot';r['role_seal']=digest([r['trial'],r['id'],r['stage'],r['packet_hash']])
 mixed=rr+pilot;pooled=V.tables(mixed);assert pooled['groups']['R_6_3_W2/all']['n']==256;expect_rejection('pilot_pooled_in_real_table_reducer',lambda:V.validate(mixed,'fixture'),dict(correct_n=128,wrong_n=256))
 fresh=V.tables(T.fixture(k1=25,kf=5),'fixture')['decision'];saved=read(D/'SAVED_COUNTS.json')['cells'];saved_choice=max(['K0_F1','K0_W1'],key=lambda a:saved['762']['K0_F4_w1']['CM5']['count']if a=='K0_F1'else saved['759']['K0_w1']['CM5']['count']);assert V.best(fresh)!=saved_choice;checks.append(dict(name='real_saved_count_K0_selector',caught=True,correct=V.best(fresh),wrong=saved_choice))
 # Nulls cover the first half, while every original success is in the second half.
 orig=[V.augment(r)for r in T.fixture(rc=0,k1=40,kf=40)if r['id']in['K0_F1','K0_F1_NULL']];orig=[r for r in orig if r['id']=='K0_F1'or r['index']<64];x,y=V.join(orig,'K0_F1','K0_F1_NULL');correct=paired([r['CM5']for r in x],[r['CM5']for r in y]);wrong=tail(sum(r['CM5']for r in orig if r['id']=='K0_F1'),sum(r['CM5']for r in orig if r['id']=='K0_F1_NULL'));assert correct['p_R']==1. and wrong<.0033;checks.append(dict(name='whole_original_count_against_unmatched_null_subset',caught=True,correct=correct,wrong_p=wrong))
 expect_rejection('unmatched_whole_arrays_paired_as_if_matched',lambda:paired([r['CM5']for r in orig if r['id']=='K0_F1'],[r['CM5']for r in orig if r['id']=='K0_F1_NULL']))
 save('SUPPLEMENTARY_FAULT_VALIDATION.json',dict(status='SUPPLEMENTARY_VALIDATION',timing='after first cohort; not retroactively represented as pre-cohort evidence and cannot rescue a failed pre-cohort control',scientific_files_or_values_changed=False,all_caught=True,checks=checks));clock('supplementary_fault_validation_complete')


def eye_windows():
 clock('eye_window_adapter_validation_start');site=read(ROOT/'results/eye_return_ties_20261030/SITES.json');receipts=[];expected=read(D/'EYE_REDUCER.json')
 for name in['baseline_implied_windows','all_implied_windows']:
  windows=site[name];hs=(R.Hit*len(windows))()
  for h,w in zip(hs,windows):h.i=w['i'];h.j=w['j'];h.s=w['start'];h.u=w['other_start'];h.n=w['length']
  z=R.graph(hs,len(windows));assert(z['R'],z['J'],z['M'],max(z['component_sizes']))==(363,111,252,5);assert all(canon(z[k])==canon(expected[k])for k in z)
  receipts.append(dict(bank=name,windows=len(windows),graph_hash=digest(z),R=z['R'],J=z['J'],M=z['M'],largest=max(z['component_sizes'])))
 save('EYE_WINDOW_ADAPTER_VALIDATION.json',dict(status='SUPPLEMENTARY_VALIDATION',timing='after first cohort; independent committed-window adapter confirms identical pre-cohort graph; no label or values changed',raw_eye_reads=0,original_detector_passage_count_in_receipt=18,note='These are the committed maximal implied windows, not an invented list of the18 original detector hits. Pre-cohort class-edge adapter and both real window reductions give identical full component-size lists.',receipts=receipts));clock('eye_window_adapter_validation_complete')


def low_assignments():
 old=read(P762/'MAIN_LOW_ASSIGNMENTS.json')['assignments'];expected={r['index']:r for r in old};new=read(D/'MAIN_LOW_ASSIGNMENTS.json')['assignments'];bad=[]
 for r in new:
  e=expected.get(r['index'])
  if e is None or r['saved_trial']!=e['saved_trial']or r['key_hash']!=e['key_hash']:bad.append(dict(index=r['index'],id=r['id'],old=None if e is None else {k:e[k]for k in['saved_trial','key_hash']},new={k:r[k]for k in['saved_trial','key_hash']}))
 counts=dict(collections.Counter(r['id']for r in new));matched=not bad and counts=={'K0_LOW_W1':1024,'K0_LOW_F1':1024}
 save('LOW_KEY_ASSIGNMENT_AUDIT.json',dict(status='LATE_DESCRIPTIVE',label_weight=0,all_same_as762_assignment=matched,own_counts=counts,old_assignment_count=len(old),old_receipt_sha256=sha(P762/'MAIN_LOW_ASSIGNMENTS.json'),differences=bad));return matched


def map_tests():
 clock('delivery_map_tests_start',delivery=True)
 child(['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory='+str(G/'tmp'),'-e',"process.stderr.write('766_MAP_TEST_ENTRY\\n');require('./tests/test_research_map.cjs');"],'research_map_tests_repaired')
 out=(G/'research_map_tests_repaired.log').read_text();assert 'fail 0'in out;save('MAP_TESTS.json',dict(exit=0,output=out,clock=clock('delivery_map_tests_complete',delivery=True)));print(out,flush=True)

def fold_pending():
 clock('delivery_pending_refold_start',delivery=True);items=[]
 with(ROOT/'notes/IDEAS.md').open('ab')as f:
  for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
   b=p.read_bytes();f.write(b'\n\n'+b+b'\n');items.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));p.unlink()
 old=read(D/'PENDING_FOLD_AFTER_REBASE.json')if(D/'PENDING_FOLD_AFTER_REBASE.json').exists()else dict(rounds=[]);old['rounds'].append(dict(opaque=True,files=items,clock=clock('delivery_pending_refold_complete',delivery=True)));save('PENDING_FOLD_AFTER_REBASE.json',old)


def brief():
 z=read(D/'MAIN_TABLES.json');out=dict(label=read(D/'FINAL_LABEL.json'),comparisons={})
 for a,b in[('R_6_3_W2',b)for b in['K0_W2','K0_W1','K0_F1','R_6_3_W2_NULL']]+[(b,b+'_NULL')for b in['K0_W1','K0_F1']]:out['comparisons'][a+':'+b]=z['comparisons'][a+':'+b+'/all']['events']
 print('COMPLETE_COMPARISONS',canon(out),flush=True)


def refine_report():
 clock('delivery_report_refinement_start',delivery=True);assert read(D/'VALIDATION.json')['passed'];z=read(D/'MAIN_TABLES.json');o=read(D/'ORIGINS.json');label=read(D/'FINAL_LABEL.json')['label'];note=ROOT/'notes/CLEAN_CLASS_CORNER_20261031.md';t=note.read_text();g=z['groups'];p=lambda a,b,e='CM5':z['comparisons'][a+':'+b+'/all']['events'][e]
 nr=p('R_6_3_W2','R_6_3_W2_NULL');kf=p('R_6_3_W2','K0_F1');nk=p('K0_F1','K0_F1_NULL');r=g['R_6_3_W2/all']['events']['CM5']['count'];matched=nr['n10']+nr['cells_00_01_10_11'][3]
 rationale='The full fresh study does not re-establish the deck-plus-reader clean-corner lead under the frozen rule. R6 W2 has '+str(r)+' CM5 corners versus K0 W2/W1/F1 counts '+str([g[a+'/all']['events']['CM5']['count']for a in['K0_W2','K0_W1','K0_F1']])+'. The comparison against fresh K0_best=F1 gives p='+str(kf['p_R'])+', and the matched R6 own-null test gives p='+str(nr['p_R'])+'; both miss the required strict .01. Only '+str(matched)+' of the '+str(r)+' R6 CM5 successes belong to the '+str(nr['n'])+' parent-matched own-null blocks. Counting the other successes against those nulls would use unmatched blocks. K0_best own-null p_NK='+str(nk['p_R'])+' also misses .0033, and the R6-versus-best discordant-share exact95 interval '+str(kf['discordant_share_exact95'])+' is not inside [.20,.80]. No other clean label applies; the score proposal is [0,0]. W2/W1 mean unfenced w2/w1, and F1 means F4(1).'
 t=t.replace('Start: ',rationale+'\n\nStart: ',1)
 extra=['Every supplied historical count was confirmed, including the pooled exposed unfenced-W2 CM5 count22/3840 for R6 versus0/3840 for K0. The selected13 R6 F4(3) corners have largest classes70–107. Arm-name aliases were normalized without changing a value. [Owner-count checklist](../results/clean_class_corner_20261031/OWNER_COUNTS_CHECK.json).',
 'Paired NOBIN5 results are report-only, with no new significance cutoff or label role:',
 '|Original above comparison|Matched n|original-only / comparison-only / both|one-sided p|\n|---|---:|---|---|']
 for a,b in[('R_6_3_W2',b)for b in['K0_W2','K0_W1','K0_F1','R_6_3_W2_NULL']]+[(b,b+'_NULL')for b in['K0_W1','K0_F1']]:
  pp=p(a,b,'NOBIN5');extra.append('|'+a+' : '+b+'|'+str(pp['n'])+'|'+str([pp['n10'],pp['n01'],pp['cells_00_01_10_11'][3]])+'|'+str(pp['p_R'])+'|')
 extra=extra[:2]+['\n'.join(extra[2:])];c=o['cells'];K=c['K0_W2'];R6=c['R_6_3_W2'];W1=c['K0_W1'];extra.append('The origin result is **'+o['label']+'**: false joining-link shares K0 W2='+str(K['false_joining_share'])+', R6 W2='+str(R6['false_joining_share'])+', K0 W1='+str(W1['false_joining_share'])+', all below one quarter. All-link multiset false shares are also only about4.5–4.6%. Removing all false links reduces detected largest medians K0 W2 '+str(K['largest']['median'])+'→'+str(K['clean_largest']['median'])+', R6 W2 '+str(R6['largest']['median'])+'→'+str(R6['clean_largest']['median'])+', K0 W1 '+str(W1['largest']['median'])+'→'+str(W1['clean_largest']['median'])+'. The K0 W2 excess persists under the true-plaintext oracle: it retains '+str(K['types'].get('direct_imposed',0)+K['types'].get('closure_imposed',0))+' true imposed-copy link occurrences versus R6 '+str(R6['types'].get('direct_imposed',0)+R6['types'].get('closure_imposed',0))+' on the same256 sources, plus '+str(K['types'].get('natural',0))+' versus '+str(R6['types'].get('natural',0))+' natural true ties. The immediate explanation is greater retained true-copy coverage. A mechanism explaining that detector/reader difference is still unproved. The true_largest field is global same-symbol multiplicity among detected vertices; clean_largest is the largest connected component after false-link deletion. They should not be interchanged.')
 copies=read(D/'PROSE_SOURCE_COPY_GRAPHS.json');vals=[x['literal_source_passage_graph']['largest']for x in copies['cases']];extra.append('The proper source-copy diagnostic finds pre-encryption literal passage-copy class maxima '+str(vals)+' on eight saved751 C5 sources, versus Eye maximum5. These exact source passage classes already exceed five before a cipher is applied. The initial PROSE_SOURCE_COPIES table counts global letter multiplicities125–201, which is a different quantity and cannot explain a passage-component ceiling by itself. The later exact-copy graph is explicitly LATE_DESCRIPTIVE, selected by the first eight distinct serialized C5 trial IDs, and carries zero label or score weight. It supplies a conditional source-prior explanation of the prose-corner failure, not a population rejection claim. [Source-copy graphs](../results/clean_class_corner_20261031/PROSE_SOURCE_COPY_GRAPHS.json).')
 extra.extend(['Execution qualifications: the two native STARTUP_STALL rows are retained, with cause unestablished. Their automatic retry stopped on the existing completed key file; no main source/packet/row prefix existed. One allowed post-cohort no-value repair authenticated all4096 cached key jobs and resumed identical source/key seeds. No logic repair or fresh redraw was needed. [Key cache](../results/clean_class_corner_20261031/KEY_CACHE_REUSE.json), [native watchdog](../results/clean_class_corner_20261031/NATIVE_WATCHDOG.md).',
 'Before main, time-only bookkeeping restored the originally powered4096 allocation and all report-only cells, using1006.1784seconds of unused earlier-stage forecast allowance above the nominal130minutes. The doubled8806.1784second forecast fit the9528.7031second remaining allowance after preserving origin15, validation20 and delivery25minutes. The rejected3584 proposal and its failed power remain explicit diagnostic receipts; no3584 main cohort ran. Pilot row bytes were identical before/after this correction. [Time audit](../results/clean_class_corner_20261031/PREMAIN_TIME_AUDIT.json).',
 'The origin stage ran once during main, after stages0–2 and only on the already complete frozen first256 trials of each designated cell. It changed no setting or label. Power was replayed during main as independent validation; its inherited stage0_power log tags do not denote a reopened preflight. Both power JSON objects rebuilt canonically in empty storage, and the actual measured ledger was restored. [Power rebuild](../results/clean_class_corner_20261031/POWER_EMPTY_REBUILD.json).',
 'Supplementary validation after the first cohort exercised actual wrong singleton/opening reducers, wrong-trial/pilot pooling and unmatched-null counts, and independently reduced both committed12-window banks to the exact full preflight Eye class list. These later checks are transparently supplementary; they do not replace a failed pre-cohort control or rescue a label. [Fault algorithms](../results/clean_class_corner_20261031/SUPPLEMENTARY_FAULT_VALIDATION.json), [window adapter](../results/clean_class_corner_20261031/EYE_WINDOW_ADAPTER_VALIDATION.json).',
 'Initial native build commands inherited the system temporary directory for possible compiler intermediates. Later compilation explicitly set TMPDIR to this task generated/tmp; scientific runtime outputs/temp/cache were task-local. This execution-locality deviation is disclosed in NATIVE_WATCHDOG.md. No system temporary-directory inspection or cleanup occurred.',
 'The ≤6 and ≤8 rates/CM endpoints, every language-specific gate, raw/event bin, first failure including the new largest-class failure, conditional floors+S2 clean share, exposed Eye5 midrank and log2 clean-share ratio remain report-only in MAIN_TABLES.json. LOW keys are separately checked against762’s saved index assignments in LOW_KEY_ASSIGNMENT_AUDIT.json. No late descriptive table can change the clean label.'])
 marker='\n\nUnbuilt agent-only ideas, ranked by cheapness times plausibility:';assert marker in t;t=t.replace(marker,'\n\n'+'\n\n'.join(extra)+marker,1)
 import format_editor766 as E;oldrep,newrep=E.record(z,label);t=t.replace('Repairs: '+canon(oldrep),'Repairs: '+canon(newrep));ideas=read(D/'UNBUILT_IDEAS.json');old=ideas['ideas'][0]['task'];new='Derive why the frozen K0 detector captures larger true plaintext-copy components than R6 on the same sources, using saved packets and no new draws.';ideas['ideas'][0]['task']=new;save('UNBUILT_IDEAS.json',ideas);t=t.replace(old,new);import re;t=re.sub(r'(?m)(^\|.*\|)\n\n(?=\|)',r'\1\n',t);note.write_text(t)
 ledger=ROOT/'notes/IDEAS.md';b=ledger.read_bytes().replace(old.encode(),new.encode());parts=b.split(b'\n\n',1);daily=['On October 31, I checked whether the leading card deck design still fits repeated groups when no group can contain more than five positions.','The earlier results were confirmed, and the published Eye map contains 363 positions in 111 groups.','I compared newly generated English and Finnish messages with shuffled controls at settings fixed in advance.','The fresh results did not settle the comparison under the rules set before the study began.','No readable Eye text appeared, and the findings still depend on the assumed shared text patterns.'];ledger.write_bytes(('\n'.join(daily)+'\n\n').encode()+(parts[1]if len(parts)>1 else b))
 save('REPORT_REFINEMENT.json',dict(status='LATE_DESCRIPTIVE_EDITORIAL',measured_values_and_label_unchanged=True,includes_matched_null_explanation=True,proper_source_copy_graph_distinguished_from_global_letter_counts=True,origin_overlap_disclosed=True,compiler_temp_qualification_disclosed=True,next_idea_refined_from_report_only_origin_result=True,markdown_table_blank_lines_normalized=True,daily_summary_full_sentences=5,clock=clock('delivery_report_refinement_complete',delivery=True)))


def reporter_repair():
 clock('delivery_reporter_repair_start',delivery=True);import reduce766 as V
 before={stage:sha(G/stage/'rows.jsonl')for stage in['pilot','main']};old=read(D/'REPAIRS.json');assert old['no_value_repairs']==1;new={**old,'events':list(old['events'])};new['no_value_repairs']=2
 new['events'].append(dict(kind='no_value',number=2,values_unchanged=True,description='Map test child exited0 with all11 tests passed; receipt wrapper expected TAP # fail0 but Node emitted spec reporter. Accept the actual fail0 summary without reporter prefix and preserve the first log. No scientific file or measurement changes.'))
 save('REPAIRS.json',new);s=state();s['no_value_repairs']=2;seal(s);label=read(D/'FINAL_LABEL.json')['label'];assert V.finalizer(read(D/'MAIN_TABLES.json')['decision'])==label
 note=ROOT/'notes/CLEAN_CLASS_CORNER_20261031.md';t=note.read_text().replace('Repairs: '+canon(old),'Repairs: '+canon(new));t=t.replace('One allowed post-cohort no-value repair authenticated all4096 cached key jobs and resumed identical source/key seeds.','The first allowed post-cohort no-value repair authenticated all4096 cached key jobs and resumed identical source/key seeds. The second adapted the map-test receipt parser after the test child had already passed all11 cases with exit0.');note.write_text(t)
 after={stage:sha(G/stage/'rows.jsonl')for stage in['pilot','main']};assert before==after;save('DELIVERY_REPAIR_AUDIT.json',dict(kind='no_value',number=2,rows_sha256_before=before,rows_sha256_after=after,unchanged=True,label=label,actual_repair_counts={k:new[k]for k in['logic_repairs','no_value_repairs','formatting_repairs']},first_test_log='generated/research_map_tests.log',clock=clock('delivery_reporter_repair_complete',delivery=True)))
 map_tests()
 files={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cjs','.cpp']};pre=read(D/'PRECOHORT_SEAL.json')['code'];assert all(files[n]==h for n,h in pre.items());save('FINAL_CODE_PINS.json',dict(files=files,science_freeze='PRECOHORT_SEAL.json',all_precohort_files_unchanged=True,postcohort_helpers=sorted(set(files)-set(pre)),scope='time accounting, cache-authenticated no-value resume, exact power/metadata validation, late descriptions, narrative formatting and Node reporter repair; no source/cipher/detector/gate/solver/label change'))

if __name__=='__main__':globals()[sys.argv[1]]()
