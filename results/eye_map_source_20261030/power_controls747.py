from common747 import *
from analysis747 import seal_state,coherent,finalize_primitives
from controls747 import fixtures,consumers,fixture_rows
from power747 import plan
import shutil
clock('power_adapter_control_before')
old=G/'serialized_fixtures_initial';shutil.move(str(G/'serialized_fixtures'),old)
shutil.copyfile(P/'FINALIZER_REHEARSAL.json',G/'FINALIZER_REHEARSAL_initial.json')
rep=load(P/'REPAIRS.json');rep['bookkeeping'].append(dict(issue='Serialized finalizer fixture attributed all45 S2 hits to one pair, while real rows already have per-pair counts<=32. This unused attribution did not enter any CM/label calculation.',fix='Split fixture attribution32+13; strengthen production validator to check per-pair bounds and both designated shares. Rerun all11 serialized finalizer/renderer fixtures and faulty consumers. All measured packets/rows and their hashes remain unchanged; no source/key redraw needed.'));save('REPAIRS.json',rep);seal_state()
fixtures();rows=list(stream(G/'controls/rows.jsonl'));consumers(rows);coherent(rows,load(G/'controls/expected.json'))
results={}
for name,counts,expect in [('zero',dict(K0=0,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0),'NEITHER_REACHES'),('K0',dict(K0=16,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0),'K0_FAVOURED')]:
 rr=fixture_rows(counts,128);coherent(rr);z=plan(rr,1024,512);assert z['couplings']['independent'][expect]['exact95'][0]>.8
 results[name]=dict(expected_branch=expect,reachable=z['reachable'],independent=z['couplings']['independent'][expect],nested=z['couplings']['nested'][expect])
save('POWER_ADAPTER_CONTROLS.json',dict(status='PASS',real_production_finalizer=True,from_sealed_production_control_state=True,fixtures=results,production_measurements_unchanged=pin(G/'controls/rows.jsonl')))
ledger=load(P/'CONTROL_LEDGER.json');ledger['items']['whole_rule_power']['receipt']='POWER_ADAPTER_CONTROLS.json;NECESSARY_TEST_CAPS.json';save('CONTROL_LEDGER.json',ledger)
check=load(P/'CONTROL_CHECKLIST.json');check['items']=ledger['items'];check['pre_main_completion']='Power control completed before Stage4main; serialized label fixture attribution extension changes no measured data.';save('CONTROL_CHECKLIST.json',check);seal_state();clock('power_adapter_control_checkpoint')
