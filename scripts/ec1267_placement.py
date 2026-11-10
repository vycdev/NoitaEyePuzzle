"""Frozen geometry-placement pilot and conditional comparisons, no text score."""
from ec1267_plants import *

METRICS=['end_share','distinct_bodies','offset_spread','all_last_group','opening_distance','same_offset_share']
DIRECTIONS=[1,-1,-1,1,-1,1]
def enddistance(cell,ws):
    b,t=cell
    return min(min(t-w[s],w[s]+w['n']-1-t) for w in ws for i,s in (('i','s'),('j','t')) if b==w[i] and w[s]<=t<w[s]+w['n'])
def metrics(cells,ws):
    cells=list(map(tuple,cells)); k=len(cells)
    if not k:return dict(zip(METRICS,[0,0,0,0,136,0]))
    # Shared opening prefix length of each body in the public opening trie.
    opening=[24,24,24,5,9,5,20,20,20]
    return dict(end_share=sum(enddistance(c,ws)<=2 for c in cells)/k,
                distinct_bodies=len({b for b,t in cells}),
                offset_spread=max(t for b,t in cells)-min(t for b,t in cells),
                all_last_group=int(all(b in (6,7,8) for b,t in cells)),
                opening_distance=sum(abs(t-opening[b]) for b,t in cells)/k,
                same_offset_share=max(collections.Counter(t for b,t in cells).values())/k)
def freeze():
    clock('stage2_freeze_before')
    plan=dict(version='ec1267-placement-v1',statistics=METRICS,one_sided_directions=DIRECTIONS,
        definitions=dict(end_share='Fraction of selected optimum cells within 2 inclusive of ANY containing window end, zero based final cell.',distinct_bodies='Distinct selected physical bodies; small is concentration.',offset_spread='Maximum minus minimum absolute header-stripped position, not within-window offset.',all_last_group='All cells in bodies6,7,8; empty set is false.',opening_distance='Mean absolute distance from the end-state of the longest shared opening for that body.',same_offset_share='Largest multiplicity of an absolute position divided by optimum size; a single edit scores1.'),
        empty_set_values=dict(zip(METRICS,[0,0,0,0,136,0])),
        control='Fresh C0nd keys, A27 prose projected onto complete candidate-window and fixed background equalities. Exactly the Eye minimum physical changes, without replacement. Uniform arm samples all candidate-window cells not incident on fixed background. Boundary-trim arm samples cells within2 of any containing window end from the same eligible set. No resampling for detection or localisation.',
        selection='First certified exact minimum returned by the frozen deterministic single-thread SAT/core algorithm, enumerate_cap=1, independent replay. This is one optimum, not recovered edit locations. Eye ranges use all enumerated optima; primary p is the largest tail p across those Eye optima (conservative ambiguity handling; complete enumeration required).',
        pilot=dict(per_language_per_arm=20,training=10,heldout=10,pass_rule='A threshold on at least one declared statistic must classify at least8/10 heldout packets from EACH arm separately in BOTH languages, for the same statistic. Threshold trained by minimum worst-arm accuracy, then total accuracy, then lowest threshold and positive polarity. Both polarities allowed, fixed from training. Caps count incorrect.',solver_cap_seconds=15),
        main=dict(per_language_per_arm=500,seed=1267500000,solver_cap_seconds=15,one_sided_plus_one=True,ties_included=True,bonferroni=24,correction='6 statistics x 2 languages x 2 layouts, primary uniform-arm comparison. Boundary-arm tails are descriptive.',rule='Only run main for a layout passing pilot. A capped or incomplete Eye enumeration prevents a placement inference for that layout; descriptive ranges only.'),
        source_scope='Two fresh-downloaded public plays, not an unused-source or blind-recovery claim.',
        power_scope='Interior-versus-boundary location resolution, not cipher-family selection or plaintext recovery.')
    plan['frozen_code']=[pin(ROOT/'scripts'/p) for p in ('ec1267_placement.py','ec1267_model.py','ec1267_plants.py','ec1267_oracle.cpp')]
    dump('PLACEMENT_PLAN',plan);clock('stage2_frozen')
    return plan
def packet(tag,lang,arm,index,phase,minimum,cap):
    ws,c=geometry();ww=ws[:18 if tag=='S3' else 29];base=c[tag]['background']
    seed=1267200000+(phase=='main')*3000000+(tag=='U')*1000000+(lang=='fi')*100000+(arm=='boundary')*10000+index
    text,offsets=source(ww,base,lang,seed);eligible_cells=eligible(ww,base)
    opts=[c for c in eligible_cells if enddistance(c,ww)<=2] if arm=='boundary' else eligible_cells
    edits=random.Random(seed+1000).sample(opts,minimum);mut=mutate(text,edits,seed+2000);deck,moves,attempts=key(seed+3000);ct=encode(mut,deck,moves)
    inst=Instance(ct,ww,base);assert inst.oracle(edits)['close'],'PLANTED_REPAIR_REJECTED'
    fit=inst.solve(cap=cap,enumerate_cap=1,known_upper=minimum)
    selected=fit['optimal_sets'][0] if fit['optimal_sets'] else []
    if index%20==0:assert ct==physical(mut,deck,moves)
    return dict(tag=tag,language=lang,arm=arm,index=index,phase=phase,seed=seed,source_offsets=offsets,planted_edits=edits,minimum=fit['minimum'],status=fit['status'],selected=selected,metrics=metrics(selected,ww),planted_metrics=metrics(edits,ww),seconds=fit['seconds'])
