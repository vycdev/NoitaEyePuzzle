from fs1182_common import *
subprocess.run([PY,'scripts/fs1182_final_controls.py'],check=True)
subprocess.run([PY,'scripts/fs1182_engine_pilot.py'],check=True)
