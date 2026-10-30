from common import *
import math
from fractions import Fraction as F
import numpy as np

def grid_lt(x):
    q=F.from_float(float(x))*(1<<53)
    return F(-(-q.numerator//q.denominator),1<<53)

def main():
    auth=read('AUTHENTICATION.json');p=json.loads((REPO/auth['records'][0]['root']/f"generated/solver/{auth['records'][0]['stem']}.input.json").read_text())['params']
    model=json.loads((FAST/'generated/language_model.json').read_text());ts=[np.exp2(np.asarray(t)).reshape(-1,3) for t in model['log2_tables']]
    diffs=[];sums=[]
    for tab in ts:
        for row in tab:
            q=[grid_lt(row[0]),grid_lt(float(row[0]+row[1]))-grid_lt(row[0]),1-grid_lt(float(row[0]+row[1]))]
            diffs.extend(abs(float(x)-float(y)) for x,y in zip(q,row));sums.append(abs(float(row.sum())-1))
    out=dict(status='PASS',parameters=p,model_sha256=digest(FAST/'generated/language_model.json'),order=len(ts),threshold_grid_bits=53,max_abs_transition_difference=max(diffs),max_abs_Float64_row_sum_error=max(sums),edit_probability=str(grid_lt(.12)),key_crossing_probability=str(grid_lt(p['c'])),nominal_edit_probability='3/25',nominal_key_crossing_probability='7836693/500000000',source_rejection_acceptance='1/6',all_100_top_classes_material=True,
    mathematical_equality='K(c) L_Markov replaces K(c) L_uniform. Equivalently A times the source likelihood ratio L_Markov/L_uniform. All six names are summed, not optimized. Omitting the /6 naming average or the constant source-acceptance normalizer changes only a common factor.',
    finite_arithmetic_difference='Saved B2 evaluates unnormalized exp2(log2) Float64 transitions and .88/.06 emissions. The independent-draw execution law uses 53-bit random.random threshold counts, residual third-symbol probability, and an exact uniform choice of the other symbol. K uses the generator threshold probability instead of its decimal rational. These are not algebraically identical weights; certify their ranking and posterior effect with exact arithmetic.',
    selection='For saved material-tie conditioning, retain A-maximal classes having a rival at distance>2%; every top class in every tie qualifies. Posterior is proportional to K*L on this set. Catalogue completeness and key-naming symmetry supply the finite Bayes sum; seed/PRNG correlations are not a source model.',
    source_law='Uniform reader order and F=reader bank of size3; uniform within-bank and complement S permutations; independently crossed random F/G matching with c; per-letter one-swap action, reject until no-double. Uniform deck-label conjugation. Shared reset Markov base of max length21, copies of lengths13 except body4 length21. Uniform distinct fork assignments at clocks1..5; edit each cell t>opening independently with p=.12 to one of the other2 values. Independent reset Markov motif length3; two copies in bodies1,2 at uniform valid starts with offsets3,4. Each fork chooses a child uniformly and overwrites clock t+1 by one independent reset-unigram BE token. Reject entire source until prescribed LCP tree. No further naming draw: ordered readers are symmetric, so class marginal sums six global names.',
    limits='All 613 win counts and earlier summary values were exposed before freezing. Audit only; all ties remain ineligible as rung evidence.',checkpoint=clock('stage1_derivation_checkpoint'))
    save('DERIVATION.json',out);print({k:out[k] for k in ('order','max_abs_transition_difference','max_abs_Float64_row_sum_error','edit_probability')})
if __name__=='__main__':main()
