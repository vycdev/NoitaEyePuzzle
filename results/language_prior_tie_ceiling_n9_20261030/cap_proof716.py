"""Finite retry caps do not alter any requested conditional tie posterior."""
from common import *
from fractions import Fraction as F
from ideal716 import threshold,Q
import sys
sys.set_int_max_str_digits(0)

def run():
    rows=[]
    for rec in read('AUTHENTICATION.json')['records']:
        stem=rec['stem'];root=REPO/rec['root'];out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());exact=read(f'generated/exact/{stem}.json');profiles=[out['rows'][i]['coefficients'] for i in rec['eligible_indices']]
        assert all(p==profiles[0] for p in profiles)
        ss={i:F(exact['source_likelihoods'][str(i)]) for i in rec['eligible_indices']};z=sum(ss.values(),F(0))
        assert all(ss[i]/z==F(exact['posteriors'][str(i)]) for i in ss)
        rows.append(dict(stem=stem,n=rec['n'],identical_coefficient_profiles=True,posterior_equals_source_only_exactly=True))
    c=F(threshold(.015673386),Q);forced_legal=c/3
    assert (1-forced_legal)**133<F(1,2) and F(5,6)**4<F(1,2)
    save('CAPS_AND_SELECTION_PROOF.json',dict(status='PASS',rows=rows,source_cap=10000,key_action_cap=100000,finite_key_cap_factor='For state k, multiply the unbounded-rejection coefficient by [1-(1-c/3)^100000]^(3-k) * [1-(c/3)^100000]^k. All tied rivals have the identical complete integer coefficient profile, so this and ANY reweighting of coefficient states cancel exactly inside each tie.',source_cap_factor='The source rejection acceptance1/6 is token-independent. The10000-attempt success factor1-(5/6)^10000 is constant; conditioning on completion preserves the same source law.',rounding_key_prior='All coefficient profiles are identical within each tie. Therefore changing c from its nominal rational to the53-bit threshold probability also cancels exactly.',full_catalogue_diagnostic_bound='Per-action finite-cap failure<2^-751, from(1-c/3)^133<1/2 and floor100000/133=751. Three actions give<3*2^-751. Source cap failure<2^-2500. These are not needed for the exact conditional C; full-catalogue diagnostics use the unbounded-rejection convention with this negligible cap qualification.',qualifier='Derivation supplement identified at closeout; no scorer, control, selection, result or verdict value changed. Exact conditional posterior already cancels these factors; do not describe full-catalogue intermediate key weights as the literal capped-generator weights.',checkpoint=clock('finite_caps_and_source_only_cancellation_checkpoint')))
    print('All100 conditional posteriors equal source-only posteriors exactly; finite caps cancel.',flush=True)
if __name__=='__main__':run()
