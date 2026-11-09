"""Full-size synthetic known-text ladder and explicitly stronger/weaker probes."""
from tk1234_controls import *
def run():
    clock('stage1_four_plant_panels',True)
    dump('PANEL_PLAN1234',dict(utc=utc(),cap=120,workers=2,source=pin(R/'SOURCES1234.json'),engine=pin(ROOT/'scripts/tk1234_native.cpp'),projection=pin(ROOT/'scripts/tk1234_support.inc'),phases=['actions_only_hidden_text','naming_only_hidden_text','full_text_naming_supplied','full_text_only'],status_rule='At least3of4independently re-encrypted complete keys and exact named plaintext. Known-text/action control already4/4. Later rungs after a failed earlier rung are diagnostic, never promoted as passed ladder rungs.',scope='The main known-plaintext ladder supplies text in1a/1b. Separate actions-only/naming-only cohorts retain the less-informed1231component semantics, so the stronger text+actions control cannot regrade those historical failures.'))
    # Each group uses a fresh reserved seed block and2EN+2FI. Nothing from the
    # separate gate books is generated or read by any solver.
    panel('1a',120,'native_action_only',hidden=True,seed_offset=10000,transport=True)
    panel('1b',120,'native_name_only',hidden=True,seed_offset=20000,transport=True,branch_policy='moved_first')
    panel('1b',120,'native_known_name',seed_offset=30000,transport=True,branch_policy='moved_first')
    panel('1c',120,'native_known_only',seed_offset=40000,transport=True,branch_policy='naming_first')
    nulls('stage1',120)
    dump('STAGE1_PANELS1234',dict(utc=utc(),elapsed=clock('stage1_panels_done'),panels={name:read(R/('PANEL_'+name+'.json')) for name in ('native_action_only_1a','native_name_only_1b','native_known_name_1b','native_known_only_1c')},Eye_calls=0,owner_gates=0))
    print('STAGE1 PANELS COMPLETE',flush=True)
if __name__=='__main__':run()
