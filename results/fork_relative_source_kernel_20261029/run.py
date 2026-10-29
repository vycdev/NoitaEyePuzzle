"""Freeze -> S0 split fit -> seal all external forecasts -> evaluate once."""
from common import *
from kernel import history,design,probability,fit,forecast
from measure import measure
from collections import Counter,defaultdict
import csv
import numpy as np

def baseline_packets():
    for study,path in [('229',S0),('234',S234)]:
        for q in rows(path):
            if (study=='229' and q['id']=='TB3-S0' and not q.get('control',False)) or (study=='234' and q['id']=='TB3'):
                yield study,q

def split(qs):
    buckets=defaultdict(list)
    for study,q in qs:buckets[(study,q['language'])].append((study,q))
    assignment={};groups=[]
    for stratum,items in sorted(buckets.items()):
        items.sort(key=lambda v:sha(canonical([260000000,v[0],v[1]['trial']]).encode()))
        assert len(items)%2==0
        for i,(study,q) in enumerate(items):
            group=study+':'+str(q['trial']);assert group not in assignment
            arm='train' if i<len(items)//2 else 'heldout';assignment[group]=arm
            # Exclude irrelevant metadata when identifying identical physical keys.
            kh=sha(canonical({k:q['key'][k] for k in ['deck','read','actions']}).encode());ph=sha(canonical(q['pt']).encode())
            groups.append(dict(group=group,study=study,trial=q['trial'],language=q['language'],book=q['book']['id'],split=arm,key_sha256=kh,plaintext_sha256=ph))
    for tag in ['key_sha256','plaintext_sha256']:
        assert {r[tag] for r in groups if r['split']=='train'}.isdisjoint({r[tag] for r in groups if r['split']=='heldout'}),tag
    assert len(groups)==288 and len([r for r in groups if r['split']=='train'])==144
    save('GROUP_SPLIT.json',dict(status='FROZEN',groups=groups,counts=dict(Counter(r['study']+':'+r['language']+':'+r['split'] for r in groups)),no_identical_key_or_source_across_split=True))
    return assignment

def checks():
    # Fork and count clocks: fork is1; histories lag1..4 have jpre1,2,2,3.
    pt=[[0,0,0,1,1,0],[0,1,1,1,0,0]];rs=history(pt)
    assert [r['j_pre'] for r in rs]==[1,2,2,3]
    assert [r['j_current'] for r in rs]==[2,2,3,3]
    assert [r['gap'] for r in rs]==[0,1,0,1]
    assert history([[0,0],[1,0]])==[] and history([[0,0],[0,0]])==[]
    X=design(rs);b=np.array(read('PROTOCOL.json')['initial'],dtype=float);p,D=probability(X,b,True);error=0
    for j in range(6):
        plus=b.copy();minus=b.copy();plus[j]+=1e-5;minus[j]-=1e-5
        error=max(error,float(np.max(abs((probability(X,plus)-probability(X,minus))/2e-5-D[:,j]))))
    assert error<1e-8
    save('PRECHECK.json',dict(status='PASS',clock_fixtures=4,analytic_probability_derivative_max_error=error,no_output_or_key_in_forecast_interface=True))

