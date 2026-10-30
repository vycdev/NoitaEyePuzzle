"""Saved-pilot-only placement, no draw after the binding pilot stop."""
from common419 import *
def main():
    start=clock('Stage4 before saved-pilot placement');d=read('DESIGN.json');z=read('PILOT.json');keys=d['levels']
    distance=lambda a:abs(z['cells'][a]['S2']['median']-66)/66+abs(z['cells'][a]['E8']['median']-.227)/.227
    best=min(keys,key=lambda a:(distance(a),a));b=keys[best]
    late=[a for a in keys if z['cells'][a]['E8']['median']<=.227];low=[a for a in keys if z['cells'][a]['S2']['median']<=80]
    minimum_late=min(late,key=lambda a:z['cells'][a]['S2']['median']) if late else None
    search={}
    for lang,A in [('en',27),('fi',30)]:
        size=int(b['key_count_'+lang]);N=int(d['integer_constants'][str(A)]['N']);gauge=math.factorial(83)
        assert best=='K0' and size%gauge==0
        quotient=size//gauge;lower=(quotient+N-1)//N
        search[lang]=dict(exact_factorized_key_space=str(size),key_bits=math.log2(size),exact_after_free_slot_gauge=str(quotient),remaining_factorized_bits=math.log2(quotient),max_common_Q_factorizations_per_physical_bank=str(N),physical_equivalence_class_count_lower_bound=str(lower),physical_lower_bound_bits=math.log2(lower),exhaustive_within_2pow40=False)
    pareto=[a for a in keys if not any(z['cells'][b]['E8']['median']<=z['cells'][a]['E8']['median'] and z['cells'][b]['S2']['median']<=z['cells'][a]['S2']['median'] and (z['cells'][b]['E8']['median']<z['cells'][a]['E8']['median'] or z['cells'][b]['S2']['median']<z['cells'][a]['S2']['median']) for b in keys if b!=a)]
    x=dict(basis='Descriptive pilot only; mandatory power failed, no main population verdict.',closest_arm=best,closest_E8=z['cells'][best]['E8']['median'],closest_S2=z['cells'][best]['S2']['median'],distance_rule='abs(S2-66)/66+abs(E8-.227)/.227 (same frozen pilot selection distance)',closest_late_arm=minimum_late,closest_late_E8=z['cells'][minimum_late]['E8']['median'],closest_late_S2=z['cells'][minimum_late]['S2']['median'],low_S2_arms=low,pareto_arms=pareto,any_pilot_arm_both_late_and_low=False,search=search,cheapest_structured_after_affine_deck_supplied_bits={lang:keys['OR0']['bits_'+lang]-math.log2(6806) for lang in ['en','fi']},cost_caveat='These are exact factorized family cardinalities and rigorous physical-count bounds, not algorithmic time lower bounds. No ≤2^40 shortcut or cheap-check implementation is proved. The generator PRNG is a simulation device, not a claimed exhaustive keyspace or cryptographic entropy source. No unknown-key search was run.')
    assert not any(z['cells'][a]['E8']['median']<=.227 and z['cells'][a]['S2']['median']<=80 for a in keys)
    save('PLACEMENT.json',x);assert clock('Stage4 placement complete')-start<=900
if __name__=='__main__':main()
