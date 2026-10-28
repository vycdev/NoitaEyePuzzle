"""Seal distributions, validate frozen statistic, then score saved Eye values once."""
import json
import math
import subprocess
import numpy as np
from selection_matched_families_20261028 import ROOT, OUT, GEN, LAWS, read, put, pin, clock

NAMES=['passages','extras','extras_strength5','max_offsets','closures','off_overlap_agreements','R4',
       'F3_forced','F3_rank','F3_conflicts','F3_commutators']

class Primary:
    def __init__(self,a):
        self.ref=np.sort(a[:512][:,[0,4]],axis=0)
        self.cal=np.sort(self.stat(a[512:][:,[0,4]]))
    def stat(self,x):
        x=np.asarray(x).reshape(-1,2)
        qs=[]
        for k in range(2):
            lo=1+np.searchsorted(self.ref[:,k],x[:,k],side='right')
            hi=513-np.searchsorted(self.ref[:,k],x[:,k],side='left')
            qs.append(np.minimum(1,2*np.minimum(lo,hi)/513))
        return -np.log(np.minimum(qs[0],qs[1]))
    def score(self,x):
        t=self.stat(x)
        p=(3585-np.searchsorted(self.cal,t,side='left'))/3585
        return p

def load_all():
    arrays={};rows={}
    for law in LAWS:
        r=[json.loads(s) for s in (GEN/f'P2_{law}.jsonl').read_text().splitlines()]
        assert len(r)==4096 and [x['trial'] for x in r]==list(range(4096))
        a=np.array([x['v'] for x in r],dtype=float)
        assert a.shape==(4096,11) and np.isfinite(a).all()
        arrays[law]=a;rows[law]=r
    return arrays,rows

def seal():
    clock('stage2 before sealing distributions')
    completion=[read(OUT/f'COMPLETE_P2_{x}.json') for x in LAWS]
    hashes=[pin(f'results/selection_matched_families_20261028/generated/P2_{law}{suffix}') for law in LAWS for suffix in ['.jsonl','_VALIDATION.json','_CHECKS.json']]
    assert all(x['plants']==4096 and x['all_exact_decryptions'] for x in completion)
    put(OUT/'STAGE2_SEAL.json',dict(P1_plants=0,P2_plants=45056,P2_decoded_characters=sum(x['decoded_characters'] for x in completion),
        all_checks_pass=True,protocol=pin('results/selection_matched_families_20261028/PROTOCOL.json'),
        allocation_clarification=pin('results/selection_matched_families_20261028/P2_ALLOCATION_CLARIFICATION.json'),
        files=hashes,completion=completion,clock=clock('stage2 seal checkpoint; no Eye family scores computed')))

def validate():
    assert (OUT/'STAGE2_SEAL.json').exists()
    clock('stage3 before validation')
    arrays,_=load_all();models={law:Primary(a) for law,a in arrays.items()}
    cases=[r for law in LAWS for r in read(GEN/f'P2_{law}_VALIDATION.json')]
    power=[];control=[]
    for r in sorted(cases,key=lambda r:(r['kind'],r['case_index'])):
        x=[r['v'][0],r['v'][4]]
        ranks={law:float(m.score(x)[0]) for law,m in models.items()}
        own=ranks[r['true_law']]
        row=dict(prior='P2',case_index=r['case_index'],true_law=r['true_law'],source=r['book'],
                 raw_p=own,corrected_p=min(1,22*own),all_law_raw_p=ranks)
        if r['kind']=='power':
            other=float(np.median([v for k,v in ranks.items() if k!=r['true_law']]))
            row.update(other_median=other,success=own>other);power.append(row)
        else:
            row.update(false_rejection=own<.05,corrected_rejection=min(1,22*own)<.05);control.append(row)
    assert len(power)==18 and len(control)==40
    ps=sum(x['success'] for x in power);fr=sum(x['false_rejection'] for x in control)
    put(OUT/'VALIDATION.json',dict(status='INCOMPLETE / DOES NOT PASS',passed=False,
        reason='P1 is source-impossible under required disjoint draws; 18/36 power and40/80 control cases are unavailable. Measured P2-only rates cannot certify the requested full two-prior validation. No tuning or substitutions.',
        power_requested=36,power_measured=18,power_missing=18,power_successes=ps,power_measured_rate=ps/18,
        control_requested=80,control_measured=40,control_missing=40,false_rejections=fr,false_rejection_measured_rate=fr/40,
        corrected_rejections=sum(x['corrected_rejection'] for x in control),power=power,controls=control,
        clock=clock('stage3 validation checkpoint')))
    print(json.dumps(dict(power=f'{ps}/18 measured;18missing',false_rejection=f'{fr}/40 measured;40missing',passed=False)))

