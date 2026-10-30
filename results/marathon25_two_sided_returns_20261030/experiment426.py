from study426 import *

def injection426():
    clock('before injected397 control')
    raw=json.loads((ROOT/'results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json').read_text());cases=[x for x in raw['cases'] if x['N']==83]
    import random
    qq=[]
    for i in range(8):
        v=cases[i%2];r=random.Random(426400000+i);alpha=r.randrange(1,83);beta=r.randrange(83)
        k=dict(v['key'],deck=[(alpha*x+beta)%83 for x in range(83)],S=v['key']['Q'],id='K0',H=0);pt=v['plaintext'];S=[]
        for text in pt:
            d=k['deck'][:];out=[]
            for a in text:out.append(d[k['read'][a]]);d=[d[x] for x in k['actions'][a]]
            S.append(out)
        qq.append(dict(id='I397',trial=426400000+i,key=k,pt=pt,S=S))
    p=GEN/'injected397_packets.jsonl';stream(p,qq);ss=[]
    for q in rows(p):
        chars=verify(q);s=C.lag_count(q['S']);assert s['S2']==66 and s['E8']==0
        # This is the pre-existing physical three-body witness, never nine-body floor power.
        ss.append(dict(trial=q['trial'],E8=s['E8'],S2=s['S2'],support=min(len(set(s[2:])) for s in q['S']),characters=chars))
    sp=GEN/'injected397_scores.jsonl';stream(sp,ss)
    return dict(n=8,E8=statistics.median(s['E8'] for s in ss),S2=statistics.median(s['S2'] for s in ss),support=32,physical=True,scope='Correlated affine relabellings of the supplied three-body397 witness; instrument response only, no natural-nine-body floor credit.',pins=[pin(p),pin(sp)])

def bootstrap426(ss,arms,tag):
    import numpy as np
    clock(tag+' before2000 whole-group bootstrap')
    trials=sorted({s['trial'] for s in ss});by={(s['id'],s['trial']):s for s in ss};en=[j for j,t in enumerate(trials) if by['K0',t]['language']=='en'];fi=[j for j,t in enumerate(trials) if by['K0',t]['language']=='fi'];assert len(en)==len(fi)
    seed=426300000+(tag=='main');r=np.random.default_rng(seed);ix=np.concatenate([r.choice(en,(2000,len(en))),r.choice(fi,(2000,len(fi)))],axis=1)
    ip=GEN/(tag+'_bootstrap_indices.jsonl');stream(ip,ix.tolist());out={};reps={}
    for a in [a+s for a in ['K0']+arms for s in ('','_NULL')]:
        out[a]={};reps[a]={}
        for k in ['E8','S2','b','bc',*MARGINALS,*FLOORS,'joint','triangle_failures']:
            v=[by[a,t][k] for t in trials]
            if any(x is None for x in v):out[a][k]=dict(missing=True);continue
            fun=np.mean if k=='joint' else np.median;v=np.array(v,dtype=float);rep=fun(v[ix],axis=1);reps[a][k]=rep
            out[a][k]=dict(estimate=float(fun(v)),bootstrap95=np.quantile(rep,[.025,.975]).tolist())
    paired={}
    for a,b in [(a,'K0') for a in arms]+[(a,a+'_NULL') for a in ['K0']+arms]:
        paired[a+'_minus_'+b]={k:dict(estimate=out[a][k]['estimate']-out[b][k]['estimate'],bootstrap95=np.quantile(reps[a][k]-reps[b][k],[.025,.975]).tolist()) for k in reps[a] if k in reps[b]}
    z=dict(resamples=2000,seed=seed,unit='Matched whole group, resample EN/FI separately with common indices across all arms and nulls.',indices=pin(ip),metrics=out,paired=paired)
    save(tag.upper()+'_BOOTSTRAP.json',z);return z,ix,by,trials

