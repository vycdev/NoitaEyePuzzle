from common745 import *
from fixtures743 import cohort
from study745 import sourcecheck,resamples,rebuild
import subprocess

def run():
 clock('stage3_final_supplement_before');assert load(P/'CONTROLS.json')['status']=='PASS';assert load(P/'SOURCE_DONOR_AUDIT_REPAIRED.json')['status']=='PASS' and load(P/'PUBLIC_SOURCE_AUDIT.json')['status']=='PASS'
 ledger=load(P/'CONTROL_LEDGER.json');ledger['items']['original_public_donor_coordinates']={'class':'VERDICT','status':'DONE','receipt':'SOURCE_DONOR_AUDIT_REPAIRED.json'};ledger['items']['per_book_tokens_and_order_independence']={'class':'VERDICT','status':'DONE','receipt':'PUBLIC_SOURCE_AUDIT.json'};save('CONTROL_LEDGER.json',ledger);seal_control_state();s=state();assert s['wrong_value_logic_fixes']==len(load(P/'REPAIRS.json')['wrong_value_logic'])
 # Explicit production-ledger binding, with sealed repair and stale-state faults.
 out=G/'state_controls_final';out.mkdir(exist_ok=False);cells=['RECORD_RETURN_2__K0'];rows=[derive(r) for r in cohort(cells,n=16)]
 x=load(P/'CONTROL_LEDGER.json');x['power_lower']=.95;save('fixture.json',x,out);good=state(out/'fixture.json');wrong=dict(good,wrong_value_logic_fixes=0);x['repairs']['wrong_value_logic']=[{'fixture':i} for i in range(3)];save('faulty.json',x,out);bad=state(out/'faulty.json');assert bad['wrong_value_logic_fixes']==3 and wrong['wrong_value_logic_fixes']==0
 assert finalizer(rows,cells,out/'faulty.json')['cells'][cells[0]]['all']['verdict']=='FAILED_CONTROL'
 # Exactly two logic repairs remain permitted; formatting fields are independently budgeted.
 for k,expected in [(2,'CANDIDATE'),(3,'FAILED_CONTROL')]:
  x['repairs']['wrong_value_logic']=[{'fixture':i} for i in range(k)];save('budget.json',x,out);assert finalizer(rows,cells,out/'budget.json')['cells'][cells[0]]['all']['verdict']==expected
 for key,limit in [('formatting',3),('postblock_no_value',2)]:
  x['repairs']['wrong_value_logic']=[];x['repairs'][key]=[{'fixture':i} for i in range(limit+1)];save('budget.json',x,out);assert finalizer(rows,cells,out/'budget.json')['cells'][cells[0]]['all']['verdict']=='FAILED_CONTROL';x['repairs'][key]=[]
 # Instrument and allocation real adapters, both directions and full/shrink/no-fit.
 old=list(stream(ROOT/'results/marathon37_20261030/generated/pilot/rows.jsonl'));assert Prev.instrument(old)['pass'];assert not Prev.instrument(rows)['pass']
 assert Prev.allocate(100,80,100)['n']==2048 and Prev.allocate(101,80,100)['n']==1024 and Prev.allocate(101,81,80)['status']=='TIME_LIMIT'
 # Every source independently checked against its paired inherited protected characters.
 src=list(stream(G/'source_audit_final.jsonl'));base={r['trial']:r for r in src if r['law']=='BASELINE'}
 for r in src:
  sourcecheck(dict(pt=r['pt'],source_provenance=r['provenance'],key={'read':list(range(r['A']))}))
  for i in range(9):assert r['pt'][i][:OPEN[i]+1]==base[r['trial']]['pt'][i][:OPEN[i]+1]
 ids=load(P/'SOURCE_AUDIT.json')['trials'][:8];save('source_regen_jobs.json',[{'trial':t} for t in ids],G)
 with (G/'source_regen.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'source745.cjs'),str(G/'source_regen_jobs.json'),str(G/'source_eight_regenerated_final.jsonl')],check=True,env=env(),stdout=f,stderr=f)
 regenerated=list(stream(G/'source_eight_regenerated_final.jsonl'));assert regenerated==[r for r in src if r['trial'] in ids]
 for r in regenerated:sourcecheck(dict(pt=r['pt'],source_provenance=r['provenance'],key={'read':list(range(r['A']))}))
 # Target numbers read only from committed receipts, never target arrays.
 target=load(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only'];assert (target['positions_constrained'],target['nontrivial_classes'],target['merged_positions'])==(363,111,252);assert target['class_size_histogram']=={'2':41,'3':17,'4':35,'5':18}
 gaps=load(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'];assert [gaps[str(i)] for i in range(2,13)]==C.EYE
 report(rows,cells,allocation=dict(trials=list(range(16)),null_trials=list(range(16))));resamples(rows,cells);rb=rebuild(rows,cells,dict(trials=list(range(16)),null_trials=list(range(16))),G/'sealed_state_empty_rebuild_final')
 save('CONTROL_SUPPLEMENT.json',dict(status='PASS',production_state=s,sealed_ledger=pin(P/'CONTROL_LEDGER.json'),state_seal=pin(P/'CONTROL_STATE_SEAL.json'),repair_budget_boundaries='two logic, two postblock no-value, three formatting; every exceedance reaches FAILED_CONTROL',faulty_default_consumer_caught=True,instrument_pass_and_fail=True,allocation_full_shrink_stop=True,all_sources_protected_and_independent_rechecked=len(src),seed_regenerated_source_blocks=ids,full_sources_equal=len(regenerated),targets_from_committed_receipts_only=True,empty_rebuild=rb))
 checklist=load(P/'CONTROL_CHECKLIST.json');checklist['items']=ledger['items'];checklist['supplement']='CONTROL_SUPPLEMENT.json';save('CONTROL_CHECKLIST.json',checklist);clock('stage3_final_checkpoint')
if __name__=='__main__':run()