def fit_stage():
    clock('Stage1 before training split and physical histories')
    try:os.nice(10);priority='nice +10'
    except OSError as e:priority='nice +10 denied: '+str(e)
    checks();qs=list(baseline_packets());assignment=split(qs);training=[];meta=[];allc=Counter()
    with (GEN/'s0_opportunities.jsonl').open('x') as f:
        for k,(study,q) in enumerate(qs):
            group=study+':'+str(q['trial']);rr,obs,cc=measure(q);allc.update(cc)
            for r in rr:r.update(group=group,study=study,split=assignment[group],language=q['language'])
            for r in rr:f.write(json.dumps(r,separators=(',',':'))+'\n')
            if assignment[group]=='train':training.extend(rr)
            meta.append(dict(group=group,study=study,trial=q['trial'],language=q['language'],split=assignment[group],observed=obs))
            if (k+1)%64==0:clock('Stage1 S0 histories '+str(k+1)+'/288')
    clock('Stage1 before single frozen model fit')
    model=fit(training);model.update(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol_sha256=sha((OUT/'PROTOCOL.json').read_bytes()),priority=priority)
    save('MODEL_FREEZE.json',model);(OUT/'MODEL_FREEZE.sha256').write_text(sha((OUT/'MODEL_FREEZE.json').read_bytes())+'\n')
    beta=model['coefficients']
    for (_,q),m in zip(qs,meta):m['predicted']=forecast(q['pt'],beta)
    save('generated/s0_packet_predictions.json',meta)
    save('S0_REPLAY.json',dict(status='PASS',packets=len(qs),counts=dict(allc),opportunities=len(qs)*1152,priority=priority))
    clock('Stage1 model frozen and heldout forecasts checkpoint')

