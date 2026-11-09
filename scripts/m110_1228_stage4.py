"""Conditional decoder stage: never promotes failed admission into recovery."""
from m110_1228_common import *
def main():
    setup();start=clock('stage4_start');pushed('EYE_CONTRAST1228')
    retained=read(R/'EYE_CONTRAST1228.json')['retained']
    if not retained:
        dump('PILOTS_GATES_EYE1228',dict(utc=utc(),retained=[],pilot_calls=0,pilot_seconds=0,owner_gate_calls=0,owner_gate_seconds=0,
            Eye_R_calls=0,Eye_R_seconds=0,reason='No design passed both synthetic admission and retention. Conditional recovery stage is empty, not implementation-blocked.',
            exact_encoding=pin(ROOT/'scripts/m110_1228_solver.py'),controls=pin(ROOT/'scripts/m110_1228_controls.py'),
            budget_rule='If a later mini-round passes admission, controls precede a pushed900sEN/FI/nullpilot freeze. Gate and Eye time are priced before launch; any unfit request remains an unsubmitted draft.'))
    else:
        raise RuntimeError('RETAINED_DESIGNS_REQUIRE_CONTROLS_AND_PROSPECTIVE_PILOT_FREEZE')
    dump('STAGE4_1228',dict(utc=utc(),seconds=clock('stage4_complete')-start,retained=retained))
    checkpoint('stage4 conditional decoder pilot gate and Eye disposition')
if __name__=='__main__':main()
