"""Seal the final input guard before generating any pilot or main packet."""
print('795_PREFREEZE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common795 import *
assert not (D/'PILOT_ROWS_UNGRADED.json').exists() and not (D/'COHORT.json').exists()
old=read('SCIENTIFIC_CODE_SEAL.json');changed=[x for x in old if sha(D/x['path'])!=x['sha256']];assert [x['path'] for x in changed]==['worker795.py']
new=(D/'worker795.py').read_text();before=new.replace(",'generate795.py','study795.py','evaluate795.py','setup795.py','controller795.py'",'');assert hashlib.sha256(before.encode()).hexdigest()==changed[0]['sha256']
(G/'pre_guard_worker795.py').write_text(before)
for name in ['SCIENTIFIC_CODE_SEAL.json','SCIENTIFIC_CODE_SEAL.json.sha256','MODEL_FREEZE.json']:(G/('pre_guard_'+name)).write_bytes((D/name).read_bytes())
from verdict795 import seal
updated=[dict(path=x['path'],sha256=sha(D/x['path'])) for x in old];seal('SCIENTIFIC_CODE_SEAL.json',updated)
freeze=read('MODEL_FREEZE.json');freeze['scientific_seal_sha']=sha(D/'SCIENTIFIC_CODE_SEAL.json');freeze['guard_finalized_before_pilot']=True;freeze['guard_clock']=clock('final_input_guard_freeze');save('MODEL_FREEZE.json',freeze)
repairs=read('PREPARATION_REPAIRS.json');repairs.append(dict(stage='before any pilot/main draw',type='search input guard strengthened',issue='Source seal completed just before the extra generator/evaluator code-path denials were added.',resolution='Retain the earlier worker and seal under generated/pre_guard_*. Re-seal the guard before pilot generation; assert every other code hash unchanged and exact prior worker restoration. No source/model/CNF/solver/cap value changes.',scientific_values_changed=False));save('PREPARATION_REPAIRS.json',repairs)
