"""Resume after the completed census, without repeating any scientific cases."""
from fs1182_common import *

assert child('scripts/fs1182_chart_control.py',[],15,'public_chart_control_resume')['reason']=='EXIT'
subprocess.run([PY,'scripts/fs1182_stage3.py'],check=True)
subprocess.run([PY,'scripts/fs1182_stage4.py'],check=True)
subprocess.run([PY,'scripts/fs1182_power_physical.py'],check=True)
assert child('scripts/fs1182_regenerate.py',[G/'tmp/regen_check'],30,'independent_table_regeneration')['reason']=='EXIT'
assert child('scripts/fs1182_replay.py',[],180,'stage5_independent_replay')['reason']=='EXIT'
from fs1182_replay import resources
write(R/'RESOURCES1182.json',resources())
