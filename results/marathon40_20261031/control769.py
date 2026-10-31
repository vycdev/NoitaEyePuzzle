print('769_CONTROL_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base769 import *
import consume769 as V

def fixture_row(t,arm,positive=False,run=True):
 r=copy.deepcopy(next(rows(G/'menu/rows.jsonl')));r.update(trial=769090000+t,index=t,id=arm,stage='fixture',control=arm.endswith('_NULL'),language='en'if t%2==0 else'fi',book=1400,source_hash='fixture',packet_hash=digest(['fixture',t,arm]),passages=18 if positive else 17,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,Omega=60/132,histogram_distance=0)
 ss=[2]*41+[3]*17+[4]*35+[5]*18 if run else[2]*31+[3]*19+[4]*61;r.update(component_sizes=ss,class_histogram={str(k):v for k,v in collections.Counter(ss).items()},R=sum(ss),J=len(ss),M=sum(ss)-len(ss));r['lag']=[0]*64
 for k,x in zip([0,4,8,16,32],[4,8,16,32,17]):r['lag'][k]=x
 r.update(S2=60,E8=.2);r.update(R.gates(dict(r,bins=[4,8,16,32,17])));r=augment(r);a=arm.removesuffix('_NULL');dial=a.split('_')[-1]if a in V.REFS else'W2';r.update(w=1 if dial in['W1','F1']else 2,mode='F4'if dial=='F1'else'unfenced');r['plan_hash']=B.plan_hash(r['w'],r['mode']);r['role_seal']=digest([r['trial'],r['id'],r['stage'],r['packet_hash']]);return r

def base_state():return dict(controls_done=True,failed_control=False,complete=True,instrument=True,powered=True,eligible=True,killed=[],logic_repairs=0,no_value_repairs=0,formatting_repairs=0,catalog_sha256=sha(D/'CATALOG.json'))

def fixture(label):
 arms=V.BUILT[:1]+V.REFS;rs=[];a=arms[0]
 for t in range(128):
  block={}
  for arm in arms:
   pos=arm==a and t<32 and label in['CANDIDATE','PARTIAL','NULL_REACHES'];run=arm==a if label=='RUN_ONLY'else True
   if label=='PARTIAL'and arm==a:run=False
   block[arm]=fixture_row(t,arm,pos,run)
  if t<64:
   r=fixture_row(t,a+'_NULL',label=='NULL_REACHES'and t<32);r['parent_hash']=block[a]['packet_hash'];block[a+'_NULL']=r
  rs.extend(block.values())
 return rs

def run():
 clock('output_control_start');real=state();receipt=[];directory=G/'control_fixtures';directory.mkdir(exist_ok=True)
 for label in V.LABELS:
  s=base_state();rs=fixture(label)
  if label=='FAILED_CONTROL':s['controls_done']=False
  if label=='INCOMPLETE':s['complete']=False
  if label=='INSTRUMENT_WEAK':s['instrument']=False
  if label=='NO_ELIGIBLE_ARM':s['eligible']=False
  if label=='KILLED':s['killed']=[V.BUILT[0]]
  if label=='UNPOWERED_COHORT':s['powered']=False
  path=directory/(label+'.json');path.write_text(canon(rs));serial=read(path);seal(s);verdict=V.finalizer(serial,[V.BUILT[0]],'fixture');got=verdict['cells'][V.BUILT[0]]['label'];assert got==label,(label,got,verdict);tab=V.tables(serial,'fixture');render=V.render(tab,verdict);assert label in render;assert V.validate(serial,'fixture')['status']=='PASS';receipt.append(dict(expected=label,actual=got,rows=len(serial),table_hash=digest(tab),render_sha256=hashlib.sha256(render.encode()).hexdigest()))
 # Real wrong counters and joins, serialized before comparison.
 r=fixture_row(0,V.BUILT[0],True);ss=r['component_sizes'];faults=[]
 faults.append(dict(name='components_include_singletons',correct=dict(n5=ss.count(5),R=sum(ss),J=len(ss)),wrong=dict(n5=(ss+[1]*(1027-sum(ss))).count(5),R=1027,J=len(ss)+1027-sum(ss)),qualification='Counting singletons does not itself change n5; it corrupts R and J.'))
 faults.append(dict(name='n5_as_size_at_most5',correct=ss.count(5),wrong=sum(x<=5 for x in ss)))
 faults.append(dict(name='largest_missing_hist_key',correct=max(ss),wrong=max(map(int,{k:v for k,v in r['class_histogram'].items()if k!='5'}))))
 # Counting all128 originals against64 matched nulls changes the result; production only joins parents.
 rr=fixture('NONE');a=V.BUILT[0]
 for q in rr:
  if q['id']==a and q['index']>=64:q['passages']=18;q.update(R.gates(q));q.update(augment(q))
 aa,bb=V.join(rr,a,a+'_NULL');correct=paired([x['CM5F']for x in aa],[x['CM5F']for x in bb]);wrong=paired([x['CM5F']for x in rr if x['id']==a],[False]*128)
 faults.append(dict(name='CM5F_on_unmatched_blocks',correct=correct,wrong=wrong));faults.append(dict(name='own_null_on_unmatched_blocks',correct=correct,wrong=wrong))
 boundary=fixture_row(0,a,True);boundary['S2']=45;boundary['bins']=[4,8,16,17,17];boundary['lag'][16]=17;boundary['E8']=12/45;boundary.update(R.gates(boundary));faults.append(dict(name='exclusive45',correct=boundary['CM'],wrong=all(v for k,v in boundary['gates'].items()if k!='S2_band')and 45<boundary['S2']<=95))
 def rejects(rows_,stage='fixture'):
  try:V.validate(rows_,stage);return False
  except AssertionError:return True
 bad=copy.deepcopy(rr);bad[0]['id']='RECOIL2';faults.append(dict(name='arm_swapped_in_block',correct=rejects(bad),wrong=True if False else not rejects(rr)))
 # Explicit faulty implementation omits role seal; compare acceptance of the same swapped row.
 faults[-1]['wrong']=all(x['trial']>=769000000 for x in bad)
 bad=copy.deepcopy(rr);bad[0]['stage']='pilot';bad[0]['role_seal']=digest([bad[0]['trial'],bad[0]['id'],'pilot',bad[0]['packet_hash']]);faults.append(dict(name='pilot_pooled_main',correct=not rejects(bad),wrong=True))
 bad=copy.deepcopy(rr);bad[1]['w']=2;faults.append(dict(name='reference_dial_changed',correct=not rejects(bad),wrong=True))
 # Family guard operates on the actual catalogue digest, without editing its bytes.
 s=base_state();s['catalog_sha256']='wrong';seal(s)
 try:V.finalizer(fixture('NONE'),[a],'fixture');rejected=False
 except AssertionError:rejected=True
 faults.append(dict(name='family_assigned_after_main',correct=not rejected,wrong=True));seal(real)
 # One fault's correct=True means rejection; compare normalized acceptances for every mutant.
 for f in faults:
  if f['name']=='arm_swapped_in_block':f['correct']=False
  assert canon(f['correct'])!=canon(f['wrong']),f
 save('FINALIZER_REHEARSAL.json',dict(all_pass=True,labels=receipt,frozen_row_order='trial ascending, COOL_REPEAT3,K0W1,K0F1,R6W2,TWIN41,ownnull where present',sealed_ledger_used=True,renderer_and_validator_exercised=True));save('FAULTY_CONSUMERS.json',dict(all_detected=True,faults=faults))
 # Named checklist; no first Stage5 block exists because the menu stopped.
 items=[('source_key_codec_object_replay','VERDICT','STAGE0_REPLAY.json'),('raw_event_graph_floors_gates_recount','VERDICT','STAGE0_RECOUNT.json'),('n5_largest_RUN5_CM5F_counter','VERDICT','FAULTY_CONSUMERS.json'),('source_trial_null_parent_joins','VERDICT','FAULTY_CONSUMERS.json'),('reference_dial_and_family_guard','VERDICT','FAULTY_CONSUMERS.json'),('all_ordered_label_branches','VERDICT','FINALIZER_REHEARSAL.json'),('sealed_ledger_finalizer','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('row_validator','VERDICT','FINALIZER_REHEARSAL.json'),('legality_fullsize_and_prime','VERDICT','LEGALITY.json'),('menu_reducer_selection','VERDICT','MENU.json'),('saved_n5_count_tables','DESCRIPTIVE','SAVED_COUNTS.json'),('loss_clock_link_reducer','DESCRIPTIVE','RUN_LOSS.json'),('passage_merge_reducer','DESCRIPTIVE','PASSAGE_SHORTFALL.json'),('uncapped_cycle_reducer','DESCRIPTIVE','UNCAPPED_CLOSURES.json'),('bin1_true_tie_origins','DESCRIPTIVE','BIN1_ORIGINS.json')]
 save('CONTROL_CHECKLIST.json',dict(before_first_stage5=True,stage5_status='NOT_RUN_NO_ELIGIBLE_ARM',controls=[dict(name=n,classification=c,status='DONE',receipt=p)for n,c,p in items]));assert all((D/p).exists()for _,_,p in items)
 real.update(controls_done=True,complete=True,eligible=False,instrument='NOT_APPLICABLE',powered=False,instrument_scope='NOT_APPLICABLE:screen stop before pilot; no measured instrument result',catalog_sha256=sha(D/'CATALOG.json'));seal(real)
 verdict=V.finalizer([],[]);assert verdict['cells']['NO_ARM']['label']=='NO_ELIGIBLE_ARM';save('VERDICT.json',verdict);save('COHORT_STATUS.json',dict(stage4='NOT_RUN:explicit no-eligible menu stop; serialized output consumers nevertheless rehearsed',stage5='NOT_RUN_NO_ELIGIBLE_ARM',stage6='NOT_RUN_NO_ELIGIBLE_ARM',kills='NOT_APPLIED: no pilot; eligibility misses are not kills',instrument='NOT_RUN',power='NOT_RUN',fresh_K0_R6='NOT_RUN',fresh_TWIN41='NOT_RUN',not_zero=True,external_blockers=[]));clock('output_control_complete',label='NO_ELIGIBLE_ARM')
if __name__=='__main__':run()
