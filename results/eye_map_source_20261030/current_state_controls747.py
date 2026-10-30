from common747 import *
from analysis747 import seal_state,state,coherent
from controls747 import fixtures,consumers,fixture_rows
from power747 import plan
import shutil
clock('current_state_controls_before')
shutil.move(str(G/'serialized_fixtures'),str(G/'serialized_fixtures_pre_logic_repair'))
shutil.copyfile(P/'FINALIZER_REHEARSAL.json',G/'FINALIZER_REHEARSAL_pre_logic_repair.json')
seal_state();fixtures();rows=list(stream(G/'controls/rows.jsonl'));consumers(rows);coherent(rows,load(G/'controls/expected.json'))
out={}
for name,counts,expect in [('zero',dict(K0=0,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0),'NEITHER_REACHES'),('K0',dict(K0=16,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0),'K0_FAVOURED')]:
 z=plan(fixture_rows(counts,128),1024,512);assert z['couplings']['independent'][expect]['exact95'][0]>.8;out[name]=dict(expected=expect,reach=z['reachable'],power=z['couplings']['independent'][expect])
save('CURRENT_CONTROL_STATE_AUDIT.json',dict(status='PASS',sealed_production_state=state(),repairs=load(P/'REPAIRS.json'),all11_labels_rehearsed=True,faulty_consumers_rehearsed=True,whole_power_rehearsal=out,measurements_unchanged=pin(G/'controls/rows.jsonl')))
clock('current_state_controls_checkpoint')
