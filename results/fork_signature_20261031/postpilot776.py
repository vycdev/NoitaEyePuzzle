print('776_POST_PILOT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
assert load(P/'PILOT_TABLES.json')['status']=='DONE'
repair('formatting','Compile-only precheck caught missing spaces after else in unexecuted later-stage scripts. Whitespace corrected before any of these stages ran; no numerical value or existing pilot draw changed.',logs=['generated/syntax_launch0.log','generated/syntaxb_launch0.log'])
for script in ['checkfast776.py','theorysupp776.py','calibrate776.py']:
 runpy.run_path(str(P/script),run_name='__main__')
check=load(P/'CONTROL_CHECKLIST.json')
for key in ['calibration','NEAR2','null_residual']:check[key]['status']='LATE_DESCRIPTIVE';check[key]['timing_note']='Consumer was declared before pilot; complete numerical/rehearsal evidence arrives only after pilot and has zero weight.'
save('CONTROL_CHECKLIST.json',check)
# Current source/decision code commitments immediately before main, after all actual controls and five-minute pilots.
s=state();s['repairs']=load(P/'REPAIRS.json');seal(s);save('MAIN_CODE_PINS.json',[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in sorted(P.glob('*.py'))]+[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in sorted(P.glob('*.cpp'))]+[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in sorted(P.glob('*.cjs'))])
runpy.run_path(str(P/'campaign776.py'),run_name='__main__')
