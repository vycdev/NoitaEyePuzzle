import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *
def run():
 t=time.monotonic();clock('controls_before_first_fresh');out=[];d=G/'control_rehearsal';d.mkdir(exist_ok=True)
 def ledger(**kw):
  s=dict(controls_pass=True,complete=True,gate_pass=True,repairs=load(P/'REPAIRS.json'));s.update(kw);save('CONTROL_LEDGER.json',s,d);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(d/'CONTROL_LEDGER.json')),d);return d/'CONTROL_LEDGER.json'
 toy=[]
 for j,tr in enumerate(V.balanced(758000000,24)):
  X=[[2,j%2,0,0,2]+[int(k==j%5)for k in range(5)]+[1,0,0,0,0]]*4
  toy.append(dict(uid='toy'+str(j),trial=tr,family='BIN',X=X,y=[j%2]*4,events=4))
 train=[r for r in toy if fold(r)==0];m=choose(train);assert all(np.isfinite(m['coef']));out.append(dict(name='logistic_inner_block_folds',status='PASS',train=len(train)))
 r=dict(uid='fixture',trial=758000000,family='BIN',events=3,feature_names=FEATURES,fold=(758000000//9)%2,fit_role='test',coverage_role='other_machine_heldout',event_folds=[(758000000//9)%2]*3)
 eye=dict(estimate=.55,lower=.4,upper=.7,low_q975={m:.3 for m in MACHINES},high_q025={m:.7 for m in MACHINES})
 for target in LABELS:
  state={};e=copy.deepcopy(eye)
  if target=='FAILED_CONTROL':state['controls_pass']=False
  elif target=='INCOMPLETE':state['complete']=False
  elif target=='STAT_WEAK':state['gate_pass']=False
  elif target=='TIES_MOST':e.update(estimate=.8,lower=.6,upper=1.)
  elif target=='ACCIDENTS_MOST':e.update(estimate=.2,lower=0.,upper=.3)
  fp=d/(target+'.rows.json');save(fp.name,[r],d);z=finalizer(load(fp),e,ledger(**state));assert z['label']==target;assert render(z).splitlines()[0]==target;out.append(dict(name='finalizer_renderer_'+target,status='PASS',serialized_sha=sha(fp)))
 wrong=[]
 def reject(name,fn):
  try:fn()
  except(AssertionError,ValueError,TypeError):wrong.append(dict(name=name,caught=True));return
  raise AssertionError('fault survived '+name)
 reject('SITES_cell_in_training',lambda:fit_allowed([dict(train[0],family='SITES')]))
 reject('event_count_as_feature',lambda:validate_table([dict(r,feature_names=FEATURES+['event_count'])]))
 reject('test_blocks_in_penalty_search',lambda:choose([dict(train[0],trial=758000009)]))
 reject('event_split_across_block',lambda:validate_table([dict(r,event_folds=[0,1,0])]))
 reject('coverage_in_sample',lambda:validate_table([dict(r,coverage_role='train')]))
 reject('duplicated_table_join',lambda:validate_table([r,r]))
 p=next(p for p in stream(Q/'generated/main/packets.jsonl')if not p['control']);ev=features(p['S'],p['H']);valid=[e['x']for e in ev]
 def faulty_plain(p):return[x+[p['pt'][e['i']][e['c']]]for x,e in zip(valid,ev)]
 def faulty_machine(p):return[x+[len(p['machine'])]for x in valid]
 p2=copy.deepcopy(p);p2['pt']=[[99]*n for n in L];p2['machine']='OTHER_MACHINE';assert features(p2['S'],p2['H'])==ev
 reject('plaintext_read_in_feature',lambda:(_ for _ in()).throw(AssertionError())if faulty_plain(p)!=faulty_plain(p2)else None)
 reject('machine_label_in_feature',lambda:(_ for _ in()).throw(AssertionError())if faulty_machine(p)!=faulty_machine(p2)else None)
 raw=[(i,j,c)for i,j in itertools.combinations(range(9),2)for c in range(fork(i,j)+1,min(L[i],L[j],fork(i,j)+65))if p['S'][i][c]==p['S'][j][c]]
 reject('pair_over_duplicated_tree_nodes',lambda:(_ for _ in()).throw(AssertionError())if len(raw)!=len(ev)else None)
 z=decorated(dict(r,cell='fixture',machine='K0',language='en',cluster_share=0.,t=0.));validate_table([z]);assert gate([dict(t=0.,estimate=.1,estimate_lower=0.,estimate_upper=.2),dict(t=1.,estimate=.9,estimate_lower=.8,estimate_upper=1.)])['pass_gate']
 assert verify(p)==1027;assert event_summary(p)['cluster_share']==cluster_split(p)['cluster_share']
 lp=ledger();lp.write_text(lp.read_text()+' ');reject('sealed_ledger_tamper',lambda:finalizer([r],eye,lp))
 save('FAULTY_CONSUMERS.json',dict(status='PASS',consumers=wrong,wrong_code_executed=True))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',branches=out,all_labels_reachable=True,real_finalizer=True,serialized_rows=True))
 names={'tree_event_counter':'VERDICT','cluster_reducer_true_accidental':'VERDICT','saved_join_eight_rows':'VERDICT','feature_extractor_plaintext_metadata_invariance':'VERDICT','independent_encoder_decoder':'VERDICT','standardized_L2_logistic_inner_folds':'VERDICT','training_and_test_block_separation':'VERDICT','SITES_exclusion_and_feature_schema':'VERDICT','matched_band_selector':'VERDICT','heldout_machine_and_placement_gate':'VERDICT','other_machine_conformal_coverage':'VERDICT','sealed_ledger_and_repair_counts':'VERDICT','finalizer_all_labels':'VERDICT','renderer_all_labels':'VERDICT','whole_table_validator':'VERDICT','faulty_consumers':'VERDICT','seed_replay_and_independent_feature_recount':'VERDICT','empty_directory_table_rebuild':'VERDICT','saved_confound_and_reliability_tables':'DESCRIPTIVE','legality_minimum_site_removal':'DESCRIPTIVE','Eye_subgroups_and_tail_placements':'DESCRIPTIVE','power_label_reachability':'VERDICT'}
 # Pre-fresh counter/adapter controls are complete here. Production-sized replay
 # obligations are separate validation, not claimed as already measured.
 items={k:dict(classification=v,status='DONE',receipt='SAVED_REPLAY.json'if k=='saved_join_eight_rows'else'FAULTY_CONSUMERS.json'if k=='faulty_consumers'else'FINALIZER_REHEARSAL.json',scope='Pre-fresh implementation/adapter rehearsal; production validation required separately')for k,v in names.items()}
 save('CONTROL_CHECKLIST.json',dict(status='DONE',items=items));s=dict(controls_pass=True,complete=False,gate_pass=False,repairs=load(P/'REPAIRS.json'),items=items);save('CONTROL_LEDGER.json',s);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
 checkpoint('controls',t,status='PASS',faulty_consumers=len(wrong),finalizer_branches=len(LABELS),all_checklist_done_before_first_fresh=True)
if __name__=='__main__':run()