def threshold(train,metric):
    values=sorted({r['metrics'][metric] for r in train});candidates=[values[0]-1]+values+[values[-1]+1]
    best=None
    for t,polarity in itertools.product(candidates,(1,-1)):
        acc={arm:sum(r['status']=='EXACT' and ((r['metrics'][metric]>=t if polarity==1 else r['metrics'][metric]<=t)==(arm=='boundary')) for r in train if r['arm']==arm) for arm in ('uniform','boundary')}
        score=(min(acc.values()),sum(acc.values()),-t,polarity)
        if best is None or score>best[0]:best=(score,t,polarity)
    return best[1:]
def pilot(plan,tags=('S3','U')):
    clock('stage2_pilot_before');allrows=[];summaries=[]
    if tags!=('S3','U') and (R/'PLACEMENT_PILOT.json').exists():
        old=read(R/'PLACEMENT_PILOT.json');allrows=[r for r in old['rows'] if r['tag'] not in tags];summaries=[r for r in old['layouts'] if r['tag'] not in tags]
    for tag in tags:
        fit=read(R/f'EYE_{tag}.json')
        if fit['minimum'] is None:continue
        rows=[]
        for lang,arm,index in itertools.product(('en','fi'),('uniform','boundary'),range(20)):
            row=packet(tag,lang,arm,index,'pilot',fit['minimum'],plan['pilot']['solver_cap_seconds']);rows.append(row);allrows.append(row)
            write(G/'placement_pilot.json',allrows)
            if index%10==9:clock('stage2_pilot_checkpoint',tag=tag,lang=lang,arm=arm,n=len(rows))
        powers=[]
        for m in METRICS:
            bylang=[]
            for lang in ('en','fi'):
                train=[r for r in rows if r['language']==lang and r['index']<10];test=[r for r in rows if r['language']==lang and r['index']>=10]
                t,p=threshold(train,m)
                acc={arm:sum(r['status']=='EXACT' and ((r['metrics'][m]>=t if p==1 else r['metrics'][m]<=t)==(arm=='boundary')) for r in test if r['arm']==arm) for arm in ('uniform','boundary')}
                bylang.append(dict(language=lang,threshold=t,polarity=p,heldout_correct=acc,passed=min(acc.values())>=8))
            powers.append(dict(metric=m,languages=bylang,passed=all(x['passed'] for x in bylang)))
        summary=dict(tag=tag,rows=len(rows),exact=sum(r['status']=='EXACT' for r in rows),metrics=powers,passed=any(x['passed'] for x in powers));summaries.append(summary)
        dump('PLACEMENT_PILOT',dict(layouts=summaries,rows=allrows));clock('stage2_pilot_selection_complete',tag=tag,passed=summary['passed'])
    clock('stage2_pilot_complete');return summaries
def main(plan,summaries):
    clock('stage2_main_before');allrows=[];results=[];ws,c=geometry()
    for summary in summaries:
        tag=summary['tag'];fit=read(R/f'EYE_{tag}.json');ww=ws[:18 if tag=='S3' else 29]
        eye_metrics=[metrics(v,ww) for v in fit['optimal_sets']]
        if not summary['passed'] or fit['enumeration']!='COMPLETE':
            results.append(dict(tag=tag,status='STOPPED_UNPOWERED' if not summary['passed'] else 'CAPPED_EYE_ENUMERATION',eye_metric_ranges={m:[min(r[m] for r in eye_metrics),max(r[m] for r in eye_metrics)] for m in METRICS},p=None));continue
        rows=[]
        for lang,arm,index in itertools.product(('en','fi'),('uniform','boundary'),range(plan['main']['per_language_per_arm'])):
            row=packet(tag,lang,arm,index,'main',fit['minimum'],plan['main']['solver_cap_seconds']);rows.append(row);allrows.append(row)
            if index%25==24:write(G/'placement_main.json',allrows);clock('stage2_main_checkpoint',tag=tag,lang=lang,arm=arm,n=len(rows))
        stats=[]
        for lang in ('en','fi'):
            for m,direction in zip(METRICS,DIRECTIONS):
                sub=[r for r in rows if r['language']==lang and r['arm']=='uniform'];eyev=[direction*r[m] for r in eye_metrics]
                # Any solver caps count in the upper tail, making p conservative.
                tail=lambda x:(1+sum(r['status']!='EXACT' or direction*r['metrics'][m]>=x for r in sub))/(1+len(sub))
                p=tail(min(eyev));stats.append(dict(language=lang,metric=m,eye_range=[min(r[m] for r in eye_metrics),max(r[m] for r in eye_metrics)],p=p,bonferroni_p=min(1,24*p)))
        results.append(dict(tag=tag,status='MEASURED',comparisons=stats,rows=len(rows),exact=sum(r['status']=='EXACT' for r in rows)))
    write(G/'placement_main.json',allrows);dump('PLACEMENT',dict(results=results,main_packets=len(allrows)));clock('stage2_complete',main_packets=len(allrows))
if __name__=='__main__':
    plan=freeze();summaries=pilot(plan);main(plan,summaries)
