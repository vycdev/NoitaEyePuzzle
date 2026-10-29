import json,hashlib,datetime,platform,sys
from pathlib import Path
import numpy,scipy
R=Path(__file__).resolve().parent;G=R/'generated'
prep=json.load(open(G/'prep.json'));cap=json.load(open(G/'capability.json'));route=json.load(open(G/'route_test.json'));pilot=json.load(open(G/'pilot.json'));compar=json.load(open(G/'comparison_test.json'));groups=json.load(open(G/'cohorts.json'))
assert cap['pass'] and route['pass'] and pilot['pass'] and not groups['key_plaintext_leak'];assert all(v=='PASS' for v in compar.values());assert prep['gradient_max_abs']<1e-5
files=['rebuild.py','pipeline.py','cohorts.py','oracle.py','full.py','compare.py','route_test.py','comparison_test.py','capability.py','pilot.py','freeze.py']
pins={f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in files}
inputs=json.load(open(R.parent/'fork_relative_source_kernel_20261029'/'INPUTS.json'))['files']
manifest={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-29T19:40:01Z','time_limit_awake_seconds':10800,'closeout_reserved_seconds':1200,'informed_exposure':'Step260 headline and numeric diagnostic lines were exposed before freeze; no blindness claim','code_sha256':pins,'inputs':inputs,'split':'SHA256 compact JSON [260000000, study, trial], ordered within study/language; first half train','model':'six parameters, ridge .01 excluding first two, one L-BFGS-B fit start and bounds in rebuild.py; tol 1e-9 maxiter 1000','comparison_tolerances':{'coefficients_abs':1e-4,'probabilities_sums_medians_abs':1e-5,'relative':1e-8,'counts_split_verdict':'exact'},'external_gate':'S2 relative error <= .20 and E8 absolute error <= .05 in at least 22/28 cells','checks':{'preparation':prep,'capability':cap,'route':route,'pilot':pilot,'comparison':compar,'groups':groups},'software':{'python':sys.version,'numpy':numpy.__version__,'scipy':scipy.__version__,'platform':platform.platform()},'threads':1}
(R/'FREEZE.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
