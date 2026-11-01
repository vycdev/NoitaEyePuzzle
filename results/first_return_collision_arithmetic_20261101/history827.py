print('ENTRY827_HISTORY',flush=True)
import faulthandler
faulthandler.enable()
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runtime827 as R
import json

R.checkpoint('history','before')
comparison=json.loads((R.HERE/'REBUILD_COMPARISON.json').read_text())
assert all(comparison['exact_byte_matches'].values())
# Names traced only after seals through825 REGENERATE.md -> history825.py.
H=R.ROOT/'results/first_return_alphabet_capacity_20261101'
T=R.ROOT/'results/first_return_capacity_redteam_20261101'
native=json.loads((R.GEN/'primary/OBJECT.json').read_bytes())['cells'][-1]
projected=dict(N=83,p=101,maps=native['maps'],pairs=[])
for b,d,w in native['pairs']:
    projected['pairs'].append([b,d,w[0][0] if w else -1,w[0][1] if w else -1])
old_graph=(H/'GRAPH.json').read_bytes()
old_summary=json.loads((T/'SUMMARY.json').read_bytes())
old_comparison=json.loads((T/'HISTORICAL_COMPARISON.json').read_bytes())
edges=sum(bool(row[2]) for row in native['pairs'])
checks=dict(
    complete_historical_graph_semantics=json.loads(old_graph)==projected,
    complete_historical_graph_bytes=old_graph==R.encoded(projected),
    summary_fields=all(old_summary[k]==v for k,v in dict(
        p=101,n=83,map_values=8300,pairs=4950,pair_state_comparisons=410850,
        edges=edges,absent_pairs=4950-edges,lower=42,upper=52,exact_alpha='UNKNOWN',
        eye_access=False,readable_eye_text=False).items()),
    prior_diagnostic_repair_retained=old_summary['failed_pre_pilot_attempts']==1,
    prior_comparison_adapter_failure_retained=old_summary['retained_comparison_adapter_failures']==1,
    prior_original_capped_search_retained=old_comparison['original_search']==dict(lower=42,upper=53,capped=True,nodes=19809),
    prior_graph_pin=R.pin(H/'GRAPH.json')==old_comparison['inputs']['GRAPH.json'])
paths=[T/'REGENERATE.md',T/'history825.py',T/'SUMMARY.json',T/'HISTORICAL_COMPARISON.json',H/'GRAPH.json']
result=dict(utc=R.utc(),checks=checks,inputs={str(p.relative_to(R.ROOT)):R.pin(p) for p in paths},
            historical_access_after_independent_seals=True,ignored_bulk_opened=False,
            production_science_changed=False,graph_bytes=len(old_graph),
            status='HISTORICAL_COMPARISON_COMPLETE' if all(checks.values()) else 'HISTORICAL_DISCREPANCY_STOP')
R.write(R.HERE/'HISTORICAL_COMPARISON.json',result)
assert all(checks.values()), 'historical comparison discrepancy; do not repair science'
R.checkpoint('history','after')
