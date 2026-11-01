print('ENTRY802 dispatch',flush=True)
import faulthandler
faulthandler.enable()
import json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime802 import launch
from audit802 import clock
clock('before-dispatch-'+sys.argv[1]+'-'+('-'.join(sys.argv[2:]) or 'run'))
row=launch(sys.argv[1],sys.argv[2:],'dispatch-'+Path(sys.argv[1]).stem+'-'+('-'.join(sys.argv[2:]) or 'run'),cap=1200)
clock('after-dispatch-'+sys.argv[1]+'-'+('-'.join(sys.argv[2:]) or 'run'))
print(json.dumps(row),flush=True)
if row['returncode']:raise SystemExit(row['returncode'])
