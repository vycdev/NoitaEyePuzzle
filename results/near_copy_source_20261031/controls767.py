print('767_CONTROLS',flush=True)
import faulthandler;faulthandler.enable()
from decision767 import *
from audit767 import source_check,independent_plain
def ledger():
 return dict(controls_done=True,complete=True,built=True,powered=True,step_stop=None,items={x:dict(role=role,status='DONE',receipt=rec)for x,role,rec in[
 ('source_and_pack_pins','VERDICT','INPUT_PINS.json'),('751_detector','VERDICT','SAVED_REPLAY.json'),('759_capped_algebra','VERDICT','EYE_RECOUNT.json'),('uncapped_and_merged_closures','DESCRIPTIVE','SAVED_REPLAY.json'),('final_text_largest_R_J_M_histogram','VERDICT','FAULTY_CONSUMERS.json'),('WHOLE_law','VERDICT','LAW_CONTROLS.json'),('NEAR_SUB_law','VERDICT','LAW_CONTROLS.json'),('NEAR_INDEL_law','VERDICT','LAW_CONTROLS.json'),('OVERLAP_law','VERDICT','LAW_CONTROLS.json'),('exact_capacity_pack','VERDICT','LAW_CONTROLS.json'),('tie_separator_DP','VERDICT','LAW_CONTROLS.json'),('physical_codec','VERDICT','SAVED_REPLAY.json'),('own_null_channel','VERDICT','PIPELINE_CONTROL.json'),('matched_join','VERDICT','FAULTY_CONSUMERS.json'),('no_pilot_or_frontier_pooling','VERDICT','FAULTY_CONSUMERS.json'),('CM_C5_C55_CM5','VERDICT','FINALIZER_REHEARSAL.json'),('all_labels','VERDICT','FINALIZER_REHEARSAL.json'),('finalizer_sealed_state','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('validation_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('power_independent_coupling','VERDICT','POWER.json'),('rank_bins','DESCRIPTIVE','PIPELINE_CONTROL.json'),('source_prediction_arithmetic','DESCRIPTIVE','SETTINGS.json'),('Stage1_restart_reading','DESCRIPTIVE','SAVED_ROWS.json')]},repairs=load(P/'REPAIRS.json'))
def primitive(t,arm,flag=False,partial=False,**updates):
 flag=bool(flag);partial=bool(partial)
 sizes=[2]*41+[3]*17+[4]*35+[5]*18
 if partial and flag:sizes=[2]*111
 r=dict(trial=t,index=t,id=arm,stage='fixture',control=arm.endswith('_NULL'),language='en'if t%2==0 else'fi',book=1400,source_hash='fixture',packet_hash=digest([t,arm,flag,partial]),w=2,passages=18 if flag else 0,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=[0]*64,opportunities=[36]*64,bins=[4,8,16,32,17]if flag else[4,8,8,10,17],event_bins=[4,8,16,32,17],rank_bins=[4,8,16,32,17],component_sizes=sizes,largest=max(sizes),R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),class_histogram={str(k):v for k,v in collections.Counter(sizes).items()},closures_u=69,closures_m=7,share=1.,rigid_runs=4,longest_run=36,histogram_distance=0,closure_concentration=1.)
 r.update(updates)
 for k,(a,b)in enumerate([(0,4),(4,8),(8,16),(16,32),(32,64)]):r['lag'][a]=r['bins'][k]
 r['S2']=sum(r['lag'][:32]);r['E8']=sum(r['lag'][:8])/r['S2'];r.update(R.gates(r));r['C5']=r['joint']and r['doubles']==0 and r['gates']['S2_band']and r['gates']['bin1']and r['gates']['bin2'];r['C55']=r['C5']and r['largest']<=5;r['CM5']=r['CM']and r['largest']<=5;r['NOBIN5']=r['NOBIN']and r['largest']<=5;r['role_seal']=digest([t,arm,r['stage'],r['packet_hash']]);return r
CELL='FIXTURE__K0';BASE='BASELINE__K0'
def cohort(n=128,nnull=None,win=20,baseline=0,null=0,partial=False,floorprice=False):
 nnull=n if nnull is None else nnull;rows=[]
 for t in range(n):
  a=primitive(t,CELL,t<win,partial);b=primitive(t,BASE,t>=n-baseline)
  if floorprice:a=primitive(t,CELL,False,bins=[4,8,16,32,17])
  rows.extend([a,b])
  if t<nnull:
   q=primitive(t,CELL+'_NULL',t<null,partial);q['parent_hash']=a['packet_hash'];rows.append(q)
 return json.loads(canon(rows))
