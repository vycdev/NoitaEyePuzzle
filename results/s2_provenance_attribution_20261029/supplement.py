"""Post-gate descriptive diagnostics; never change the frozen success rule."""
from common import *
from collections import Counter
import csv
import numpy as np
from attribution import simulate,provenance,fixtures

def main():
    initialize();clock('Closeout before cached-scalar audit and background path diagnostics')
    zs=[json.loads(s) for s in (GEN/'attributions.jsonl').open()]
    score={}
    for line in (OLD/'generated/pilot_scores.jsonl').open():
        z=json.loads(line);score[z['id'],z['trial'],z['control']]=z
    assert len(score)==384
    for z in zs:
        s=score[z['id'],z['trial'],z['control']]
        assert z['S2']==s['S2'] and abs(z['E8']-s['E8'])<1e-14 and abs(z['b']-s['b'])<1e-9
    assert fixtures()['status']=='PASS'
    cells={};lagrows=[];background=[]
    for level in ['S0','S1']:
        for control in [False,True]:
            for arm in ARMS:
                xx=[z for z in zs if z['source_level']==level and z['control']==control and z['mechanism']==arm]
                name=arm+'-'+level+('-null' if control else '')
                cells[name]=dict(b_lower_median=sorted(z['b'] for z in xx)[15],b_two_middle_median=statistics.median(z['b'] for z in xx),
                    all_returns=sum(z['S2'] for z in xx),R2=sum(z['counts'].get('R2|'+c,0) for z in xx for c in COPY_CLASSES))
                for lo,hi in [(1,4),(5,8),(9,16),(17,32)]:
                    for cc in COPY_CLASSES:
                        ee=[e for z in xx for e in z['eligible'] if lo<=e['lag']<=hi and e['copy']==cc]
                        same=[e for e in ee if e['same_letter']]
                        lagrows.append(dict(cell=name,lag_low=lo,lag_high=hi,copy_class=cc,opportunities=len(ee),
                             same_letter_opportunities=len(same),mean_fixed=statistics.mean(e['fixed'] for e in ee) if ee else None,
                             same_letter_mean_fixed=statistics.mean(e['fixed'] for e in same) if same else None,
                             returns=sum(e['relation'] is not None for e in ee),R3=sum(e['relation']=='R3' for e in ee),chance=sum(e['relation']=='chance' for e in ee)))
    with (OUT/'LAG_SUPPORT.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(lagrows[0]));w.writeheader();w.writerows(lagrows)
    # Independently propagate Delta using the action word, on first EN and FI
    # packet per cell/control. Compare every paired state and emitted equality.
    selected={};comparisons=0;physical=0
    for q in packets():
        tag=(q['id'],q['control'],q['language'])
        if tag in selected:continue
        tr,S,chars=simulate(q);physical+=chars;n=len(q['key']['deck'])
        for i in range(9):
            for j in range(i+1,9):
                delta=np.arange(n)
                end=min(len(S[i]),len(S[j]))
                for t in range(end):
                    expected=np.argsort(tr[i]['deck'][t])[tr[j]['deck'][t]]
                    assert np.array_equal(delta,expected)
                    assert (delta[tr[j]['read'][t]]==tr[i]['read'][t])==(S[i][t]==S[j][t])
                    Ui=tr[i]['U'][t];Uj=tr[j]['U'][t]
                    delta=np.argsort(Ui)[delta[Uj]]
                    comparisons+=1
        selected[tag]=True
    assert len(selected)==24
    save('SUPPLEMENT_VALIDATION.json',dict(status='PASS',cached_S2_E8_b_packets=384,fixture_recheck='PASS',
         independent_action_word_delta_packets=24,paired_state_steps=comparisons,physical_characters=physical,
         cells=cells,b_convention='Step229 historical b summary uses lower middle; DECOMPOSITION.csv distributions use the predeclared two-middle median. Both reported; no mismatch or regrading.',
         scope='Post-gate deterministic diagnostic and integrity checks; no added predictive gate credit.'))
    print(json.dumps(dict(status='PASS',delta_packets=24,paired_state_steps=comparisons,cached_scalar_packets=384)),flush=True)
    clock('Closeout background and independent Delta checks checkpoint PASS')

if __name__=='__main__':main()
