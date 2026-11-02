from doors882 import *
from fullcycles882 import activate
activate();checkpoint('final_control_replay_before');faults={}
for q in lines(G/'B_fault_fixtures.jsonl'):
 z=finalizeB([q['packet']],[]);assert z==q['result'];faults[q['fault']]=z['error']
branches=read(G/'B_label_fixtures.json')
for label,q in branches.items():assert decideB(q['primitives'],q['selection'],**q['flags'])==label
ps=list(lines(G/'B_clean_controls.jsonl'));z=finalizeB(ps,[]);assert z['label']=='KERNEL_WITHOUT_LATE'and z['error']is None
write(D/'FINAL_CONTROL_REPLAY.json',dict(passed=True,clean_packets=len(ps),faults=faults,branches={q:q for q in branches},scope='Saved controls replayed with unchanged frozen production finalizer, separate all-nine counter active. Count fixtures are label tests, not new scientific draws.'));checkpoint('final_control_replay_complete',clean_packets=len(ps))
