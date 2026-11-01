print('800_NATIVE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common800 import *
import symbolic800 as S
import consumer800 as C
from validator800 import native_trivial_check
entry('native');require_controls();assert read(D/'FINITE.json')['complete']
freeze=read(D/'NATIVE_FREEZE.json');start_cpu=time.process_time()
S.OPS.update(nodes=0,abstract_words=0);C.STATS.update(comparisons=0,intersections=0)
q=S.tree(32,freeze['fixture'],maxdepth=freeze['maxdepth'],native=True)
assert S.OPS['nodes']<=freeze['node_cap'] and S.OPS['abstract_words']<=freeze['abstract_word_cap']
folder=G/'native';folder.mkdir()
write(folder/'certificate.json',q);q=C.parse((folder/'certificate.json').read_text())
lengths=[n['hi']-n['lo'] for root in q['roots'] for n in S.leaves(root)]
assert min(lengths)>1
result=C.compose(q,100000);text=C.render('native_fixture',result,'FINITE_ONLY')
write(folder/'result.json',result);(folder/'report.md').write_text(text);C.parse_rendered(text)
verified=native_trivial_check(q,result,text)
# This is a checkable obstruction for THIS abstract domain at frozen depth7,
# not a lower bound on the difficulty of the real acceptance problem.
B=2**32;L=2**29;k=125988319;length=min(lengths)
assert (length-1)*k>=L and 0x6D2B79F5>7
W=q['frame']['WF']+q['frame']['WN'];R=q['frame']['read']
assert set(R)<=set(W) and set(W)-set(R)
# Every legal pair is possible in the full-word abstract hull; an untouched
# pair leaves each target fixed, and a touching pair reaches every W site.
for target in R:
    endpoints={y if target==x else x if target==y else target for x in W for y in W if x!=y}
    assert endpoints==set(W) and endpoints&set(R) and endpoints-set(R)
cpu=time.process_time()-start_cpu
assert cpu<freeze['query_inclusive_cpu_cap_s'] and cpu<freeze['total_native_cpu_cap_s']
obstruction=dict(scope='frozen phase-hull interval abstraction, not native acceptance',phase_multiplier=k,minimum_leaf_length=length,minimum_modular_span=(length-1)*k,phase_modulus=L,span_at_least_modulus=True,first_addition_hull='all32-bit words',word_hull='all32-bit words',tracked_endpoint_hull=W,all_nodes_unknown=True)
write(D/'ABSTRACTION_OBSTRUCTION.json',obstruction)
write(D/'NATIVE.json',dict(status='NATIVE_UNRESOLVED',seeded_overall='PARTIAL',native_fixture='single predeclared source-free supplied fixture',legal_word_support='positive for both letters; not a degenerate zero/full control',uniform_state_one_proposal_bounds=[[0,1],[0,1]],uniform_state_joint_cap_bounds=[0,1],trial_hash_prior_bounds='UNSPECIFIED_PRIOR_NOT_INFERRED',phase_coverage=sum(lengths),resolved_phase_states=0,unknown_phase_states=B,certificate_leaves=len(lengths),abstract_operations=dict(S.OPS),consumer_operations=dict(C.STATS),queries=1,cpu_s=cpu,state_samples=0,seed_trials=0,state_sweep=False,validator=verified,obstruction=obstruction,certificate_sha256=sha(folder/'certificate.json'),result_sha256=sha(folder/'result.json')))
checkpoint('native_complete',status='NATIVE_UNRESOLVED',cpu_s=cpu,abstract_nodes=S.OPS['nodes'],state_samples=0,certified_bounds=[0,1])
