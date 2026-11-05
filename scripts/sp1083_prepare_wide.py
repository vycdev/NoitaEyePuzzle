"""Prepare/seal synthetic wider-alphabet pilots; no solver or answer review."""
from sp1083_campaign import *
def main():
 clock('stage2_pilot_preparation_before');pushed(R/'WIDE_ALPHABETS_FREEZE1083.json')
 for arm,kind in COMBOS:
  with numerical_slot():cases=prepare(arm,kind,'pilot')
  dest=R/f'{tag(arm,kind)}_pilot_INPUT_SEAL1083.json';write(dest,dict(arm=arm,kind=kind,cohort='pilot',cases=cases));clock('wide_pilot_inputs_ready',arm=arm,kind=kind)
 checkpoint('seal all wider alphabet pilot inputs before solving')
if __name__=='__main__':main()
