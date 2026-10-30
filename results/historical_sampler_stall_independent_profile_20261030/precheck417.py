"""Allowlisted input authentication only; does not execute historical drivers."""
import hashlib, json, datetime
from pathlib import Path
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5')
R=P/'results/ciphertext_only_rung_n9_20261029'
HERE=Path(__file__).resolve().parent
D=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((R/'GENERATED_MANIFEST.json').read_text())
lookup={r['path']:r for r in manifest['files']}
rows=[]
for tag in (197450000,197450001,270400000,270400001,270500000,270500001):
 rel=f'generated/solver/profile{tag}.input.json'; b=(R/rel).read_bytes(); m=lookup[rel]
 assert len(b)==m['bytes'] and D(b)==m['sha256'],rel
 packet=json.loads(b); p=packet['params']; ct=packet['ciphertext']
 assert len(ct)==9 and list(map(len,ct))==p['lengths'] and all(0<=x<p['n'] for row in ct for x in row)
 rows.append({'tag':tag,'bytes':len(b),'sha256':D(b),'n':p['n'],'a':p['a'],'length':sum(p['lengths'])})
sources=['results/ciphertext_only_rung_n9_20261029/REPRODUCE.md','results/ciphertext_only_rung_n9_20261029/common.py','results/ciphertext_only_rung_n9_20261029/profile289.cpp','results/ciphertext_only_rung_n9_20261029/profile289.py','results/full_partition_scaling_20261029/source_probability.py','results/full_partition_scaling_20261029/source_bounds.py','results/differential_crib_solver_20261029/model.py']
src=[]
for path in sources:
 b=(P/path).read_bytes();src.append({'path':path,'bytes':len(b),'sha256':D(b)})
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'manifest_sha256':D((R/'GENERATED_MANIFEST.json').read_bytes()),'inputs':rows,'source_inspection':src,'status':'AUTHENTICATED_ONLY'}
(HERE/'PRECHECK.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
