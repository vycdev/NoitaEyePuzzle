"""Authenticate explicitly allowlisted code; never import before this succeeds."""
import hashlib,json,subprocess
from pathlib import Path
from check290 import ROOT,REPO,clock
clock('authentication_before')
base='results/ciphertext_only_rung_n7_20261029/'
paths=[base+x for x in ['FROZEN_PROTOCOL.json','SOLVER_FREEZE.json','REPRODUCE.md','search270.cpp','solver270.py','common.py','prior270.py','rung270.py','oracle_197.cpp']]
paths += ['results/full_partition_scaling_20261029/'+x for x in ['posterior.py','prefix.py','source_bounds.py','source_probability.py','likelihood_signature.py','regression.py','confidence.py','posterior.cpp']]
paths += ['results/differential_crib_solver_20261029/model.py','results/soft_prior_crib_solver_20261029/objective.py']
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for p in paths:
    local=(REPO/p).read_bytes(); historical=subprocess.check_output(['git','show','d7af46f5:'+p],cwd=REPO)
    assert local==historical,p
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5')/p
    assert lane.read_bytes()==local,p
    rows.append({'path':p,'sha256':sha(local),'git_and_lane5_equal':True})
seals=json.loads((REPO/base/'SOLVER_FREEZE.json').read_text())['files']
assert all(sha((REPO/p).read_bytes())==h for p,h in seals.items())
assert (REPO/base/'oracle_197.cpp').read_bytes()==(REPO/'results/full_partition_scaling_20261029/posterior.cpp').read_bytes()
r={'status':'PASS','commit':'d7af46f5','files':rows,'recorded_solver_seals_match':True,'enumerator_matches_posterior_cpp':True,'checkpoint':clock('authentication_after')}
(ROOT/'AUTHENTICATION.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'status':r['status'],'files':len(rows)}))
