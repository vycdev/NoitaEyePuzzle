"""Additive class tables, paired mechanism comparisons and held-out scoring."""
from common import *
from collections import Counter
import csv
import numpy as np
from scipy.stats import spearmanr

def allrows():return [json.loads(s) for s in (GEN/'attributions.jsonl').open()]
def mean(xs):return statistics.mean(xs) if xs else None
def csummary(zs,field,tag):
    a=[z[field].get(tag,0) for z in zs]
    return dict(mean=mean(a),total=sum(a),**dist(a))
def correlation(spans):
    x=[s['entry_disturbed'] for s in spans];y=[sum(s['returns'])/s['length'] for s in spans]
    rho=float(spearmanr(x,y).statistic) if len(set(x))>1 and len(set(y))>1 else None
    return dict(spans=len(spans),rho=rho,entry_disturbed=dist(x),mean_entry=mean(x),
                return_fraction=dist(y),pooled_return_fraction=sum(sum(s['returns']) for s in spans)/sum(s['length'] for s in spans) if spans else None,
                scope='Descriptive, dependent overlapping spans; no iid significance claim.')
def cell(zs):
    tags=[r+'|'+c for r in RELATIONS for c in COPY_CLASSES]
    out=dict(n=len(zs),S2=dist([z['S2'] for z in zs]),mean_S2=mean([z['S2'] for z in zs]),
             E8=dist([z['E8'] for z in zs]),b=dist([z['b'] for z in zs]),
             classes={},BE3={},spans={})
    for tag in tags:
        d={k:csummary(zs,k,tag) for k in ['counts','early','last_eighth','b_pairs']}
        d['b_weighted']=dist([z['b_scale']*z['b_pairs'].get(tag,0) for z in zs])
        d['b_weighted']['mean']=mean([z['b_scale']*z['b_pairs'].get(tag,0) for z in zs])
        d['E8_fraction']=dist([z['early'].get(tag,0)/z['S2'] if z['S2'] else None for z in zs])
        out['classes'][tag]=d
    assert abs(sum(d['counts']['mean'] for d in out['classes'].values())-out['mean_S2'])<1e-10
    assert all(sum(z['b_pairs'].values())==z['b_pair_total'] for z in zs)
    for label,pred in [('neither',lambda e:not e['be_i'] and not e['be_j']),('one',lambda e:e['be_i']!=e['be_j']),('both',lambda e:e['be_i'] and e['be_j']),('overwritten_copy',lambda e:e['be_overwrote_copy_i'] or e['be_overwrote_copy_j'])]:
        a=[sum(pred(e) for e in z['events']) for z in zs];out['BE3'][label]=dict(mean=mean(a),**dist(a))
    spans=[s for z in zs for s in z['spans']]
    out['spans']['all']=correlation(spans)
    out['spans']['zero_offset']=correlation([s for s in spans if s['offset']==0])
    H=0 if zs[0]['mechanism']=='TB3' else 2
    out['spans']['entry_to_settled']=dict(H=H,eligible=sum(s['length']>H for s in spans),
        mean_entry=mean([s['entry_disturbed'] for s in spans if s['length']>H]),
        mean_after_H=mean([s['disturbed'][H] for s in spans if s['length']>H]),
        post_H_support_changes=sum(any(x!=s['disturbed'][H] for x in s['disturbed'][H:]) for s in spans if s['length']>H))
    # Background readers frequently see identical inherited source text.
    bg=[e for z in zs for e in z['eligible'] if e['copy']=='background']
    out['background_opportunities']=len(bg)
    out['background_same_letter_opportunities']=sum(e['same_letter'] for e in bg)
    out['background_same_letter_return_rate']=sum(e['relation'] is not None and e['same_letter'] for e in bg)/sum(e['same_letter'] for e in bg) if any(e['same_letter'] for e in bg) else None
    out['background_distinct_letter_return_rate']=sum(e['relation'] is not None and not e['same_letter'] for e in bg)/sum(not e['same_letter'] for e in bg) if any(not e['same_letter'] for e in bg) else None
    out['b_baseline']=zs[0]['b_baseline'];out['b_mean']=mean([z['b'] for z in zs])
    assert abs(out['b_baseline']+sum(d['b_weighted']['mean'] for d in out['classes'].values())-out['b_mean'])<1e-9
    return out

