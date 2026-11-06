"""Resume Stage1 after the recorded push/rebase interruption, without redraw."""
import sys
sys.dont_write_bytecode = True
from dr1128_controls import *
def main():
    clock('stage1_retry_resume')
    assert read(R/'SPEED_LEVER1128.json')['status']=='DISCLOSED_BEFORE_RETRY'
    assert read(R/'LEVER_CONTROLS1128.json')['status']=='PASS'
    assert not (R/'PINNED_CORE_LEVER1128.json').exists(),'SINGLE_RETRY_ONLY'
    repair=read(R/'BUILD_REPAIR1128.json');repair['events'].append(dict(error='Stage1 disclosure checkpoint push met remote progress and an own stage3 protocol edit prevented rebase.',repair='Committed the own protocol edit, rebased and pushed the disclosure before any retry; resume uses existing cases and results without rerunning or redrawing them.'));write(R/'BUILD_REPAIR1128.json',repair)
    checkpoint('stage1 seal exact retry resume after checkpoint interruption')
    initial=read(R/'PINNED_CORE_CONTROLS1128.json')['rows'];rows=pinned_cores(read(R/'PREMISE_MATCH1128.json'),True)
    status='PASS' if all(r['pass_'] for r in rows) else 'DERIVE2_MASTER_WALL'
    if any(r['cp_status'] not in ['UNSAT','CAPPED','WATCHDOG_CAP'] or r['literal_status']!='UNSAT' for r in rows):status='FAILED_CONTROL'
    builds=[read(G/f'outputs/build_{name}.child.json') for name in ['census','literal','core']]
    write(R/'CONTROLS1128.json',dict(status=status,reduced_instances=12,reduced_rung_comparisons=24,full_supplied_key_cases=4,proven_premise_faults=4,matching_replays=rows,initial_replays=initial,positive_transfer='PASS',builds=builds,no_Eye_packet_import=True))
    clock('stage1_complete',status=status);checkpoint('stage1 corrected replay qualification '+status)
if __name__=='__main__':main()
