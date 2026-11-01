from common813 import *
from schema812 import validate
entry('seal');checkpoint('theorem_domain_controls_seal_start',clock_checked=True)
assert not (D/'PILOT.json').exists() and not (D/'RESULT.json').exists()
ps=packets()
for name,p in ps.items():
    if name!='INVALID':validate(p)
assert len(load('CONTROLS_PLAN.json'))==24 and len(load('FIXTURES.json'))==17
names=sorted([p.name for p in D.glob('*.py')]+['PROTOCOL.md','PACKETS.json','DOMAIN.json','FIXTURES.json','MICRO_DOMAIN.json','CONTROLS_PLAN.json','INPUT_PINS.json'])
pins={name:{'sha256':sha((D/name).read_bytes()),'bytes':(D/name).stat().st_size} for name in names}
save('SEAL.json',{'version':'PAN813-v1','utc':utc(),'before_rehearsal_and_pilot':True,'prior_numerical_outcomes':False,
  'pins':pins,'domain_total':load('DOMAIN.json')['total_assignments'],'controls':24,'fixtures':17,
  'prepilot_repairs':load('ATTEMPTS.json')['prepilot_repairs']})
checkpoint('theorem_domain_controls_seal_complete',files=len(pins));print('Sealed full domain, theorem, controls and independent rebuild before outcomes',flush=True)
