"""Independent clocks/counts, key legality, frozen-fit and residual audits."""
from common import *
from kernel import forecast,probability,design
from run import baseline_packets,prediction_summary
from collections import Counter,defaultdict
from itertools import combinations
import numpy as np
def independent_history(pt):
    rs=[]
    for i,j in combinations(range(len(pt)),2):
        unequal=np.array(pt[i][:min(len(pt[i]),len(pt[j]))])!=np.array(pt[j][:min(len(pt[i]),len(pt[j]))])
        ix=np.flatnonzero(unequal)
        if len(ix)==0 or ix[0]==0:continue
        d=int(ix[0])
        for t in range(d+1,min(len(unequal),d+33)):
            before=ix[(ix>=d)&(ix<t)];agree=not bool(unequal[t]);gap=t-int(before[-1]) if agree else 0
            rs.append(dict(i=i,j=j,t=t,d=d,lag=t-d,agree=int(agree),j_pre=len(before),j_current=len(before)+int(not agree),gap=gap))
    return rs
def main():
    clock('Stage1 supplement before independent audit')
    beta=read('MODEL_FREEZE.json')['coefficients'];total=0;chars=0;keys=Counter();fchecks=0;examples={};max_sum_error=0.
    saved={(m['study'],m['trial']):m for m in read('generated/s0_packet_predictions.json')}
    external={(m['cell'],m['trial']):m for m in read('generated/external_evaluation.json')}
    from kernel import history
    def check(q,m):
        nonlocal total,chars,fchecks,max_sum_error
        pt=q['pt'];k=q['key'];bank=k['read'];n=len(k['deck']);A=len(bank)
        assert sorted(k['deck'])==list(range(n)) and len(set(bank))==A
        for a,U in enumerate(k['actions']):
            assert sorted(U)==list(range(n));assert bank[a] not in [U[r] for r in bank]
        assert all(x!=y for s in q['S'] for x,y in zip(s,s[1:]))
        rr=independent_history(pt);assert rr==history(pt)
        bins=[0]*4
        for r in rr:
            equal=q['S'][r['i']][r['t']]==q['S'][r['j']][r['t']]
            b=0 if r['lag']<=4 else 1 if r['lag']<=8 else 2 if r['lag']<=16 else 3;bins[b]+=equal
        assert bins==m['observed']['bins'] and sum(bins)==m['observed']['S2']==q['values']['S2']
        # Public forecast needs plaintext only: independently sum individual hazards.
        p=probability(design(rr),beta)
        direct=[sum(float(v) for r,v in zip(rr,p) if lo<=r['lag']<=hi) for lo,hi in [(1,4),(5,8),(9,16),(17,32)]]
        err=max(abs(a-b) for a,b in zip(direct,m['predicted']['bins']));max_sum_error=max(max_sum_error,err)
        assert err<1e-10,'independent Python-float versus NumPy-float accumulation'
        assert forecast(pt,beta)==m['predicted']
        total+=1;chars+=sum(map(len,pt));fchecks+=len(rr)
    for study,q in baseline_packets():check(q,saved[(study,q['trial'])]);keys[(study,len(q['key']['read']))]+=1
    for q in rows(GRID):
        if q['arm']=='candidate':check(q,external[(q['cell']['id'],q['trial'])])
    seal=read('PREDICTION_SEAL.json')
    for item in [seal['protocol'],seal['model'],seal['predictions']]:assert pin(item['path'])==item
    assert sha((OUT/'PROTOCOL.json').read_bytes())==(OUT/'PROTOCOL.sha256').read_text().strip()
    assert sha((OUT/'MODEL_FREEZE.json').read_bytes())==(OUT/'MODEL_FREEZE.sha256').read_text().strip()
    aggregate=Counter();cal=defaultdict(lambda:[0,0.,0.,0.,0.,0])
    for path,which in [(GEN/'s0_opportunities.jsonl','S0'),(GEN/'external_opportunities.jsonl','external')]:
        for r in rows(path):
            subgroup=r['split'] if which=='S0' else 'external'
            bucket=str(r['j_pre']) if r['j_pre']<=4 else '5-8' if r['j_pre']<=8 else '9+'
            p=float(probability(design([r]),beta)[0]);v=cal[(subgroup,r['agree'],bucket)];v[0]+=1;v[1]+=r['return'];v[2]+=p;v[3]+=r['F']/83;v[4]+=r['F_R_fraction'];v[5]+=r['F']
            if r['agree']:
                aggregate[which+':equal_actions']+=1
                aggregate[which+':equal_F_R_changed']+=r['F_R_next']!=r['F_R']
                aggregate[which+':equal_F_R_down']+=r['F_R_next']<r['F_R']
                aggregate[which+':equal_F_R_up']+=r['F_R_next']>r['F_R']
                if r['F_R_next']!=r['F_R'] and 'same_global_F_different_bank_F' not in examples:examples['same_global_F_different_bank_F']=r
            elif r['F_next']>r['F'] and 'disagree_gains_global_F' not in examples:examples['disagree_gains_global_F']=r
    calibration=[dict(split=k[0],agree=k[1],j_pre_bucket=k[2],n=v[0],observed_rate=v[1]/v[0],predicted_rate=v[2]/v[0],F_over83=v[3]/v[0],reader_bank_fixed_fraction=v[4]/v[0],global_F_mean=v[5]/v[0]) for k,v in sorted(cal.items())]
    save('CALIBRATION.json',dict(status='DESCRIPTIVE_POST_GATE',rows=calibration,bank_changes=dict(aggregate),witnesses=examples,qualification='No refit or replacement model. Conditional buckets are dependent diagnostics, not a new test.'))
    # Independently recompute external pass counts from raw packet predictions.
    summaries={str(c):prediction_summary([m for m in external.values() if m['cell']==c]) for c in sorted(set(m['cell'] for m in external.values()))}
    validation=read('EXTERNAL_VALIDATION.json')
    assert sum(z['both'] for z in summaries.values())==validation['score'][0]==9
    assert sum(z['E8_within05'] for z in summaries.values())==10
    assert sum(z['S2_within20'] for z in summaries.values())==26
    save('INDEPENDENT_AUDIT.json',dict(status='PASS',packets=total,physical_characters=chars,independent_clock_and_hazard_checks=fchecks,max_independent_float_sum_error=max_sum_error,universal_no_double_key_checks=True,no_double_packets=total,source_clock_equals_cipher_clock=True,freeze_and_forecast_seals_unchanged=True,external_both=9,external_E8_only=10,external_S2_only=26,
        audit_instrument_correction='First supplementary audit demanded bit equality between Python3.12 compensated float sum and NumPy-scalar sequential sum. Observed1.95e-14 discrepancy on first packet; corrected only this audit tolerance to1e-10. Original frozen kernel and all predictions are unchanged.',
        limitation='Replay and clock verification do not validate the statistical kernel; its binding gate failed.'))
    clock('Stage1 independent audit checkpoint')
if __name__=='__main__':main()
