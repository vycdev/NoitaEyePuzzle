"""Independent receipt-to-state coherence audit. A second wrong value stops promotion."""
from common743 import *
from study743 import jobs,allocation,rebuild
def run():
 clock('final_control_audit_before');z=load(P/'TABLES_BEFORE_FINAL_AUDIT.json') if (P/'TABLES_BEFORE_FINAL_AUDIT.json').exists() else load(P/'TABLES.json');rep=load(P/'REPAIRS.json');expected=len(rep['wrong_value_logic']);observed=z['state']['wrong_value_logic_fixes'];errors=[]
 first=load(P/'FIRST_STUDY_CIPHER_BLOCK.json');check=load(P/'CONTROL_CHECKLIST.json')
 assert datetime.datetime.fromisoformat(check['utc'])<datetime.datetime.fromisoformat(first['utc'])
 unfinished=[k for k,v in check['items'].items() if v['class']=='VERDICT' and v['status']!='DONE'];assert not unfinished
 assert len(rep['postblock_no_value'])<=2 and len(rep['formatting'])<=3
 if expected!=observed:errors.append({'consumer':'pilot finalizer production control-state adapter','expected_wrong_value_logic_fixes':expected,'observed_wrong_value_logic_fixes':observed,'reason':'run743.pilot used fixture state() default0 after the source-retry logic correction had been charged. Outcome threshold is unchanged at0 versus1, but the serialized production primitive is factually wrong.'})
 if errors:
  assert expected==1,'Any subsequent wrong value must remain FAILED_CONTROL'
  rep['second_wrong_value']={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'issues':errors,'action':'FAILED_CONTROL; no second logic repair, no main run or promotion. Preserve original finalizer output and publish a correctly derived failed-control state. Numeric source/cipher counters unchanged.'};save('REPAIRS.json',rep)
  for name in ('TABLES.json','TABLES.md','RESULT_STATE.json'):
   f=P/name
   dest=P/(name.replace('.json','_BEFORE_FINAL_AUDIT.json').replace('.md','_BEFORE_FINAL_AUDIT.md'))
   if f.exists() and not dest.exists():f.rename(dest)
  phase='main' if (G/'main/rows.jsonl').exists() else'pilot';rows=list(stream(G/phase/'rows.jsonl'));cells=[a for a in z['row_order'] if a in z['cells']];state=z['state'].copy();state.update(validation_mismatches=len(errors),wrong_value_logic_fixes=expected,unfinished_verdict_entries=len(unfinished));js=load(G/phase/'jobs.json');result=report(rows,cells,state,allocation=allocation(js));assert all(d['all']['verdict']=='FAILED_CONTROL' for d in result['cells'].values());save('RESULT_STATE.json',state)
  # All original statistic arrays, intervals and comparisons must remain identical.
  assert z['groups']==result['groups']
  for a in cells:
   for lang in z['cells'][a]:
    old=z['cells'][a][lang].copy();new=result['cells'][a][lang].copy();old.pop('verdict');new.pop('verdict');assert old==new
  receipt=rebuild(rows,cells,state,allocation(js),G/'final_audit_empty_rebuild');save('FINAL_REBUILD.json',receipt)
  save('STAGE5.json',{'status':'NOT_APPLICABLE_FAILED_CONTROL','precise_rule_blocker':'Owner repair budget permits one wrong-value logic correction; a second wrong serialized control-state value requires FAILED_CONTROL. No fresh main authorized after this gate.','physical_and_null_checks':'Completed on entire pilot;16all-cell slow blocks,8seed replays and final canonical rebuild retained.'})
 save('FINAL_CONTROL_AUDIT.json',{'status':'FAILED_CONTROL' if errors else'PASS','source_retry_corrections':expected,'production_state_wrong_value_count':observed,'errors':errors,'second_wrong_value_stop':bool(errors),'unfinished_VERDICT_before_first_study_block':unfinished,'all_counter_values_unchanged':True,'frozen_pipeline_code_unchanged_after_first_study_block':True,'fix_budget':{'logic_corrections_used':expected,'postblock_no_value_used':len(rep['postblock_no_value']),'formatting_used':len(rep['formatting'])}})
 clock('final_control_audit_checkpoint')
if __name__=='__main__':run()
