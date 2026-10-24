"""Execute only the source-ordered, predeclared bounded dictionary menu."""
import argparse
import dictionary_key_sweep as sweep
p=argparse.ArgumentParser();p.add_argument('--family',required=True);a=p.parse_args()
menu=sweep.load('RUN_MENU.json');allowed=set(menu['ids']);original_load=sweep.load
assert menu['key_list_sha256']==original_load('DICTIONARY_PROTOCOL.json')['keys']['sha256']
def bounded_load(name):
 result=original_load(name)
 return [c for c in result if c['id'] in allowed] if name=='generated/CONFIGS.json' else result
sweep.load=bounded_load
import dictionary_fast_paths as fast
from pathlib import Path
controls=original_load('FAST_CONTROLS.json')
assert controls['script_sha256']==sweep.sha(Path(fast.__file__).read_bytes())
if a.family in ('class_xgak','faro_out_hold','faro_in_hold','gilbreath_hold','inverse_pull'):
 assert original_load('FAST_CALIBRATION_'+a.family+'.json')['passed']
sweep.screen=fast.screen
sweep.save('STARTED_'+a.family+'.json',dict(utc=sweep.datetime.now(sweep.timezone.utc).isoformat(),run_menu_sha256=sweep.sha((sweep.OUT/'RUN_MENU.json').read_bytes()),calibration_sha256=sweep.sha((sweep.OUT/('CALIBRATION_'+a.family+'.json')).read_bytes()),fast_controls_sha256=sweep.sha((sweep.OUT/'FAST_CONTROLS.json').read_bytes()),runner_sha256=sweep.sha(Path(__file__).read_bytes()),key_list_sha256=menu['key_list_sha256'],Eye_access='Only after the checks above and source pins in run_family; already exposed canonical all-nine file; no holdout claim.'))
sweep.run_family(a.family)
