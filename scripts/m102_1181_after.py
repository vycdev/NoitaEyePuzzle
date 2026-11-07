"""Remaining serial foreground stages after the fixed finite flexibility suite."""
from m102_1181_common import *
clock('stage2_completion_controller')
subprocess.run([PY,'scripts/m102_1181_port_tail.py'],check=True)
x=child('scripts/m102_1181_readability.py',[],120,'frozen_readability_prepare');assert x['reason']=='EXIT'
subprocess.run([PY,'scripts/m102_1181_a4.py'],check=True)
x=child('scripts/m102_1181_identifiability.py',[],60,'port_naming_alternatives');assert x['reason']=='EXIT'
subprocess.run([PY,'scripts/m102_1181_stage3.py'],check=True)
subprocess.run([PY,'scripts/m102_1181_stage4.py'],check=True)
subprocess.run([PY,'scripts/m102_1181_finish.py'],check=True)
