import faulthandler;faulthandler.dump_traceback_later(30,repeat=False)
print("clarify entry",flush=True)

import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
assert not(P/'PRE_FRESH_SEAL.json').exists()
s=load(P/'PROTOCOL.json');s.update(placement_gate='Leave each BIN, SHIFT, PERMUTED and natural PROSE family out of training. Test its heldout blocks together with heldout R0/strictR0 low-t controls, evaluated separately per machine; a missing low/high contrast is a failure. No placement-supplied SITES cells enter the model.',gate_aggregation='All three machine gates and all estimable placement gates required; any missing requested contrast is STAT_WEAK, including sparse FRAME controls.',point_estimate='Mean of the three leave-machine-out event probabilities; use the widest union interval over all machine/placement heldout fits.',model_panel='First128 EN and128 FI per saved nonSITES cell, all if smaller, plus every fresh block. Training and evaluation restricted to prespecified per-machine count bands; split all cells of a trial together. Descriptive saved census uses all permitted rows.',feature_closure='Each event added alone to its own detected map plus opening equalities; flags count newly implied gap<=2 equalities/triples relative to that baseline.',conformal_subgroups='Reuse whole-block residual bounds for bins and named pair groups; not a claim of subgroup coverage.',before_first_fresh='All adapter, wrong-consumer, finalizer and independent16 saved feature controls complete. Fresh16 feature/8 seed/full re-encryption validation remains a measured production obligation.')
save('PROTOCOL.json',s)
s=load(P/'CONTROL_CHECKLIST.json');s['items']['seed_replay_and_independent_feature_recount']['receipt']='PRE_FRESH_INDEPENDENT.json';save('CONTROL_CHECKLIST.json',s)
s=load(P/'CONTROL_LEDGER.json');s['items']=load(P/'CONTROL_CHECKLIST.json')['items'];s['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',s);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
