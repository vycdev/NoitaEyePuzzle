print('CAUSAL_CONTROL761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('causal_precohort_fix_before')
old=load(P/'BRANCH_LEGALITY_FIXTURE.json');save('BRANCH_LEGALITY_FIXTURE_initial.json',old,G)
rep=load(P/'REPAIRS.json');rep['wrong_value_logic'].append(dict(stage='pre_first_cohort',reason='Prototype table selection used body ID directly. Corrected to causal routing by the already decoded letters at clocks2 and5, with route names stored as synthetic framing in the key. No fresh cohort or verdict measurement existed; original fixture archived, new fixture seed761009011. The table clocks and scientific hypothesis are unchanged.'));save('REPAIRS.json',rep)
with Machine()as M:
 q=M.call(dict(mode='fixture',trial=761009011,A=27));k=q['key']
 for i,(pt,z)in enumerate(zip(q['pt'],q['encoded'])):
  assert physical_branch(k,pt,i)==z['out']and physical_branch(k,z['out'],i,True)==pt
  assert all(x!=y for x,y in zip(z['out'],z['out'][1:]))
 assert any(a['out']!=b['out']for a,b in zip(q['encoded'],q['wrong']))
 for i,j in itertools.combinations(range(9),2):assert q['encoded'][i]['out'][:fork(i,j)]==q['encoded'][j]['out'][:fork(i,j)]
 save('BRANCH_LEGALITY_FIXTURE.json',dict(status='PASS',fixture_seed=761009011,tables=5,read_bank_common=True,independently_drawn_tables=True,causal_decoded_prefix_route=True,source_dependent_framing='Key records distinct synthetic fork letters; decoder chooses only after decoding current letter, never body identity or future input. Unused routes default table2. No Eye key fit.',wrong_clock_caught=True,table_schedule=[z['trace'][:7]for z in q['encoded']],key_sha256=objsha(k),coordinate_law=old['coordinate_law']))
seal_ledger();ready=load(P/'CONTROL_READY_SEAL.json');ready.update(causal_control_sha256=sha(P/'BRANCH_LEGALITY_FIXTURE.json'),repair_sha256=sha(P/'REPAIRS.json'),ready_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save('CONTROL_READY_SEAL.json',ready)
clock('causal_precohort_fix_checkpoint')
