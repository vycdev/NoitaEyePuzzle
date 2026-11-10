"""Exact independent-partial-map power benchmark for missing cycle evidence."""
from ef1247_run import *
from fractions import Fraction

def no_forbidden_probability(n,m,forbidden):
    # Inclusion-exclusion over disjoint forbidden cycles, using signed counts
    # of permutations on the selected support, no floating-point cancellation.
    signed=[1]+[0]*m
    for k in range(1,m+1):
        signed[k]=-sum(math.factorial(k-1)//math.factorial(k-l)*signed[k-l] for l in forbidden if l<=k)
    return sum((Fraction(math.comb(m,k)*signed[k],math.factorial(n)//math.factorial(n-k)) for k in range(m+1)),Fraction())
def run():
    checkpoint('continuation_cycle_power_before')
    checks=0
    for n in range(2,7):
        forbidden=set(range(3,n+1))
        for m in range(n+1):
            hits=0
            for p in itertools.permutations(range(n)):
                f={i:p[i] for i in range(m)}
                hits+=any(k in forbidden for k in shape(f)['cycle_lengths'])
            exact=1-no_forbidden_probability(n,m,forbidden)
            assert exact==Fraction(hits,math.factorial(n));checks+=1
    forbidden=set(range(3,84))-{41,82,83}
    table=[]
    for m in [16,20,23,24,30,40,50,60,65,70,75,80,83]:
        p=float(1-no_forbidden_probability(83,m,forbidden))
        maps_needed=math.ceil(math.log(.2)/math.log1p(-p)) if 0<p<1 else (1 if p==1 else None)
        table.append(dict(distinct_arrows_per_map=m,forbidden_cycle_probability=p,independent_maps_for_80pct_detection=maps_needed,four_map_detection_probability=1-(1-p)**4))
    primary={}
    for sel,pp in read(str((R/'EYE_MAPS.json').relative_to(ROOT))).items():
        sizes=[len(w['arrows']) for w in pp['core1071']['maps']]
        none=math.prod(float(no_forbidden_probability(83,m,forbidden)) for m in sizes)
        primary[sel]=dict(map_arrow_sizes=sizes,benchmark_probability_any_affine_forbidden_cycle=1-none)
    powers=[p for file in read(str((R/'POWER_PILOT.json').relative_to(ROOT)))['files'] for p in read(str((R/file).relative_to(ROOT)))['powers']]
    unpowered=[]
    for p in powers:
        if p['policy']!='core1071' or p['powered']:continue
        finite=[c for c in p['comparisons'] if c['estimated_independent_packets_per_arm_80pct'] is not None]
        best=min(finite,key=lambda c:c['estimated_independent_packets_per_arm_80pct']) if finite else None
        unpowered.append(dict(selection=p['selection'],noise=p['noise'],metric=p['metric'],best_mean_effect_plan=best,
           warning='Planning from ten exposed packets; a small mean-based n does not repair a sparse/non-normal or undefined statistic. No finite estimate when the observed effect is zero.'))
    dump('CYCLE_POWER_PLAN',dict(benchmark='Independent uniform permutations on 83 cards, each restricted to an independent uniformly sampled domain of m glyphs; this is a transparent planning benchmark, not a claim that the correlated Eye windows or the encoded C0 maps are independent uniform partial maps.',
       exact_small_enumeration_checks=checks,affine_forbidden_lengths=sorted(forbidden),table=table,current_primary_geometry_benchmark=primary,unpowered_primary=unpowered,
       missing_gap_axis='Every frozen window is cross-body. Absolute clock offset is not the intervening action-word length. A fixed-point-versus-true-gap test needs genuine same-body repeats or independently known relative source prefixes; more controls cannot supply that hidden variable.'))
    checkpoint('continuation_cycle_power_complete')
if __name__=='__main__':run()