def seal_external():
    clock('Stage1 before prospective saved-cell forecast seal')
    beta=read('MODEL_FREEZE.json')['coefficients'];pred=[];seen=set()
    for q in rows(GRID):
        if q['arm']!='candidate':continue
        ident=(q['cell']['id'],q['trial']);assert ident not in seen;seen.add(ident)
        pred.append(dict(cell=q['cell']['id'],trial=q['trial'],index=q['index'],language=q['language'],predicted=forecast(q['pt'],beta)))
    assert len(pred)==448 and len(set(r['cell'] for r in pred))==28
    save('generated/external_predictions.json',pred)
    save('PREDICTION_SEAL.json',dict(status='SEALED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),model=pin(OUT/'MODEL_FREEZE.json'),protocol=pin(OUT/'PROTOCOL.json'),predictions=pin(GEN/'external_predictions.json'),external_outcomes_aggregated=False,qualification='Saved packets and historical cell aggregates exist; forecast order is prospective to this fitted kernel, not a new blind trial.'))
    clock('Stage1 all28-cell forecasts sealed checkpoint')

def prediction_summary(ms):
    out=dict(n=len(ms))
    for k in ['S2','E8']:
        obs=dist([m['observed'][k] for m in ms]);pred=dist([m['predicted'][k] for m in ms]);d=[m['predicted'][k]-m['observed'][k] for m in ms if m['observed'][k] is not None]
        out[k]=dict(observed=obs,predicted=pred,packet_error=dist(d),packet_MAE=statistics.mean(abs(x) for x in d),median_error=pred['median']-obs['median'])
    out['bins']=[dict(observed=dist([m['observed']['bins'][k] for m in ms]),predicted=dist([m['predicted']['bins'][k] for m in ms])) for k in range(4)]
    out['S2_within20']=abs(out['S2']['median_error'])<=.2*out['S2']['observed']['median']
    out['E8_within05']=abs(out['E8']['median_error'])<=.05
    out['both']=out['S2_within20'] and out['E8_within05']
    return out

def diagnostics(rs):
    out=[]
    for lo,hi in [(1,4),(5,8),(9,16),(17,32)]:
        sel=[r for r in rs if lo<=r['lag']<=hi]
        for agree in [None,0,1]:
            rr=[r for r in sel if agree is None or r['agree']==agree]
            if not rr:continue
            out.append(dict(bin=[lo,hi],agree=agree,n=len(rr),return_rate=statistics.mean(r['return'] for r in rr),agreement_rate=statistics.mean(r['agree'] for r in rr),F_mean=statistics.mean(r['F'] for r in rr),F_R_mean=statistics.mean(r['F_R'] for r in rr),bank_fixed_fraction=statistics.mean(r['F_R_fraction'] for r in rr),j_pre_mean=statistics.mean(r['j_pre'] for r in rr),gap_mean=statistics.mean(r['gap'] for r in rr)))
    return out

def evaluate():
    clock('Stage1 before heldout and external outcome evaluation')
    seal=read('PREDICTION_SEAL.json')
    for x in [seal['model'],seal['protocol'],seal['predictions']]:assert pin(x['path'])==x
    meta=read('generated/s0_packet_predictions.json');s0={}
    for arm in ['train','heldout']:
        mm=[m for m in meta if m['split']==arm];s0[arm]=prediction_summary(mm)
        for study in ['229','234']:s0[arm+':'+study]=prediction_summary([m for m in mm if m['study']==study])
        for lang in ['en','fi']:s0[arm+':'+lang]=prediction_summary([m for m in mm if m['language']==lang])
    save('HELDOUT_VALIDATION.json',dict(status='DESCRIPTIVE_HELDOUT',groups=s0))
    prediction={(r['cell'],r['trial']):r for r in read('generated/external_predictions.json')};external=[];allc=Counter();ds=[]
    with (GEN/'external_opportunities.jsonl').open('x') as f:
        for q in rows(GRID):
            if q['arm']!='candidate':continue
            rr,obs,cc=measure(q);allc.update(cc);m=prediction[(q['cell']['id'],q['trial'])];m.update(cell_spec=q['cell'],observed=obs);external.append(m)
            for r in rr:r.update(cell=q['cell']['id'],trial=q['trial'],index=q['index'],language=q['language']);f.write(json.dumps(r,separators=(',',':'))+'\n')
            if q['cell']['id'] in [0,4,5,28,29]:ds.extend(rr)
            if len(external)%64==0:clock('Stage1 external measured '+str(len(external))+'/448')
    save('generated/external_evaluation.json',external)
    cells={str(c):prediction_summary([m for m in external if m['cell']==c]) for c in sorted(set(m['cell'] for m in external))}
    for c,z in cells.items():z['cell_spec']=next(m['cell_spec'] for m in external if m['cell']==int(c))
    successes=sum(z['both'] for z in cells.values());passed=successes>=22
    save('EXTERNAL_VALIDATION.json',dict(status='PASS' if passed else 'KERNEL FAIL',score=[successes,28],required=22,S2_only=sum(z['S2_within20'] for z in cells.values()),E8_only=sum(z['E8_within05'] for z in cells.values()),cells=cells))
    with (OUT/'VALIDATION.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['cell','e','L','d','observed_S2_median','predicted_S2_median','S2_relative_error','observed_E8_median','predicted_E8_median','E8_error','both_pass'])
        for c,z in cells.items():w.writerow([c,z['cell_spec']['e'],z['cell_spec']['L'],z['cell_spec']['d'],z['S2']['observed']['median'],z['S2']['predicted']['median'],z['S2']['median_error']/z['S2']['observed']['median'],z['E8']['observed']['median'],z['E8']['predicted']['median'],z['E8']['median_error'],z['both']])
    s0rows=list(rows(GEN/'s0_opportunities.jsonl'))
    save('MECHANISM.json',dict(status='DESCRIPTIVE',S0=diagnostics(s0rows),selected_external=diagnostics(ds),external_replay_counts=dict(allc),qualification='F_R is a measured bank statistic, not a predictor. Global F can gain on disagreements; conjugation alone gives no monotonic law.'))
    decision=dict(status='PASS' if passed else 'KERNEL FAIL',kernel_score=[successes,28],stage1='COMPLETE',stage2='PENDING' if passed else 'NOT_RUN: binding Stage1 kernel failure',stage3='PENDING' if passed else 'NOT_RUN: binding Stage1 kernel failure',stage4='PENDING' if passed else 'NOT_RUN: binding Stage1 kernel failure',readable_Eye_text=False,recovery_credit=0)
    save('DECISION.json',decision)
    clock('Stage1 heldout/external validation checkpoint '+decision['status'])

def drift_history_summary(q):
    rr=history(q['pt']);by=defaultdict(list)
    for r in rr:by[(r['i'],r['j'])].append(r)
    bins=[]
    for lo,hi in [(1,4),(5,8),(9,16),(17,32)]:
        r=[s for s in rr if lo<=s['lag']<=hi];bins.append(statistics.mean(s['agree'] for s in r))
    # j_current at lag32 counts all disagreements including fork and lag32.
    return dict(agreement_bins=bins,disagreements=[statistics.mean(next(r['j_current'] for r in ss if r['lag']==lag) for ss in by.values()) for lag in [8,16,32]],
        gap_bins=[statistics.mean(s['gap'] for s in rr if lo<=s['lag']<=hi) for lo,hi in [(1,4),(5,8),(9,16),(17,32)]],
        agreement_sequences={str(k):[s['agree'] for s in ss] for k,ss in by.items()})

def drift():
    clock('Stage1 before direct fork-relative drift diagnosis')
    out={}
    for stage,path,n in [('pilot',PILOT,4),('main',GRID,16)]:
        selected={}
        for q in rows(path):
            if q['arm']=='candidate' and q['cell']['L']==12:selected[(q['cell']['e'],q['cell']['d'],q['trial'])]=q
        details=[];summaries=[]
        for e in [.05,.15,.3,.5,.7]:
            changes=[]
            for (ee,d,trial),a in selected.items():
                if ee!=e or d!=0:continue
                b=selected[(e,-.5,trial)];ha,hb=drift_history_summary(a),drift_history_summary(b)
                changed=sum(ha['agreement_sequences'][k]!=hb['agreement_sequences'][k] for k in ha['agreement_sequences'])
                obs=[]
                for q in [a,b]:
                    rr=history(q['pt']);bins=[sum(q['S'][r['i']][r['t']]==q['S'][r['j']][r['t']] for r in rr if lo<=r['lag']<=hi) for lo,hi in [(1,4),(5,8),(9,16),(17,32)]]
                    obs.append(dict(bins=bins,S2=sum(bins),late_share=bins[3]/sum(bins) if sum(bins) else None))
                z=dict(e=e,trial=trial,language=a['language'],changed_pair_windows=changed,plaintext_positions_changed=sum(x!=y for aa,bb in zip(a['pt'],b['pt']) for x,y in zip(aa,bb)),agreement_bin_delta=[y-x for x,y in zip(ha['agreement_bins'],hb['agreement_bins'])],disagreement_delta=[y-x for x,y in zip(ha['disagreements'],hb['disagreements'])],gap_bin_delta=[y-x for x,y in zip(ha['gap_bins'],hb['gap_bins'])],zero=obs[0],negative=obs[1],zero_history={k:v for k,v in ha.items() if k!='agreement_sequences'},negative_history={k:v for k,v in hb.items() if k!='agreement_sequences'})
                details.append(z);changes.append(z)
            assert len(changes)==n
            summaries.append(dict(e=e,n=n,changed_windows=sum(z['changed_pair_windows'] for z in changes),pair_windows=36*n,identical_return_bin_packets=sum(z['zero']['bins']==z['negative']['bins'] for z in changes),
                agreement_zero_means=[statistics.mean(z['zero_history']['agreement_bins'][k] for z in changes) for k in range(4)],agreement_negative_means=[statistics.mean(z['negative_history']['agreement_bins'][k] for z in changes) for k in range(4)],
                agreement_bin_delta_means=[statistics.mean(z['agreement_bin_delta'][k] for z in changes) for k in range(4)],disagreement_delta_means=[statistics.mean(z['disagreement_delta'][k] for z in changes) for k in range(3)],gap_delta_means=[statistics.mean(z['gap_bin_delta'][k] for z in changes) for k in range(4)],late_share_median_delta=statistics.median(z['negative']['late_share'] for z in changes)-statistics.median(z['zero']['late_share'] for z in changes)))
        out[stage]=dict(summaries=summaries,details=details)
    save('DRIFT.json',out)
    clock('Stage1 drift diagnosis checkpoint')

if __name__=='__main__':
    action=sys.argv[1]
    {'fit':fit_stage,'seal':seal_external,'evaluate':evaluate,'drift':drift}[action]()