def factorial426(by,trials,ix):
    import numpy as np
    d=read('DESIGN.json');table={};powers={}
    for f in d['families']:
        table[f]={a[-2:]:{k:statistics.median(by[a,t][k] for t in trials) for k in ['E8','S2','triangle_agreements']} for a in d['levels'] if a.startswith(f) and a!='OR0'}
        effects={}
        for dial,own,other,scale,crossscale,plus,minus in [('A','S2','E8',66,.227,['10','11'],['00','01']),('B','E8','S2',.227,66,['01','11'],['00','10'])]:
            e={}
            for metric in ['S2','E8']:
                v=np.array([sum(by[f+c,t][metric] for c in plus)/2-sum(by[f+c,t][metric] for c in minus)/2 for t in trials]);rep=np.mean(v[ix],axis=1)
                e[metric]=dict(estimate=float(np.mean(v)),bootstrap95=np.quantile(rep,[.025,.975]).tolist(),paired_group_effects=v.tolist())
            target=e[own];excluded=target['bootstrap95'][0]>0 or target['bootstrap95'][1]<0;own_normal=abs(target['estimate'])/scale;cross_normal=abs(e[other]['estimate'])/crossscale
            effects[dial]=dict(target=own,effects=e,target95_excludes_zero=excluded,own_normalized_abs=own_normal,cross_normalized_abs=cross_normal,cross_less_than_half=cross_normal<.5*own_normal,separable=bool(excluded and cross_normal<.5*own_normal))
        powers[f]=dict(dials=effects,separable=any(q['separable'] for q in effects.values()))
    save('DIAL_TABLE.json',dict(cells=table,effects=powers,units='Cells are group medians. Effects are means of paired within-group factorial contrasts, averaged equally over the other dial; shared language-stratified whole-group bootstrap95. S2/66 and E8/.227 normalize cross-target magnitude. At least one of A or B must meet the rule.'))
    return powers