def score():
    assert (OUT/'VALIDATION.json').exists() and not (OUT/'EYE_SCORES.json').exists()
    clock('stage4 before single saved Eye family scoring')
    arrays,rows=load_all()
    old=read(ROOT/'results/idea_marathon_5_20261028/OBSERVED_STATS.json')
    # No detection or raw input access: use only the saved selected arrows.
    js="const P=require('./scripts/selection_matched_families_plants_20261028.cjs');const fs=require('fs');const H=JSON.parse(fs.readFileSync('results/idea_marathon_5_20261028/OBSERVED_REPLAY.json')).canonical;process.stdout.write(JSON.stringify(P.rotation(H)));"
    f3=json.loads(subprocess.check_output(['node','--v8-pool-size=1','-e',js],cwd=ROOT,text=True))
    observed=[old['s1']['total'],old['s1']['extra'],old['s1']['extra5'],old['s1']['max_offsets'],
              old['g']['timed_closures'],old['g']['off_time_agreements'],old['r']['R4'],*f3]
    out=[]
    for law in LAWS:
        a=arrays[law];m=Primary(a);raw=float(m.score([observed[0],observed[4]])[0]);adj=min(1,22*raw)
        secondary={}
        for k,name in enumerate(NAMES):
            x=a[:,k];v=float(observed[k]);q=np.quantile(x,[.025,.5,.975])
            secondary[name]=dict(observed=v,mean=float(x.mean()),q025=float(q[0]),median=float(q[1]),q975=float(q[2]),
                lower_inclusive_rank=(1+int((x<=v).sum()))/4097,upper_inclusive_rank=(1+int((x>=v).sum()))/4097)
        matching=np.minimum(1,22*m.score(a[:,[0,4]]))>=.05
        result=dict(law=law,prior='P2',raw_primary_p=raw,corrected_primary_p=adj,
            primary_rank_numerator=round(raw*3585),primary_rank_denominator=3585,
            descriptive_classification='compatible' if adj>=.05 else 'disfavored',
            formal_family_exclusion=False,secondary=secondary,matching_plants=int(matching.sum()),
            exact_passage_closure_matches=int(((a[:,0]==observed[0])&(a[:,4]==observed[4])).sum()),
            distribution=pin(f'results/selection_matched_families_20261028/generated/P2_{law}.jsonl'))
        out.append(result)
        put(GEN/f'P2_{law}_MATCHING.json',dict(trials=[r['trial'] for r,yes in zip(rows[law],matching) if yes]))
    put(OUT/'EYE_SCORES.json',dict(observed=dict(zip(NAMES,observed)),P1='UNAVAILABLE for all11laws; no classification or p-value',
        P2=out,Bonferroni_M=22,raw_Eye_reads=0,raw_Eye_hashes=0,saved_window_detection_reruns=0,
        saved_Eye_score_passes=1,selection_matched_F3='All18saved detected maps; one shift per selected map. Old fixed-A-E vector is not substituted.',
        interpretation='Descriptive only: full validation incomplete and P2 slot-allocation clarification disclosed. P1 is unknown for every law; no law is singled out or excluded overall.',
        clock=clock('stage4 single saved Eye scoring checkpoint')))
    for r in out:
        print(json.dumps(dict(law=r['law'],status=r['descriptive_classification'],p=r['corrected_primary_p'],
             median_passage=r['secondary']['passages']['median'],median_closure=r['secondary']['closures']['median'])))

if __name__=='__main__':
    import sys
    {'seal':seal,'validate':validate,'score':score}[sys.argv[1]]()
