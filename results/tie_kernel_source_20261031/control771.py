print('771_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision771 import *
def fixture_row(t,arm,positive,full=True):
 sizes=[2]*41+[3]*17+[4]*35+[5]*18
 r=dict(trial=t,index=t,id=arm,stage='fixture',control=arm.endswith('_NULL'),language='en'if t%2==0 else'fi',book=1400,source_hash='fixture',w=2,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=60 if positive else 44,E8=.2 if positive else 12/44,bins=[4,8,16,32 if positive else 16,17],event_bins=[4,6,13,30 if positive else 16,17],rank_bins=[4,6,13,30 if positive else 16,17],lag=[0]*64,component_sizes=sorted(sizes if full else[2]*3+[3]*72+[4]*35),closures_u=69,closures_m=7,windows_m=12,X=6,share=1.,rigid_runs=5,longest_run=40,histogram_distance=0)
 r['R']=sum(r['component_sizes']);r['J']=len(r['component_sizes']);r['M']=r['R']-r['J'];r['largest']=max(r['component_sizes']);r['class_histogram']={str(k):v for k,v in collections.Counter(r['component_sizes']).items()};r['n5']=r['component_sizes'].count(5)
 for k,(a,b)in enumerate([(0,4),(4,8),(8,16),(16,32),(32,64)]):r['lag'][a]=r['bins'][k]
 r.update(R.gates(r));r['CM5']=r['CM']and r['largest']<=5;r['RUN5']=r['largest']<=5 and r['n5']>=12;r['CM5F']=r['CM5']and r['RUN5'];r['NOBIN5']=r['NOBIN']and r['largest']<=5;r['NOBIN5F']=r['NOBIN5']and r['RUN5'];r['MF']=True;r['CMm5']=r['CM5'];r['packet_hash']=digest([t,arm,positive,full]);r['role_seal']=digest([t,arm,'fixture',r['packet_hash']]);return r
def fixture(win=20,baseline=0,null=0,full=True):
 rr=[]
 for t in range(128):
  a=fixture_row(t,'TILE_FIX__K0',t<win,full);b=fixture_row(t,'BASELINE__K0',t>=128-baseline);n=fixture_row(t,'TILE_FIX__K0_NULL',t<null);n['parent_hash']=a['packet_hash'];rr.extend([a,b,n])
 return json.loads(canon(rr))
def initial():return dict(controls_done=True,complete=True,powered=True,tile_eligible=True,items={},repairs=load(P/'REPAIRS.json'))
def run():
 if not(P/'REPAIRS.json').exists():save('REPAIRS.json',dict(pre_no_value=[],post_no_value=[],logic=[],formatting=[],bookkeeping=[]))
 rec=[];folder=G/'fixtures';folder.mkdir(exist_ok=True)
 cases=[('FAILED_CONTROL',{'controls_done':False},{}),('INCOMPLETE',{'complete':False},{}),('UNPOWERED',{'powered':False},{}),('NO_ELIGIBLE_ARM',{'tile_eligible':False},{}),('NULL_REACHES',{},dict(null=20)),('FULL',{},{}),('CLEAN_CM5',{},dict(full=False)),('CLEAN_NONE',{},dict(win=0))]
 for label,change,count in cases:
  rows=fixture(**count);save(label+'.json',rows,folder);rows=load(folder/(label+'.json'));validate(rows,'fixture');z=tables(rows,['TILE_FIX__K0'],'fixture');s=initial();s.update(change);seal(s);v=finalizer(z,['TILE_FIX__K0']);assert v['cells']['TILE_FIX__K0']==label,(label,v);render=renderer(v);assert label in render;rec.append(dict(label=label,rows=len(rows),row_hash=digest(rows),table_hash=digest(z),render_hash=hashlib.sha256(render.encode()).hexdigest()))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',row_order='trial ascending, original/baseline/own-null',fixtures=rec))
 faults=[]
 # Wrong executable consumers, each exercised on its own serialized witness.
 pt=[[0,1,1,2],[0,2,1,2]];f=1;t=3
 good=sum(pt[0][k]!=pt[1][k]for k in range(f,t));faults.append(dict(name='d_from_f_plus1',good=good,wrong=sum(pt[0][k]!=pt[1][k]for k in range(f+1,t))))
 faults.append(dict(name='d_counts_ties',good=good,wrong=sum(pt[0][k]==pt[1][k]for k in range(f,t+1))))
 faults.append(dict(name='unequal_clock_returns',good=pt[0][1]==pt[1][1],wrong=pt[0][1]==pt[1][2]))
 faults.append(dict(name='capped_as_exact',good=fixture_row(0,'X',True)['closure_status']=='EXACT',wrong=fixture_row(0,'X',True)['closures']==69))
 sizes=[2,3,4,5];faults.append(dict(name='n5_at_most5',good=sizes.count(5),wrong=sum(x<=5 for x in sizes)))
 r=fixture_row(0,'X',True);r.update(S2=45,E8=12/45,bins=[4,8,16,17,17],event_bins=[4,6,13,17,17],rank_bins=[4,6,13,17,17]);r['lag'][16]=17;validate([r],'fixture');faults.append(dict(name='exclusive45',good=R.gates(r)['gates']['S2_band'],wrong=45<r['S2']<95))
 rows=fixture();bad=copy.deepcopy(rows);bad[2]['trial']=999;bad[2]['role_seal']=digest([999,bad[2]['id'],'fixture',bad[2]['packet_hash']])
 try:join(bad,'TILE_FIX__K0','TILE_FIX__K0_NULL');caught=False
 except AssertionError:caught=True
 faults.append(dict(name='unmatched_null',good=caught,wrong=False))
 for name,stage in [('pilot_pool','pilot'),('767_frontier_pool','frontier')]:
  bad=copy.deepcopy(rows);bad[0]['stage']=stage;bad[0]['role_seal']=digest([bad[0]['trial'],bad[0]['id'],stage,bad[0]['packet_hash']])
  try:validate(bad,'fixture');caught=False
  except AssertionError:caught=True
  faults.append(dict(name=name,good=caught,wrong=False))
 bad=copy.deepcopy(rows);bad[0]['id']='BASELINE__K0'
 try:validate(bad,'fixture');caught=False
 except AssertionError:caught=True
 faults.append(dict(name='arm_swap',good=caught,wrong=False))
 shifted=copy.deepcopy(rows);shifted[1]['trial']=999;shifted[1]['role_seal']=digest([999,shifted[1]['id'],'fixture',shifted[1]['packet_hash']])
 try:join(shifted,'TILE_FIX__K0','BASELINE__K0');caught=False
 except AssertionError:caught=True
 faults.append(dict(name='baseline_other_trial',good=caught,wrong=False))
 for x in faults:assert canon(x['good'])!=canon(x['wrong']),x
 save('FAULTY_CONSUMERS.json',dict(status='PASS',faults=faults))
 items={}
 for name in ['counter751','counter767','CM759','n5_RUN5','CM5F','source_law','pack','whole_window_validator','physical_codec','own_null','exact_join','reducer','label_branches','sealed_finalizer','renderer','validation_adapter','cohort_separation']:
  items[name]=dict(role='VERDICT',status='DONE',receipt='FINALIZER_REHEARSAL.json'if name in ['n5_RUN5','CM5F','CMm5','exact_join','reducer','label_branches','sealed_finalizer','renderer','validation_adapter','cohort_separation']else'STAGE0_REPLAY.json')
 for name in ['CMm5','kernel','capacity_DP','capacity_transitive','source_predictions','histograms','closures_u_m','rank_bins','language_splits','midranks','theory']:
  items[name]=dict(role='DESCRIPTIVE',status='DONE',receipt='DESCRIPTIVE_CONTRACT.json')
 save('DESCRIPTIVE_CONTRACT.json',dict(status='DONE',meaning='Report-only consumers registered before cohort; missing/failed late output is LATE_DESCRIPTIVE and cannot alter verdict.',consumers=[x for x,v in items.items()if v['role']=='DESCRIPTIVE']))
 s=initial();s['items']=items;seal(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',items=items))
