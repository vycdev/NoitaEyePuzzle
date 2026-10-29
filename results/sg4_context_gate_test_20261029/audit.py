"""Post-stop receipt/table audit. No fresh draw and no scientific retuning."""
from common import *
import run,statistics,csv
import numpy as np
from fractions import Fraction
from scipy.stats import beta

def main():
    clock('Closeout before independent receipt audit')
    run.verify_seal();cap=read('CAPABILITY.json');p=read('PILOT.json');ss=rows(GEN/'pilot_scores.jsonl')
    by={(s['id'],s['trial']):s for s in ss};tt=sorted(t for a,t in by if a=='SG4')
    assert len(tt)==48 and all(sum(s['language']==l for s in ss if s['id']==a)==24 for a in ['SG4','TB3'] for l in ['en','fi'])
    assert not set(tt)&set(read('RUNTIME.json')['mechanical_trials'])
    differences=[Fraction(sum(by['TB3',t]['bins'][:2]),by['TB3',t]['S2'])-Fraction(sum(by['SG4',t]['bins'][:2]),by['SG4',t]['S2']) for t in tt]
    positive=sum(x>Fraction(1,10**12) for x in differences);negative=sum(x< -Fraction(1,10**12) for x in differences)
    numerator=sum(math.comb(positive+negative,k) for k in range(positive,positive+negative+1));denominator=2**(positive+negative)
    assert numerator==p['paired_test']['numerator'] and denominator==p['paired_test']['denominator']
    assert abs(float(sum(differences)/len(differences))-p['paired_test']['mean_difference'])<1e-15
    armchecks={}
    for arm in ['SG4','TB3']:
        a=[by[arm,t] for t in tt];c=p['cells'][arm]
        s2=sorted(s['S2'] for s in a);b=sorted(s['b'] for s in a);e8=sorted(s['E8'] for s in a)
        assert c['S2']['central95']==[s2[1],s2[46]] and c['S2']['median']==statistics.median(s2)
        assert c['card']['scalars']['b']['median']==b[23]
        assert c['E8']['median']==statistics.median(e8)
        hits={k:sum(s['hits'][k] is True for s in a) for k in THRESHOLDS}
        assert all(hits[k]==c['card']['structure'][k]['hits'][0] for k in THRESHOLDS)
        onset=sum(s['b']>=110.904 and s['S2']<=66 and s['C6']>=32.5091324 and s['S2']>0 and 1000*sum(s['bins'][:2])<=227*s['S2'] for s in a)
        assert onset==c['counts']['onset_corner']
        armchecks[arm]=dict(n=len(a),onset=onset,S2_median=statistics.median(s2),S2_interval=[s2[1],s2[46]],b_lower_middle_median=b[23],E8_median=statistics.median(e8),floor_hits=hits)
    for n,z in cap['by_n'].items():
        x=np.load(GEN/f'power_n{n}.npz');k=int((x['sign_p']<.01).sum());assert k==z['E8_detections']
        assert float(beta.ppf(.05,k,4096-k+1))==z['lower95']
        reject=x['magnitude'];assert int(reject.sum())==z['magnitude']['detections']
        assert np.all(np.where(reject,x['magnitude_upper']<.01,x['magnitude_lower']>=.01))
    ratios={k:p['paired_variance']['sample_variance'][k]/cap['proxy_variance'][k] for k in ['E8','S2']}
    assert read('DECISION.json')['label']=='NONE' and read('MAIN.json')['status']=='NOT_RUN binding pilot stop'
    assert not (GEN/'main_jobs.json').exists() and not (GEN/'main_packets.jsonl').exists()
    records=list(csv.DictReader((OUT/'CASES.csv').open()));assert len(records)==96
    access=read('ACCESS.json');allowed=set(access['read_files']);observed=set()
    for name in ['mechanical','pilot','pilot_seed_replay']:
        for path in json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text()):
            assert path in allowed or Path(path).is_relative_to(GEN)
            observed.add(path)
    save('AUDIT.json',dict(status='PASS',protocol_and_inputs_unchanged=True,exact_sign_numerator=numerator,exact_sign_denominator=denominator,exact_sign_p=numerator/denominator,balanced_EN_FI=True,mechanical_pilot_disjoint=True,table_checks=armchecks,power_rejections_and_CP_bounds_recounted=True,magnitude_decisions_all_certified=True,observed_to_proxy_variance_ratio=ratios,actual_worker_read_files=sorted(observed),main_never_drawn=True,CSV_rows=96,scope='post-stop audit of sealed synthetic outputs only'))
    clock('Closeout independent receipt audit checkpoint PASS')

if __name__=='__main__':main()