def rehearsal():
 folder=G/'fixtures';folder.mkdir(exist_ok=True);receipts=[]
 specs=[('FAILED_CONTROL',dict(controls_done=False),{}),('INCOMPLETE',dict(complete=False),{}),('NOT_BUILT',dict(built=False),{}),('CLOSURE_UNREACHED',dict(step_stop='CLOSURE_UNREACHED'),{}),('NO_ELIGIBLE_ARM',dict(step_stop='NO_ELIGIBLE_ARM'),{}),('UNPOWERED',dict(powered=False),{}),('CLEAN_NULL_REACHES',{},dict(null=20)),('CLEAN_SOURCE_CANDIDATE',{},{}),('CLEAN_SOURCE_PARTIAL',{},dict(partial=True)),('CLEAN_FLOOR_PRICE',{},dict(win=0,floorprice=True)),('CLEAN_NONE',{},dict(win=0))]
 for expected,updates,counts in specs:
  rs=cohort(**counts);save(expected+'.json',rs,folder);rs=load(folder/(expected+'.json'));validate(rs,'fixture');z=tables(rs,[CELL],'fixture');s=ledger();s.update(updates);seal(s);v=finalizer(z,[CELL]);text=renderer(v);assert v['cells'][CELL]['label']==expected,(expected,v)
  receipts.append(dict(expected=expected,actual=v,rows=len(rs),row_order='ascending trial, original, baseline, own null',row_hash=digest(rs),table_hash=digest(z),render_hash=hashlib.sha256(text.encode()).hexdigest()))
 seal(ledger());save('FINALIZER_REHEARSAL.json',dict(status='PASS',labels=receipts))
def faults():
 out=[]
 six=primitive(0,CELL,True);six['component_sizes']=[2]*108+[6];six.update(R=222,J=109,M=113,largest=6)
 # Real mutant filters out the six as if only singleton exclusion were needed.
 correct=six['largest']<=5;wrong=max([n for n in six['component_sizes']if n<=5],default=0)<=5;assert correct!=wrong;out.append(dict(name='class_six_singleton_filter',correct=correct,wrong=wrong))
 rr=cohort();mut=copy.deepcopy(rr);mut[2]['trial']=999;mut[2]['role_seal']=digest([999,mut[2]['id'],mut[2]['stage'],mut[2]['packet_hash']])
 try:join(mut,CELL,CELL+'_NULL');caught=False
 except AssertionError:caught=True
 assert caught;out.append(dict(name='unmatched_null',production_rejects=caught,mutant='zip arrays without trial join'))
 for stage in('pilot','frontier'):
  try:validate(rr,stage);caught=False
  except AssertionError:caught=True
  assert caught;out.append(dict(name=stage+'_pooled_into_main',production_rejects=caught,wrong_accepts=validate(rr)))
 mut=copy.deepcopy(rr);mut[0]['id']=BASE
 try:validate(mut);caught=False
 except AssertionError:caught=True
 assert caught;out.append(dict(name='arm_swap',production_rejects=caught))
 r=primitive(0,CELL,True);assert r['closure_status']=='AT_LEAST'and r['closures']==69
 out.append(dict(name='capped_read_as_exact',correct_exact=r['closure_status']=='EXACT',wrong_exact=r['closures']==69));assert not out[-1]['correct_exact']and out[-1]['wrong_exact']
 # Final-text quote checker is exercised on an actual generated source below.
 save('FAULTY_CONSUMERS.json',dict(status='PASS',rows=out))