def export426(ss,name):
    import csv
    fields=['id','trial','language','control','S2','E8','b','bc',*MARGINALS,*FLOORS,'triangle_failures','joint','doubles','counts','max_triangle_overlap','closure_status']
    with (OUT/(name.upper()+'_CASES.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ss)

def equal_partition(qs,name):
    cells={};case=[]
    for q in qs:
        if q['control']:continue
        counts=dict(equal_hits=0,unequal_hits=0,equal_opportunities=0,unequal_opportunities=0)
        for i,j in itertools.combinations(range(9),2):
            d=C.lcp(q['S'][i],q['S'][j])
            for lag in range(1,min(33,len(q['S'][i])-d,len(q['S'][j])-d)):
                t=d+lag;equal=q['pt'][i][t]==q['pt'][j][t];prefix='equal' if equal else 'unequal';counts[prefix+'_opportunities']+=1;counts[prefix+'_hits']+=q['S'][i][t]==q['S'][j][t]
        assert counts['equal_hits']+counts['unequal_hits']==C.lag_count(q['S'])['S2']
        case.append(dict(id=q['id'],trial=q['trial'],**counts));cells.setdefault(q['id'],[]).append(counts)
    save(name.upper()+'_EQUAL_TOKEN.json',dict(cells={a:{k:dict(median=statistics.median(c[k] for c in cs),pooled=sum(c[k] for c in cs)) for k in cs[0]} for a,cs in cells.items()},cases=case,scope='Partition of same-clock S2 positions by supplied planted-token equality, not recovered words or source provenance.'))

def pilot_decision(controls,separable,eligible):
    if not all(controls.values()):return 'FAILED_CONTROL'
    if not separable or not eligible:return 'PILOT_STOP'
    return 'PILOT_COMPLETE'

def branch_control():
    # Additional real pilot-decision fault injection; uses stage0 serialized fixtures.
    clock('before fullsize automatic-decision branch control')
    branches={}
    for name,ctrl,seps,selected in [('FAILED_CONTROL',dict(injected=False,baseline=True,endpoint=True),True,['TEST']),('PILOT_STOP',dict(injected=True,baseline=True,endpoint=True),False,[]),('PILOT_COMPLETE',dict(injected=True,baseline=True,endpoint=True),True,['TEST'])]:
        assert pilot_decision(ctrl,seps,selected)==name;branches[name]='PASS'
    for name in ['HITS_CORNER','PARTIAL','NONE']:
        f=rows(GEN/(name+'_fixture.jsonl'));z=finalizer(f,['TEST'],True);v=verdict426(z,['TEST']);assert v['verdict']==name
        b=json.loads(json.dumps(dict(verdict=v,main=z)));assert name in render426(b)
        branches[name]='PASS'
    save('AUTOMATIC_BRANCH_CONTROL.json',dict(status='PASS',before_fullsize_draw=True,branches=branches,existing_serialized_score_fixtures_replayed=True))

def pilot():
    start=clock('Stage2 before calibrated pilot');checkpins();checkpins('SAMPLER_SEAL.json');branch_control();design=read('DESIGN.json');arms=[a for a in design['levels'] if a!='K0']
    save('EXECUTION_SEAL.json',dict(before_draw=True,pins=[pin(OUT/n) for n in ['experiment426.py','PROTOCOL.json','DESIGN.json','AUTOMATIC_BRANCH_CONTROL.json']]))
    z,ss,qs=stage426('pilot',426100000,8,arms,2500);export426(ss,'pilot');equal_partition(qs,'pilot');boot,ix,by,trials=bootstrap426(ss,arms,'pilot');powers=factorial426(by,trials,ix);inj=injection426()
    c=z['cells'];checks=dict(injected397=inj['E8']<=.30,K0_E8=.23<=c['K0']['E8']['median']<=.57,OR0_minus_K0_S2=c['OR0']['S2']['median']-c['K0']['S2']['median']>150)
    any_separable=any(p['separable'] for p in powers.values());selected=[];screen={}
    for family in design['families']:
        eligible=[]
        for cell0 in ['00','01','10','11']:
            a=family+cell0;q=c[a];conditions=dict(E8=q['E8']['median'] is not None and q['E8']['median']<=.30,S2=q['S2']['median']<=150,triangle=q['floor_hits']['triangle_agreements']>=3,separable_family=powers[family]['separable'])
            screen[a]=dict(pass_=all(conditions.values()),checks=conditions)
            if all(conditions.values()):eligible.append(a)
        if eligible:
            eligible.sort(key=lambda a:(abs(c[a]['S2']['median']-66)/66+abs(c[a]['E8']['median']-.227)/.227,a));selected.append(eligible[0])
    state=pilot_decision(checks,any_separable,selected)
    elapsed=clock('Stage2 before doubled forecast')-start;packets=2*32*(len(selected)+1);forecast=2*elapsed/len(qs)*packets+180
    fit=forecast<min(4200,CAP-clock('Stage2 forecast remaining')-1200)
    if state=='PILOT_COMPLETE' and not fit:state='PILOT_STOP'
    power=dict(pass_=all(checks.values()) and any_separable,calibrated_controls=checks,any_separable=any_separable,K0_E8=c['K0']['E8']['median'],OR0_minus_K0_S2=c['OR0']['S2']['median']-c['K0']['S2']['median'],injected397=inj,family_separability={f:p['separable'] for f,p in powers.items()},eight_group_floors_descriptive_only=True)
    save('POWER.json',power);save('SELECTION.json',dict(selected=selected if state=='PILOT_COMPLETE' else [],eligible_ignoring_controls=selected,screen=screen,pilot_seconds=elapsed,forecast_doubled_seconds=forecast,forecast_fits=fit,full_pipeline_planned_main_packets=packets))
    reason=('Calibrated control failed: '+', '.join(k for k,v in checks.items() if not v)) if not all(checks.values()) else ('No family has a separated target dial with less than half normalized cross-target movement.' if not any_separable else 'No cell passes all frozen pilot advancement rules.' if not selected else 'Doubled full-pipeline forecast exceeds the available budget.' if not fit else 'Calibrated controls, separable dial and frozen advancement criteria pass.')
    save('VERDICT.json',dict(verdict=state,reason=reason,main_not_run=reason if state!='PILOT_COMPLETE' else 'Pending selected fresh cohort.',readable=False,next='Test a read-bank-aware transport prior that controls agreement-set exposure, with fresh synthetic groups and the same paired nulls.'))
    report426();save('STAGE2_COMPLETE.json',dict(status='PASS',scientific_state=state,charged_seconds=clock('Stage2 complete')));assert clock('Stage2 limit check')-start<=3000

def main_stage():
    start=clock('Stage3 before fresh main');sel=read('SELECTION.json');assert sel['selected'] and read('VERDICT.json')['verdict']=='PILOT_COMPLETE';checkpins();checkpins('SAMPLER_SEAL.json');checkpins('EXECUTION_SEAL.json')
    arms=sel['selected'];save('MAIN_FREEZE.json',dict(before_draw=True,selection=pin(OUT/'SELECTION.json'),execution=pin(OUT/'EXECUTION_SEAL.json')))
    z,ss,qs=stage426('main',426200000,32,arms,3900);export426(ss,'main');equal_partition(qs,'main');bootstrap426(ss,arms,'main')
    save('VERDICT.json',dict(verdict=z['verdict'],reason='Fresh32-group main and2,000 whole-group bootstrap complete under frozen settings.',gates=z['gates'],hits=z['hits'],partial=z['partial'],readable=False,next='Independently replicate the closest two-dial fixed-action key prior on new public source groups.'))
    report426();save('STAGE3_COMPLETE.json',dict(status='PASS',charged_seconds=clock('Stage3 complete')));assert clock('Stage3 limit check')-start<=4200

if __name__=='__main__':
    try:os.nice(10)
    except OSError:pass
    if sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='main':main_stage()
    else:raise ValueError(sys.argv[1])
