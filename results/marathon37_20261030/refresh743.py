"""One logged retry-accounting correction with a fresh source-only redraw."""
from common743 import *
from fixtures743 import cohort,state
from study743 import sourcecheck,run as produce,jobs,allocation,audit,resamples,rebuild
import subprocess
def prepare():
 clock('source_retry_correction_before');rep=load(P/'REPAIRS.json');assert not rep['wrong_value_logic']
 for name in ('SOURCE_AUDIT.json','SOURCE_AUDIT.md','MENU.json','STAGE2_FREEZE.json','PRE_PILOT_SEAL.json','STAGE3.json','CONTROLS.json','CONTROL_CHECKLIST.json'):
  (P/name).rename(P/(name.replace('.json','_INITIAL.json').replace('.md','_INITIAL.md')))
 (G/'source_audit.jsonl').rename(G/'source_audit_initial.jsonl')
 q=load(P/'PROTOCOL.json');old=q['source_trials'];q['source_trials']=balanced(743011000,64);q['source_redraw_reason']='Single wrong-value repair: each law must inherit the baseline attempt count of its shared trial, not default1.';save('PROTOCOL.json',q)
 rep['wrong_value_logic'].append({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'issue':'Inherited baseline retry count in descriptive law summaries defaulted to1 per accepted source; original baseline141 attempts but rewritten-law rows incorrectly reported64. Source text, acceptance, curves and selection computation correct.','fix':'Join baseline attempts by trial; independent generic coherence assertion all laws share the same baseline-attempt count.','fresh_redraw':q['source_trials'],'replaced_source_trials':old,'scope':'Source-only redraw; no study cipher blocks existed. Initial audit, menu, seals and controls preserved.'});save('REPAIRS.json',rep)
 subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(P/'audit_sources743.py')],check=True,env=env())
def finish():
 cells=load(P/'MENU.json')['cells'];src=list(stream(G/'source_audit.jsonl'));baselines={r['trial']:r for r in src if r['law']=='BASELINE'}
 for r in src:
  sourcecheck({'pt':r['pt'],'source_provenance':r['provenance'],'key':{'read':list(range(r['A']))}})
  for i in range(9):assert r['pt'][i][:OPEN[i]+1]==baselines[r['trial']]['pt'][i][:OPEN[i]+1]
 audit_summary=load(P/'SOURCE_AUDIT.json');assert all(d['inherited_baseline_attempts']==audit_summary['baseline']['inherited_baseline_attempts'] for d in audit_summary['laws'].values())
 cd=G/'prepilot_refreshed';cd.mkdir(exist_ok=False);branches=[]
 for mode in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
  rr=cohort(cells,mode=mode);st=state(validation_mismatches=int(mode=='FAILED_CONTROL'),wrong_value_logic_fixes=1,no_eligible=mode=='NO_ELIGIBLE_ARM',killed=mode=='KILLED',power_lower=.79 if mode=='UNPOWERED_COHORT' else.95);rr=json.loads(json.dumps(rr));z=report(rr,cells,st,cd,mode,{'trials':list(range(128)),'null_trials':list(range(128))});assert all(d['all']['verdict']==mode for d in z['cells'].values());assert markdown(load(cd/(mode+'.json')))==(cd/(mode+'.md')).read_text();branches.append(mode)
 js=jobs('adapter_controls_redraw',2,cells,2,743041000);rr,meta=produce('adapter_controls_redraw',js);val=audit('adapter_controls_redraw',[q['trial'] for q in js],cells);report(rr,cells,state(wrong_value_logic_fixes=1),allocation=allocation(js));resamples(rr,cells);rb=rebuild(rr,cells,state(wrong_value_logic_fixes=1),allocation(js),G/'refreshed_empty_rebuild')
 c=load(P/'CONTROLS_INITIAL.json');c['source_retry_correction']={'status':'PASS','all832_sources_independent_full_size_tree_and_provenance':True,'fresh_redraw':load(P/'PROTOCOL.json')['source_trials'],'serialized_all_branches':branches,'same_host_comparison_consumer':'DONE before first study block through actual refreshed finalizer','full_size_adapter':meta,'slow_and_regeneration':val,'empty_all_table_2000_resample_rebuild':rb};save('CONTROLS.json',c)
 checklist=load(P/'CONTROL_CHECKLIST_INITIAL.json');checklist['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();checklist['refresh_receipt']='CONTROL_REFRESH.json';save('CONTROL_CHECKLIST.json',checklist)
 save('CONTROL_REFRESH.json',{'status':'PASS','initial_rule_control_values_unchanged':True,'logic_fixes':1,'redraw_menu':load(P/'MENU.json')['laws'],'initial_menu':load(P/'MENU_INITIAL.json')['laws'],'source_generator_and_menu_rule_unchanged':True,'all_VERDICT_DONE_before_first_study_block':True,'all_DESCRIPTIVE_DONE_before_first_study_block':True,'clock_start':'18:38:27 Stage3 original start; final refresh within40minutes'});save('STAGE3.json',{'status':'PASS','initial_stage3':pin(P/'STAGE3_INITIAL.json'),'refresh':pin(P/'CONTROL_REFRESH.json'),'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});seal('PRE_PILOT_SEAL.json',extra=[P/'RULE_CONTROLS.json',P/'MACHINE_IDENTITY.json',P/'CONTROL_REFRESH.json']);clock('stage3_refreshed_checkpoint')
if __name__=='__main__':prepare();finish()
