import json, math, itertools
from pathlib import Path
from fractions import Fraction
from latent457 import run_controls, source_scores, synthetic_text, uniform_reference, acceptance_geometry
root=Path(__file__).resolve().parent
source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/language_prior_rung_c_v2_n9_20261030/SOURCE_DESIGN.json')
p=json.loads(source.read_text())['packet_parameters']
r=run_controls()
text=synthetic_text(p,457000001)
u={'log2_tables': [[-math.log2(3)]*(3**n) for n in range(1,6)]}
s=source_scores(p,text,u); exact=uniform_reference(p,text)
w=math.log2(exact.numerator)-math.log2(exact.denominator)
assert all(abs(x-w)<1e-9 for x in s)
for perm in itertools.permutations(range(3)):
    t=[[perm[x] for x in b] for b in text]
    assert abs(math.log2(float(uniform_reference(p,t)/exact))) < 1e-12
bad=[b[:] for b in text]; bad[1][0]=(bad[1][0]+1)%3
assert source_scores(p,bad,u)==[None]*6
r.update(uniform_full_size_reference_error=max(abs(x-w) for x in s), uniform_log2=w, impossible='PASS', acceptance=acceptance_geometry(p)[1])
(root/'generated').mkdir(exist_ok=True)
(root/'generated/controls.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print(json.dumps(r,indent=2))
