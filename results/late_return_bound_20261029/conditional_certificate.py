"""Exact sharp bound for the non-increasing-occupancy sequence relaxation."""
from common import *
from fractions import Fraction as F
from relaxation import slope

def main():
    clock('Stage2 conditional sequence certificate before')
    h=F(5,144)
    bins=[144*h,144*h,288*h,576*h]
    assert sum(bins)==40 and bins[-1]/sum(bins)==F(1,2)
    # At F_late=1/2 every h must equal the same c. The smoothed slope is
    # increasing in c: alpha_i=.5/O_i is non-increasing, and pairwise log
    # differences shrink with c. Therefore c=1 gives its exact supremum.
    best_slope=slope([144,144,288,576])
    assert best_slope<0
    margin=F(17,33)-F(1,2)
    error_mass_threshold=2*40*margin
    average_error_threshold=error_mass_threshold/(36*32)
    dump('CONDITIONAL_CERTIFICATE.json',dict(status='EXACT_SEQUENCE_RELAXATION',
        conditions=['equal 36 opportunities per lag','h1>=...>=h32>=0','S2>=40'],
        dual='sum_l1..16 (h_l-h_(l+16))>=0 implies L<=S2/2',
        maximum_F_late_fraction=[1,2],primal_constant_h_fraction=[5,144],
        primal_counts=[str(x) for x in bins],
        secondary_slope_max=best_slope,secondary_slope_attainer_h=1,
        Eye_F_late_fraction=[17,33],margin_fraction=[margin.numerator,margin.denominator],
        perturbation_bound='F_late <= 1/2 + (36*sum epsilon_l)/(2*S2) when |h_l-g_l|<=epsilon_l for a non-increasing reference g',
        total_error_mass_for_strict_obstruction_at_floor=[error_mass_threshold.numerator,error_mass_threshold.denominator],
        mean_per_opportunity_error_threshold=[average_error_threshold.numerator,average_error_threshold.denominator],
        limitation='not a certificate for the containing action/reader/S0 class; the non-increasing premise is false in general and not established at S0'))
    ps=[json.loads(x) for x in (GEN/'predictions.jsonl').read_text().splitlines()]
    same=[sum(p['source_same'][i] for p in ps) for i in range(64)]
    opp=[sum(p['opportunities'][i] for p in ps) for i in range(64)]
    qs=[F(s,o) for s,o in zip(same,opp)]
    changes=[i+1 for i in range(63) if qs[i+1]>qs[i]]
    dump('SOURCE_AGREEMENT.json',dict(source='64 supplied saved S0 paths, not a population source law',
        same=same,opportunities=opp,
        bins=[dict(lags=[a,b],agreements=sum(same[a-1:b]),opportunities=sum(opp[a-1:b]),
             rate=float(F(sum(same[a-1:b]),sum(opp[a-1:b])))) for a,b in BINS],
        increasing_adjacent_lags=changes,
        conclusion='the finite saved source agreement profile is not non-increasing; no population monotonicity is inferred'))
    clock('Stage2 conditional sequence certificate checkpoint')

if __name__=='__main__':main()
