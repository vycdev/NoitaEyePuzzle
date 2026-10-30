#!/usr/bin/env python3
import json,math
from pathlib import Path
p=Path(__file__).resolve().parent;q=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/eye_size_unicity_k0_wf11_20261030')
ours=json.loads((p/'CENSUS.json').read_text());old=json.loads((q/'KEY_COUNTS.json').read_text());domain=json.loads((q/'WF_DOMAIN_CONTROL.json').read_text())['rows'];capacity=json.loads((q/'CAPACITY.json').read_text())
for x,y in zip(ours['cells'],old):
 assert (x['N'],x['A'],x['representatives'],x['maps'])==(y['N'],y['A'],y['coordinate_keys'],y['K_eff'])
 assert len(x['rounds'])+1==y['refinement_rounds']
for x,y in zip(ours['wf'][:9],domain):assert (x['N'],x['A'],x['legal'],x['distinct_signatures'])==(y['N'],y['A'],y['K_eff'],y['K_eff'])
for a in (26,29):assert abs(math.log2(6806)+a-3-capacity['WF11_exact_N83_key_bits'][str(a)])<1e-12
result={'K0_count_cells':'5/5 agree','WF11_small_domain_cells':'9/9 agree','WF11_26_29_bits':'2/2 agree','refinement_round_offset':'producer begins with universal partition; independent implementation starts with output partition; producer records one additional round in every cell','producer_comparison_scope':'no source entropy or ambiguity curves tested; earlier FAILED_CONTROL and scaling conclusions unchanged'}
(p/'COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
