from common804 import *
from fixtures804 import scaling
checkpoint('stage2_freeze_before')
controls=read(D/'CONTROLS.json')
assert controls['fixture_count']==14 and controls['rejected']==19
assert controls['masked_bounds_tested'] and controls['setup_failures']==0
assert controls['serialized_finalizer_states']==256
assert len(controls['supplied_matched_native'])==8
assert not (D/'DOMAIN_FREEZE.json').exists(),'never replace a freeze'
out=G/'frozen_inputs';out.mkdir(exist_ok=False);items=[]
for k in (1,2,4,8,16,32):
    for s in (0,3):
        case=scaling(k,s);path=out/f'k_{k}_s{s}.input.json';save(path,case)
        # Geometry only; no observer/graph/metric is run during domain freeze.
        items.append(dict(k=k,s=s,L=24,input_pin=digest(path),case_sha256=sha(case)))
names=('common804.py','verifier804.py','reference804.py','fixtures804.py','bounds804.py',
       'chain804.py','controls804.py','stage804.py','freeze804.py','watch804.cpp','SPECIFICATION.md')
save(D/'DOMAIN_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    code_pins=[digest(D/name) for name in names],native_pins=[pin for pin,old in locate_native()],
    scaling=items,pilot_k=[1,2],main_k=[1,2,4,8,16,32],settings=[[24,0],[24,3]],
    controls_sha256=digest(D/'CONTROLS.json')['sha256'],
    cap_inclusive_cpu_seconds=600,forecast_margin=2,delivery_reserve_seconds=1800,
    main_certificates=28,native_certificates=16,scaling_certificates=12,
    decision_precedence=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED/INCOMPLETE',
      'INSTRUMENT_WEAK/PILOT_TOO_SLOW','VALIDATOR_BOUND_COMPLETE','CERTIFICATE_LIMIT','THEORY_PARTIAL'],
    forbidden=['source census','natural sources','cipher/key cohorts','Eye fit','new families after pilot'],
    complete_claim='full known-byte graph by exhaustive diagonal scan, independently window-validated; missing provenance stays incomplete',
    subset_claim='LOWER_R_LARGEST_ONLY; no completeness or upper/exact claim'))
checkpoint('stage2_freeze_after')
