print('776_PIN_VERIFY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('pin_verification_before');original=load(P/'INPUT_PINS.json');verified=[]
for q in original:
 assert sha(ROOT/q['path'])==q['sha256'];verified.append(q['path'])
critical=['common776.py','core776.cpp','keys776.cjs','lowserver776.cjs','low776.py','fastlowserver776.cjs','fastlow776.py','reference776.py','native776.py','reduce776.py','decision776.py','campaign776.py'];pins={q['path']:q['sha256']for q in load(P/'MAIN_CODE_PINS.json')}
for name in critical:
 path=str((P/name).relative_to(ROOT));assert sha(P/name)==pins[path],name
sites=load(ROOT/'results/eye_return_ties_20261030/SITES.json')['per_site'];forks={}
for pair,f in [((0,1),24),((6,8),20)]:
 inferred={q['site'][2]-q['lag']for q in sites if tuple(q['site'][:2])==pair};assert inferred=={f};forks[str(pair)]=f
save('SCIENCE_PIN_VERIFICATION.json',dict(status='PASS',original_files=len(verified),critical_main_code=critical,all_critical_code_bytes_unchanged=True,forks_independently_recovered_from_committed_site_clock_minus_lag=forks,source='committed SITES only; no raw Eye read'))
clock('pin_verification_checkpoint')