def law_controls(node):
 rows=[];faults=load(P/'FAULTY_CONSUMERS.json')['rows'];seen=set()
 for d in load(P/'SETTINGS.json')['settings']:
  if d['shape']in seen:continue
  s=node.call(dict(mode='source',law=d['id'],trial=767001000));
  if 'status'in s:continue
  source_check(s);z=plainstats(s['pt']);a=independent_plain(s['pt']);assert all(z[f]==a[f]for f in a)
  rows.append(dict(shape=d['shape'],source_hash=digest(s),R=z['R'],J=z['J'],largest=z['largest'],whole_check=True));seen.add(d['shape'])
  if d['shape']=='WHOLE':
   mutant=copy.deepcopy(s);q=next(q for q in mutant['plan']['windows']if q['kind']=='quotation');cp=q['copies'][0];mutant['pt'][cp['body']][cp['start']]=(mutant['pt'][cp['body']][cp['start']]+1)%s['A']
   try:source_check(mutant);caught=False
   except AssertionError:caught=True
   assert caught;faults.append(dict(name='proposal_instead_of_final',production_rejects=caught,wrong_accepts=q['tokens']==s['plan']['windows'][s['plan']['windows'].index(next(x for x in s['plan']['windows']if x['kind']=='quotation'))]['tokens']))
   assert plainstats(mutant['pt'])['R']!=z['R'];faults.append(dict(name='R_from_plan_after_substitution',correct_R=plainstats(mutant['pt'])['R'],wrong_R=z['R']))
  if d['shape']=='NEAR_SUB':
   mutant=copy.deepcopy(s);q=next(q for q in mutant['plan']['windows']if q['kind']=='quotation');cp=q['copies'][0];e=cp['edits'][0];e['value']=cp['tokens'][e['at']-1];cp['tokens'][e['at']]=e['value'];mutant['pt'][cp['body']][cp['start']+e['at']]=e['value']
   try:source_check(mutant);caught=False
   except AssertionError:caught=True
   assert caught;faults.append(dict(name='edit_makes_double',production_rejects=caught))
 assert seen=={'WHOLE','NEAR_SUB','NEAR_INDEL','OVERLAP'},seen
 save('LAW_CONTROLS.json',dict(status='PASS',shapes=rows,construction='exact per-body capacity and finite exact tile partition DP; no rare-guard rejection'))
 save('FAULTY_CONSUMERS.json',dict(status='PASS',rows=faults))
def pipeline_control(node):
 t=767002000;s=node.call(dict(mode='source',trial=t,law='BASELINE'));s.update(index=0,w=2);ks=node.call(dict(mode='keys',A=s['A'],trial=t));rs=[];qs=[]
 for machine in('K0','R_6_3'):
  q=W.packet(s,ks[machine],'CONTROL__'+machine,'control');qs.append(q)
  for pt,ct in zip(q['pt'],q['S']):assert W.codec(q['key'],pt)==ct and W.codec(q['key'],ct,True)==pt
  n=W.null_packet(q);assert W.null_packet(q)==n;qs.append(n);rs.extend(map(measured,[q,n]))
 validate(rs,'control');save('pipeline_packets.json',qs,G);save('PIPELINE_CONTROL.json',dict(status='PASS',originals=2,nulls=2,characters=2054,row_hash=digest(rs),packet_hash=digest(qs),null_replay=True,physical=True))
def power_serial_retired():
 # Each replicate passes serialized complete measurement rows through the real
 # validation adapter, reducer, sealed-ledger finalizer, and renderer.
 folder=G/'power';folder.mkdir(exist_ok=True);results=[];seal(ledger())
 for n,nn in[(3072,1536),(4096,2048)]:
  scenarios={};rng=np.random.default_rng(767080000+n)
  for scenario in('candidate','partial'):
   labels=collections.Counter();reps=200
   for rep in range(reps):
    u=rng.random((n,3));rows=[]
    for t in range(n):
     if scenario=='candidate':af=u[t,0]<.006;bf=u[t,1]<.0002;nf=u[t,2]<.0002;ap=False
     else:af=u[t,0]<.015;bf=u[t,1]<.001;nf=u[t,2]<.001;ap=not(u[t,0]<.0005)
     a=primitive(t,CELL,af,ap);b=primitive(t,BASE,bf,scenario=='partial');rows.extend([a,b])
     if t<nn:
      q=primitive(t,CELL+'_NULL',nf,scenario=='partial');q['parent_hash']=a['packet_hash'];rows.append(q)
    rows=json.loads(canon(rows));z=tables(rows,[CELL],'fixture',verdict_only=True);v=finalizer(z,[CELL]);assert renderer(v).startswith(v['strongest']);labels[v['cells'][CELL]['label']]+=1
    if rep%25==24:clock('power_progress',allocation=n,scenario=scenario,reps=rep+1)
   expected='CLEAN_SOURCE_CANDIDATE'if scenario=='candidate'else'CLEAN_SOURCE_PARTIAL';k=labels[expected];scenarios[scenario]=dict(reps=reps,success=k,power=k/reps,exact95=D.interval(k,reps),labels=dict(labels));clock('power_'+str(n)+'_'+scenario)
  passed=all(v['power']>=.70 for v in scenarios.values());results.append(dict(n=n,null_n=nn,scenarios=scenarios,passed=passed))
  save('POWER.json',dict(status='PASS'if passed else'UNPOWERED',coupling='independent',candidate_rates=dict(cell_CM5=.006,baseline_and_null_CM5=.0002),partial_rates=dict(cell_C55=.015,cell_CM5=.0005,baseline_and_null_C55=.001),allocations=results,powered=passed,main_n=n,null_n=nn))
  if passed:return True
 return False