def decomposition():
    initialize();clock('Stage2 before full descriptive decomposition; law and held-out forecasts already sealed')
    zs=allrows();cells={}
    for source in ['S0','S1']:
        for control in [False,True]:
            for arm in ARMS:
                xx=[z for z in zs if z['source_level']==source and z['control']==control and z['mechanism']==arm]
                cells[arm+'-'+source+('-null' if control else '')]=cell(xx)
    rows=[]
    for name,z in cells.items():
        for tag,d in z['classes'].items():
            for measure,v in d.items():
                rows.append(dict(cell=name,relation=tag.split('|')[0],copy_class=tag.split('|')[1],measure=measure,
                                 mean=v.get('mean'),total=v.get('total'),median=v['median'],low=v['central95'][0],high=v['central95'][1]))
    with (OUT/'DECOMPOSITION.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    by={(z['mechanism'],z['source_level'],z['trial']):z for z in zs if not z['control']}
    contrasts={}
    for source in ['S0','S1']:
        for arm in ['DP2','GX']:
            a=[z for z in zs if not z['control'] and z['source_level']==source and z['mechanism']==arm]
            gaps=[];cg=[];bg=[];entry=[];settled=[];keys=[]
            for z in a:
                b=by['TB3',source,z['trial']]
                gaps.append(b['S2']-z['S2'])
                cg.append(b['counts'].get('R3|copied_aligned',0)-z['counts'].get('R3|copied_aligned',0))
                bg.append(b['counts'].get('R3|background',0)-z['counts'].get('R3|background',0))
                sb={(s['i'],s['j'],s['u'],s['v'],s['length']):s for s in b['spans']}
                for s in z['spans']:
                    t=sb[s['i'],s['j'],s['u'],s['v'],s['length']]
                    entry.append(s['entry_disturbed']-t['entry_disturbed'])
                    if s['length']>2:settled.append(s['disturbed'][2]-t['disturbed'][2])
            name=arm+'-'+source
            contrasts[name]=dict(paired_n=32,mean_S2_gap=mean(gaps),median_S2_gap=statistics.median(gaps),
                mean_copied_aligned_R3_gap=mean(cg),mean_background_R3_gap=mean(bg),
                copied_aligned_share=sum(cg)/sum(gaps) if sum(gaps) else None,
                background_share=sum(bg)/sum(gaps) if sum(gaps) else None,
                literal_copy_hypothesis_pass=sum(cg)>.5*sum(gaps),
                paired_span_entry_disturbance_difference=dist(entry),mean_entry_difference=mean(entry),
                paired_span_after2_disturbance_difference=dist(settled),mean_after2_difference=mean(settled))
    save('STAGE2_DECOMPOSITION.json',dict(status='COMPLETE',cells=cells,paired_contrasts=contrasts,
         aggregation='Class means add exactly; class medians need not. All intervals are observed central95, not confidence intervals.',
         BE3='Both flags and overwritten-copy flags retained per event in generated attributions; BE3 summaries are overlapping diagnostics, not a fifth provenance class.'))
    print(json.dumps(contrasts),flush=True)
    clock('Stage2 decomposition checkpoint COMPLETE')

def evaluation():
    initialize();clock('Stage3 before sealed forecast evaluation')
    p=json.loads((OUT/'PREDICTIONS_BEFORE_EVALUATION.json').read_text())
    assert sha((OUT/'PREDICTIONS_BEFORE_EVALUATION.json').read_bytes())==(OUT/'PREDICTIONS_BEFORE_EVALUATION.sha256').read_text().split()[0]
    c=json.loads((OUT/'STAGE2_DECOMPOSITION.json').read_text())['cells']
    protocol=json.loads((OUT/'PROTOCOL.json').read_text())['stage3'];primary_names=protocol['primary_six_heldout'];all_names=primary_names+protocol['additional_heldout']
    rows=[];summary={}
    for v in ['primary','same_input']:
        details={}
        for name in all_names:
            pred=p['cells'][name][v];obs=c[name]
            e=(pred['S2']['median']-obs['S2']['median'])/obs['S2']['median']
            d=dict(predicted_S2=pred['S2']['median'],observed_S2=obs['S2']['median'],relative_error=e,within20=abs(e)<=.2,
                   predicted_E8=pred['E8']['median'],observed_E8=obs['E8']['median'],E8_error=pred['E8']['median']-obs['E8']['median'])
            details[name]=d;rows.append(dict(variant=v,cell=name,primary_six=name in primary_names,**d))
        ordering={}
        for suffix in ['-S1','-S1-null','-S0-null']:
            a=[details[arm+suffix] for arm in ['TB3','GX','DP2']]
            ordering[suffix]=dict(predicted=a[0]['predicted_S2']>a[1]['predicted_S2']>a[2]['predicted_S2'],
                                  observed=a[0]['observed_S2']>a[1]['observed_S2']>a[2]['observed_S2'])
        hits=sum(details[name]['within20'] for name in primary_names)
        passed=hits>=5 and all(z['predicted'] and z['observed'] for k,z in ordering.items() if k!='-S0-null')
        summary[v]=dict(primary_accuracy=[hits,6],all_heldout_accuracy=[sum(d['within20'] for d in details.values()),9],ordering=ordering,pass_success_rule=passed,cells=details)
    with (OUT/'PREDICTION_VALIDATION.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    save('STAGE3_VALIDATION.json',dict(status='COMPLETE',variants=summary,stage4_authorized=summary['primary']['pass_success_rule'],
         no_refitting=True,no_gate_credit=True,scope='Conditional occupancy approximation on saved synthetic state trajectories; forecasts do not establish exact expectations under legal-key/source priors.'))
    if not summary['primary']['pass_success_rule']:
        save('STAGE4.json',dict(status='NOT_RUN binding Stage3 predictive-law failure',pilot_pairs=0,main_groups=0,
             reason='The frozen primary law did not meet both held-out median accuracy and ordering. No .5/1/2 exchange-rate plants or claimed b predictions.',
             external_blocker=False,Terra_queue_item_67='Not absorbed experimentally: conditional authorization did not open.',
             observed_vs_predicted='No fresh observations or pre-draw causal predictions exist.'))
    print(json.dumps(summary),flush=True)
    clock('Stage3 held-out evaluation checkpoint; Stage4 gated')

if __name__=='__main__':
    if sys.argv[1]=='decompose':decomposition()
    elif sys.argv[1]=='evaluate':evaluation()
    else:raise ValueError(sys.argv[1])
