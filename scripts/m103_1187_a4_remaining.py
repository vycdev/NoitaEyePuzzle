from m103_1187_models import *
from m103_1187_a4 import runone
for x in read(R/'A2C1187.json'):
 if x['verdict']=='PASS' and not (R/f"A4_{x['name']}1187.json").exists():runone(x['name'])
clock('stage2_A4_completed_eligible')
# No checkpoint races with the ongoing census controller.
