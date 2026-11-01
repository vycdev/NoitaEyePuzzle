print('800_PREPARE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common800 import *
from math import gcd
entry('semantics')
ref=read(ROOT/'results/k0_acceptance_reference_20261101/INPUTS.json')
names=['results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/core.cjs','results/arc_parity_20261101/keys788.cjs']
pins=[]
for name in names:
    p=(Path('/Users/vycdev/code/NoitaEyePuzzle')/name) if '/generated/' in name else ROOT/name
    wanted=next(r for r in ref['input_pins'] if r['path']==name)
    row=dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p),expected_sha256=wanted['sha256'])
    assert row['sha256']==row['expected_sha256'] and row['bytes']==wanted['bytes'];pins.append(row)
for name in ['AGENTS.md','notes/K0_ACCEPTANCE_REFERENCE_20261101.md','notes/K0_SUPPORT_CRITERION_20261101.md','results/key_selected_return_20261031/boot754.py']:
    p=ROOT/name;pins.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(D/'INPUTS.json',dict(pins=pins,frames_opened=0,sources_opened=0,packets_opened=0,native_state_acceptance_queries=0,queue=919,step=800,old_code_executed=False))
assert gcd(1831565813,2**32)==1 and gcd(24*1831565813,2**32)==8
write(D/'SEMANTICS.json',dict(word_period=2**32,proposal_increment=24*1831565813%(2**32),stride_classes=8,phase_period=2**29,calls_per_proposal=24,cap=100000,state_carry=True,uniform_state_not_trial_prior=True))
checkpoint('semantics_complete',pins_verified=True,word_period=2**32,stride_classes=8,phase_period=2**29)
