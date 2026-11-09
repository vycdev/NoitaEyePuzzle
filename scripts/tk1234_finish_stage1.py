"""Serial stage1 closeout/checkpoint, after every solver child has returned."""
from tk1234_report import *
from tk1234_ledger import update
def main():
    clock('stage1_closeout',True);assert (R/'STAGE1_PANELS1234.json').exists()
    events=[json.loads(s) for s in (R/'CHILDREN1234.jsonl').read_text().splitlines()];active=collections.Counter()
    for e in events:active[e['tag'],e['pid']]+=1 if e['action']=='launch' else -1
    assert not any(active.values()),active
    dump('CORRECTIONS1234',dict(utc=utc(),rows=[dict(tag='native_oracle3',initial='CAPPED/MISSING_OUTPUT',correct='ERROR: native progress reporter segfaulted before action rows existed',scope='An engineering fault control, not a capped puzzle search or exclusion; retained original bytes. Corrected30-case native panels and all full-size faults pass.'),dict(tag='cpsat_v1_oracle3',initial='UNSAT without complete flag',correct='Engineering receipt-schema error; corrected full30-case CP-SAT oracle passes. Original receipt preserved.')],cache='Five own explicit py_compilefiles moved to task-local ignored cache; no pre-existing cache removed.',resource='Two numerical solver workers throughout; one short metadata map build/test overlapped them, qualifying the broader helper-process limit. All subsequent CPU helper checks serialized or use a free numerical slot.'))
    dump('STAGE1_1234',dict(utc=utc(),elapsed=clock('stage1_done'),status='BUILD_COMPLETE_UNKNOWN_ACTION_RECOVERY_UNPOWERED',whole_text_actions_control=read(R/'PANEL_native2_1a.json')['solved'],main_panels={n:read(R/('PANEL_'+n+'.json'))['solved'] for n in ('native_action_only_1a','native_name_only_1b','native_known_name_1b','native_known_only_1c')},all_tracked_solver_children_reaped=True,stage3_power=False,Eye_reads=0,Eye_fits=0,gates=0))
    report('stage1_complete');update('stage1_complete');checkpoint('stage1 full-size panels faults nulls and solver wall',True)
if __name__=='__main__':main()
