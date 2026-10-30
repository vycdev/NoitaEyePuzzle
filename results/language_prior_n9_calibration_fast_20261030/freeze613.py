from finalize613 import *
import math
H=REPO/'results/language_prior_n9_calibration_20261030'
clock('freeze_before')
assert not (ROOT/'PROTOCOL.json').exists()
# At thirty total ties, the old eight contain seven wins. The two probabilities
# answer conditional pooled and fully fresh repeated-calibration questions.
thresholds=[]
for wins in range(31):
    cp=clopper_pearson(wins,30)
    power=minimum_power([2],Q(wins,30),1,max_n=60)
    if power['n_star'] is not None and Q(cp['conservative_lower'])>Q(1,2):
        thresholds.append(dict(wins=wins,n_star=power['n_star'],maximum_seconds_per_tie=28800/power['n_star']))
k=thresholds[0]['wins']
probabilities={}
for p in [Q(13,20),Q(3,4),Q(7,8)]:
    val=binomial_tail(22,p,k-7);fresh=binomial_tail(30,p,k)
    probabilities[str(p)]=dict(conditional_existing_7_of_8_exact=str(val),conditional_existing_7_of_8=float(val),all30_fresh_exact=str(fresh),all30_fresh=float(fresh))
# Full exact cost sensitivity: powered probability as a step function of the
# measured seconds/tie. At costs <=28800/first n*, the primary value is exact.
sensitivity=[]
for row in thresholds:
    sensitivity.append(dict(**row,probabilities={str(p):str(binomial_tail(22,p,row['wins']-7)) for p in [Q(13,20),Q(3,4),Q(7,8)]}))
feas=dict(width_assumption='30 width2 ties as observed in all8 historical ties; not a guarantee about future widths or tie incidence',pooled_threshold_wins=k,probabilities=probabilities,cost_sensitivity=sensitivity,qualification='Exact primary probabilities condition on arrival of22fresh ties and cost feasibility; not unconditional probabilities of finishing within4hours. Full-fresh probabilities also reported. If future widths vary actual frozen PB power uses observed schedule.',interpretation_065='A .65 true win rate can fail to authorize spending with substantial probability; a negative verdict is not evidence of no prior gain or of cipher exclusion.')
old=json.loads((H/'PROTOCOL.json').read_text())
protocol=dict(old,task=613,seed_start=613100000,cap_seconds=14400,freeze_max_seconds=1200,enumerator_stage_max_seconds=4500,reserve_seconds=1800,target_new_ties=52,target_pooled_ties=60,old_ties=8,old_wins=7,collection_cutoff='START+14400-1800; stop52newties or cutoff; incomplete packets ungraded',stop_arithmetic='Before fresh calibration, median T of>=6saved packets; R=cap-elapsed-1800. Stop NO_SPEEDUP if22*3*T>R. Every8thfresh packet original531 spot-check if remaining collection time permits270.46s+fast median; stop FAILED_CONTROL on disagreement.',enumerator='Only enumerator changes; equality canonical JSON full class sets and integer coefficient counts,31oracleclasses and>=16savedpackets includingall8ties; independent scatter both fixtures; dropped-class and altered-coefficient mutations. At mostone documented mismatch fix. Any surviving mismatch FAILED_CONTROL.',decision=dict(POWERED_N9='>=30pooled ties; n*<=60 and <=8hours; CP lower>chance',MARGINAL_N9='>=30pooled; n* feasible; CP lower<=chance; rest>=5Solsteps,no third calibration',PRIOR_TOO_WEAK_N9='otherwise with>=30pooled;rest>=5Solsteps',INCOMPLETE='<30pooled;no verdict;rest>=5Solsteps',UNPOWERED='precase probability<.5atp=.875;no verdict;rest>=5Solsteps',NO_SPEEDUP='speed arithmetic fails;no fresh packets;rest>=5Solsteps',FAILED_CONTROL='binding mismatch;stop;no verdict;rest>=5Solsteps'),pooling='Old8thenfresh generationorder. Pooling authorizes spending only, never evidence. No calibration tie may enter a rung.',compute_hours='n* times new mean completed end-to-end packet time divided by pooled tie incidence((8+newties)/(24+newcompletepackets)); old slow packet times excluded because enumerator changed. Fresh-only incidence and hours additionally reported.',power_feasibility_at30=feas,owned=['results/language_prior_n9_calibration_fast_20261030/','notes/LANGUAGE_PRIOR_N9_CALIBRATION_FAST_20261030.md','notes/pending/step613_IDEAS_ROWS.md'],input_allowlist=['Exact named547code/protocol/receipts and manifest-listed savedsynthetic generated files','exact531 N7STAGE1.json and note','local613synthetic only; no601/602/611/612'],workers=1,code_sha256={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in('.py','.cpp')},frozen_science_sha256={name:digest(ROOT/name) for name in ['sampling547.py','scoring547.py','source448.py','source_probability.py','source_bounds.py','model518.py','language436.py','SOURCE_DESIGN.json','finalize547.py']},checkpoint=clock('protocol_before_new_cases'))
# Remove historical-only operative fields; keep original protocol pinned separately.
for key in ['collection_cutoff_seconds','collection_cutoff_from','target_material_ties']:protocol.pop(key,None)
protocol['model_sha256']=digest(ROOT/'generated/language_model.json')
protocol['historical_protocol_sha256']=digest(H/'PROTOCOL.json')
save('PROTOCOL.json',protocol);save('PRECASE_POWER_PROBABILITIES.json',feas)
rehearse()
if Q(probabilities['7/8']['conditional_existing_7_of_8_exact'])<Q(1,2):finalize(dict(control=True,stop='UNPOWERED'));raise SystemExit('UNPOWERED')
print(json.dumps(dict(threshold=k,probabilities=probabilities,checkpoint=clock('freeze_complete'))),flush=True)
