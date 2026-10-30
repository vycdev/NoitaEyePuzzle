"""Post-seal comparison with authorized saved A/B2 tables and P0."""
import json, math
from fractions import Fraction
from pathlib import Path
from pipeline457 import sha
r=Path(__file__).resolve().parent;p=r/'generated';base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/language_prior_rung_c_v2_n9_20261030')
ours=json.loads((p/'scores.json').read_text()); assert sha(ours)==json.loads((p/'scores.seal.json').read_text())['sha256']
grade=json.loads((p/'replay_grade.json').read_text());assert sha(grade)==json.loads((p/'replay_grade.seal.json').read_text())['sha256']
report=[]
def canon(bodies):
 if bodies is None:return None
 d={};return [d.setdefault(x,len(d)) for body in bodies for x in body]
for case in ours['cases']:
 tag=case['tag'];mine=case['posterior']; discrepancies=[]; maxlog=0.;maxpost=0.; checked=0
 if tag>=448000000:
  for arm in ('A','B2'):
   path=base/f'generated/solver/{arm}{tag}.output.json';prod=json.loads(path.read_text()); lookup={tuple(x['plaintext']):x for x in prod['class_rows']}
   assert len(lookup)==len(mine['rows'])
   for row in mine['rows']:
    other=lookup[tuple(row['candidate'])];checked+=1
    if arm=='A' and Fraction(other['exact_A_weight'])!=Fraction(next(x['a_weight'] for x in case['scores'] if x['candidate']==row['candidate'])):discrepancies.append('A exact weight')
    post=float(Fraction(row['A'])) if arm=='A' and row['A'] is not None else row['B'] if arm=='B2' else 0.
    maxpost=max(maxpost,abs(post-other['posterior']))
    if arm=='B2':
     v=row['log_B_weight']; w=other['log2_weight']
     if (v is None)!=(w is None):discrepancies.append('B support')
     elif v is not None:maxlog=max(maxlog,abs(v-w))
   if canon(prod['selected_text'])!=mine['A_selection' if arm=='A' else 'B_selection']:discrepancies.append(arm+' selection')
 else:
  prod=json.loads((base/f'generated/analysis/historical{tag}.B2.json').read_text())['scores']
  assert len(prod)==len(case['scores'])
  for row,other in zip(case['scores'],prod):
   q=Fraction(row['class_mass']);v=(math.log2(q.numerator)-math.log2(q.denominator)+row['log_likelihood']) if q and row['log_likelihood'] is not None else None
   if (v is None)!=(other is None): discrepancies.append('historical B support')
   elif v is not None:maxlog=max(maxlog,abs(v-other))
   checked+=1
 if maxlog>1e-9 or maxpost>1e-9:discrepancies.append('numeric tolerance')
 report.append({'tag':tag,'rows_checked':checked,'max_log2_abs_error':maxlog,'max_posterior_abs_error':maxpost,'discrepancies':discrepancies})
p0=json.loads((base/'P0.json').read_text()); gains=[x['gain'] for x in grade['cases']]
assert all((a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-9) for a,b in zip(gains,p0['gains']))
assert grade['positive_count']==p0['positive_gains'] and grade['ten_case_mean']==p0['mean_gain_bits']
for x in grade['cases'][:8]:
 row=next(r for r in p0['rows'] if r['tag']==x['tag'])
 for arm in ('A','B2'):
  q=row['arms'][arm]; assert q['planted_rank']==x['A_rank' if arm=='A' else 'B2_rank']
  accuracy=x['A_alignment' if arm=='A' else 'B2_alignment']
  assert (accuracy is None and q['accuracy'] == 0.0) or (accuracy is not None and abs(accuracy-q['accuracy'])<1e-12)
out={'cases':report,'all_within_tolerance':all(not x['discrepancies'] for x in report),'p0_gains_ranks_and_uncertified_alignment':'match for complete selections; empty has no alignment, producer uses 0.0 as failure convention','tolerance_log2':1e-9,'shared_producer_success_flags':{'A':p0['A_MAP_successes'],'B2':p0['B2_MAP_successes'],'A_ball':p0['A_original_ball_successes']}}
(p/'comparison.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
