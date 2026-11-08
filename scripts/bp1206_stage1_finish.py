"""Serial exact proof closure and parent controls before pilot freeze."""
from bp1206_common import *
from bp1206_supervisor import run
clock('stage1_proof_and_control_close')
for script,cap in [('bp1206_tauaudit.py',180),('bp1206_geometry.py',180),('bp1206_joint_controls.py',240),('bp1206_parent_test.py',180),('bp1206_counter_aliases.py',30)]:
 with(G/f'logs/{script}.log').open('w')as f:m=run([PY,'-B','scripts/'+script],cap,G/f'logs/{script}.resource.json',stdout=f,heartbeat=lambda:print(script,utc(),flush=True))
 assert m['reason']=='EXIT',(script,m,(G/f'logs/{script}.log').read_text());print(script,'PASS',flush=True)
for p in read(R/'PINS1206.json')['pins']:assert pin(ROOT/p['path'])==p,('HISTORICAL_PIN_DRIFT',p['path'])
for n in ['STERN17','BEATTY17','COSTAS19']:assert read(R/f'TAU_QUOTIENT_{n}.json')['status']=='PASS'
clock('stage1_all_complete');checkpoint('stage1 exact maximal quotient full geometry joint complete-keysets and synthetic sweeps')
