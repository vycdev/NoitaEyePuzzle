"""Seal engineering outcomes and the inactive post-price search budget."""
from er1087_common import *
def main():
    clock('stage2_complete_before_seal')
    prices=[]
    for m in ['BRAID','TRIAD']:
        result=read(R/f'{m}_INTERVAL_ENGINEERING1087.json');rank=read(R/f'{m}_ENGINEERING_TRUE_RANK1087.json')
        assert result['status']=='CONTROL_FAIL' and rank['required_true_in_top5_impossible']
        obj=read(ROOT/result['call']['output']['path'])
        prices.append(dict(model=m,engineering=result['call'],required_admission='FAIL: planted core provably outside every English top5',true_score=rank['truth_score'],true_core_score_upper=rank['truth_core_upper'],higher_legal_classes=rank['distinct_higher_legal_classes'],search={k:obj.get(k) for k in ['roots_complete','nodes','leaves','assignments','frontier_nodes','frontier_upper','cutoff','factor_terms','dp_calls','dp_fallbacks']}))
    write(R/'SEARCH_BUDGET1087.json',dict(status='INACTIVE: BOTH_REQUIRED_ENGINEERING_CONTROLS_FAIL',after_pricing=True,before_any_fresh_plant=True,K=5,cap_seconds=600,maximum_allowed_seconds=600,class_storage_cap=None,model=pin(ROOT/'results/copytransport_1085_20261105/DESIGN_FREEZE1085.json'),bound=pin(R/'BESTFIRST_BUILD1087.json'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),source_law='Unchanged1085joined public prose; no fresh source or plant generated because required engineering admission fails.',prospective_null_law='Unchanged1084strict four-character block transport preserving detected spans/borders, histograms, lengths, forks, mask and no doubles. Unchanged1080rule: every matched null must certify EMPTY; cap or emission blocks.',pilot_null_count=8,gate_and_Eye_parent_null_count=4,owner_rule='>=3/4 fresh cases, >=98% with every residual constructively ciphertext-equivalent, lawful full nine-body reencryption; unique plaintext exact. Pilot then separate fresh gate before one Eye run.',prices=prices,no_pilot=True,no_gate=True,no_recovery_null_cohort=True,no_new_Eye_access=True,rule_blocker='Task requires each original capped engineering control to certify top5 containing its true class before a pilot. Five lawful distinct suffix classes exceed an upper bound on that true class. This prerequisite is mathematically impossible for these two fixed uniform-source packets under the mandated selector.'))
    clock('stage2_complete',controls_failed=2,pilots=0,gates=0,new_Eye_runs=0)
    checkpoint('seal interval control failures and inactive600 second budget after pricing')
if __name__=='__main__':main()