def power():
 # Power uses the production exact paired test and the unmodified real
 # ledger-reading finalizer. A serialized full-row parity panel certifies the
 # decision projection; descriptive quantiles are not Monte Carlo endpoints.
 seal(ledger());results=[];parity=[]
 def compact(flags,n,nn):
  ca,ba,na=flags;groups={};comp={}
  for arm,arr in[(CELL,ca),(BASE,ba),(CELL+'_NULL',na)]:
   groups[arm+'/all']=dict(n=len(arr[0]),events={f:dict(count=int(np.count_nonzero(v)),n=len(v))for f,v in zip(('CM5','C55'),arr)},scalar={'S2':dict(median=30)},largest_shares={'5':dict(count=len(arr[0]),n=len(arr[0]))},first_failure={'passages':int(np.count_nonzero(~arr[1]))})
  for other,arr in[(BASE,ba),(CELL+'_NULL',na)]:
   count=len(arr[0]);comp[CELL+':'+other+'/all']=dict(events={f:D.paired(ca[k][:count],arr[k])for k,f in enumerate(('CM5','C55'))})
  return dict(groups=groups,comparisons=comp)
 for n,nn in[(3072,1536),(4096,2048)]:
  scenarios={};rng=np.random.default_rng(767080000+n)
  for scenario in('candidate','partial'):
   labels=collections.Counter();reps=1000
   for rep in range(reps):
    u=rng.random((n,3));rates=(.006,.0002)if scenario=='candidate'else(.015,.001)
    ca55=u[:,0]<rates[0];ba55=u[:,1]<rates[1];na55=u[:nn,2]<rates[1]
    flags=[(ca55 if scenario=='candidate'else u[:,0]<.0005,ca55),(ba55 if scenario=='candidate'else np.zeros(n,dtype=bool),ba55),(na55 if scenario=='candidate'else np.zeros(nn,dtype=bool),na55)]
    z=compact(flags,n,nn)
    if rep<2:
     rows=[]
     for t in range(n):
      a=primitive(t,CELL,flags[0][1][t],not flags[0][0][t]);b=primitive(t,BASE,flags[1][1][t],not flags[1][0][t]);rows.extend([a,b])
      if t<nn:
       q=primitive(t,CELL+'_NULL',flags[2][1][t],not flags[2][0][t]);q['parent_hash']=a['packet_hash'];rows.append(q)
     rows=json.loads(canon(rows));full=tables(rows,[CELL],'fixture',verdict_only=True)
     for other in(BASE,CELL+'_NULL'):
      assert full['comparisons'][CELL+':'+other+'/all']['events']==z['comparisons'][CELL+':'+other+'/all']['events']
     assert finalizer(full,[CELL])==finalizer(z,[CELL]);parity.append(dict(n=n,scenario=scenario,rep=rep,serialized_row_hash=digest(rows),same_exact_tests_and_label=True))
    v=finalizer(z,[CELL]);assert renderer(v).startswith(v['strongest']);labels[v['cells'][CELL]['label']]+=1
   wanted='CLEAN_SOURCE_CANDIDATE'if scenario=='candidate'else'CLEAN_SOURCE_PARTIAL';k=labels[wanted];scenarios[scenario]=dict(reps=reps,success=k,power=k/reps,exact95=D.interval(k,reps),labels=dict(labels));clock('power_'+str(n)+'_'+scenario)
  passed=all(v['power']>=.70 for v in scenarios.values());results.append(dict(n=n,null_n=nn,scenarios=scenarios,passed=passed));save('POWER.json',dict(status='PASS'if passed else'UNPOWERED',coupling='independent',candidate_rates=dict(cell_CM5=.006,baseline_and_null_CM5=.0002),partial_rates=dict(cell_C55=.015,cell_CM5=.0005,baseline_and_null_C55=.001),allocations=results,powered=passed,main_n=n,null_n=nn,full_serialized_projection_parity=parity,method='Every replicate uses the real exact paired test, sealed-ledger finalizer and renderer. Complete serialized rows independently certify the projected decision input.'))
  if passed:return True
 return False
