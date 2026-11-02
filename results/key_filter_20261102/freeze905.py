"""Freeze after synthetic controls/pilot/main, before sole actual-input read."""
from run905 import D,ROOT,G,read,write,sha,clock,PY
def freeze():
 clock('stage4_before')
 controls=read(D/'CONTROLS.json');pilot=read(D/'PILOT.json');main=read(D/'MAIN.json')
 assert controls['passed'] and all(v['survived']==64 for v in controls['full_size'].values())
 assert all(v!='INCOMPLETE' for v in main['machine_labels'].values())
 files=['FILTER.md','counter905.py','count905.cpp','run905.py','eye905.py','NULL_RULE.md','REPRODUCE.md','CONTROLS.json','PILOT.json','MAIN.json','INPUT_PINS.json','PLAN_PINS.json','generated/count905.dylib']
 pins={str((D/f).relative_to(ROOT)):sha(D/f)for f in files}
 # Encoder, decoder, public books and original synthetic plans are read-only.
 deps=read(D/'INPUT_PINS.json');plans=read(D/'PLAN_PINS.json')
 out=dict(synthetic_stages_passed=True,pins=pins,dependency_pins=deps,plan_pins=plans,exclusion_reachable=pilot['exclusion_reachable'],labels=main['machine_labels'],actual_input='data/derived/messages.json ONLY; one read after this freeze is committed',framing='fixed c0-excluded common reset, named9 bodies',counter_scope='prefix-filter necessary relaxation; positive is not a full action-key witness',stage5_invocations='once per machine/alphabet; W_N1 report-only',command=PY+' -B results/key_filter_20261102/eye905.py',clock=clock('stage4_freeze_complete'))
 write(D/'FREEZE.json',out)
if __name__=='__main__':freeze()
