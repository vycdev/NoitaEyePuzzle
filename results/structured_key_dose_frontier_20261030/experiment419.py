from study419 import *
from control419 import verdict
from report419 import render

def injection():
    clock('before injected397 control')
    raw=json.loads((ROOT/'results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json').read_text());cases=[x for x in raw['cases'] if x['N']==83]
    import random
    qq=[];ss=[]
    for i in range(8):
        v=cases[i%2];r=random.Random(419400000+i);a=r.randrange(1,83);b=r.randrange(83)
        k=dict(v['key'],deck=[(a*x+b)%83 for x in range(83)],S=v['key']['Q'],id='K0',H=0)
        pt=v['plaintext'];S=[]
        for text in pt:
            d=k['deck'][:];c=[]
            for t in text:c.append(d[k['read'][t]]);d=[d[x] for x in k['actions'][t]]
            S.append(c)
        q=dict(id='I397',trial=419400000+i,key=k,pt=pt,S=S);qq.append(q)
    p=GEN/'injected397_packets.jsonl';stream(p,qq)
    for q in rows(p):
        verify(q);z=C.lag_count(q['S']);assert z['S2']==66 and z['E8']==0
        ss.append(dict(trial=q['trial'],E8=z['E8'],S2=z['S2'],support=min(len(set(s[2:])) for s in q['S'])))
    stream(GEN/'injected397_scores.jsonl',ss)
    return dict(n=8,E8=statistics.median(s['E8'] for s in ss),S2=statistics.median(s['S2'] for s in ss),support=32,physical=True,scope='Correlated affine relabellings of the committed three-body witness; instrument response only, no natural-nine-body power credit.',pins=[pin(p),pin(GEN/'injected397_scores.jsonl')])

def boot(ss,arms,tag):
    import numpy as np
    clock(tag+' before2000 stratified whole-group bootstrap')
    trials=sorted({s['trial'] for s in ss});by={(s['id'],s['trial']):s for s in ss};en=[j for j,t in enumerate(trials) if by['K0',t]['language']=='en'];fi=[j for j,t in enumerate(trials) if by['K0',t]['language']=='fi'];assert len(en)==len(fi)
    r=np.random.default_rng(419300000+(0 if tag=='pilot' else 1));ix=np.concatenate([r.choice(en,(2000,len(en))),r.choice(fi,(2000,len(fi)))],axis=1)
    ip=GEN/(tag+'_bootstrap_indices.jsonl');stream(ip,ix.tolist());out={};reps={}
    for a in [a+s for a in ['K0']+arms for s in ('','_NULL')]:
        out[a]={};reps[a]={}
        for k in ['E8','S2','b','bc',*MARGINALS,*FLOORS,'joint','triangle_failures']:
            v=[by[a,t][k] for t in trials]
            if any(x is None for x in v):out[a][k]=dict(missing=True);continue
            fun=np.sum if k=='joint' else np.median;v=np.array(v,dtype=float);rep=fun(v[ix],axis=1);reps[a][k]=rep
            out[a][k]=dict(estimate=float(fun(v)),bootstrap95=np.quantile(rep,[.025,.975]).tolist())
    paired={}
    for a,b in [(a,'K0') for a in arms]+[(a,a+'_NULL') for a in ['K0']+arms]:
        paired[a+'_minus_'+b]={k:dict(estimate=out[a][k]['estimate']-out[b][k]['estimate'],bootstrap95=np.quantile(reps[a][k]-reps[b][k],[.025,.975]).tolist()) for k in reps[a] if k in reps[b]}
    z=dict(resamples=2000,seed=419300000+(0 if tag=='pilot' else 1),unit='Matched whole group, resample EN and FI separately with common indices across all arms and nulls.',indices=pin(ip),metrics=out,paired=paired)
    save(tag.upper()+'_BOOTSTRAP.json',z);return z

def export_cases(ss,name):
    import csv
    fields=['id','trial','language','control','S2','E8','b','bc',*MARGINALS,*FLOORS,'triangle_failures','joint','doubles','counts','max_triangle_overlap','closure_status']
    with (OUT/(name.upper()+'_CASES.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ss)

def interpolate(z):
    out={};design=read('DESIGN.json')
    for axis,aa in design['axes'].items():
        xx=[design['levels'][a]['dose'] for a in aa];ys={k:[z['cells'][a][k]['median'] for a in aa] for k in ['E8','S2']};cross=[]
        for i in range(len(xx)-1):
            y0,y1=ys['S2'][i:i+2]
            if (y0-80)*(y1-80)<0:cross.append(xx[i]+(80-y0)/(y1-y0)*(xx[i+1]-xx[i]))
        out[axis]=dict(method='Piecewise-linear interpolation through pilot arm medians; no extrapolation. Final scaffold transition is discrete.',levels=aa,doses=xx,measured=ys,S2_crossings80=cross,monotone_E8_increasing=all(a<=b for a,b in zip(ys['E8'],ys['E8'][1:])),monotone_S2_decreasing=all(a>=b for a,b in zip(ys['S2'],ys['S2'][1:])))
    return out

def pilot():
    start=clock('Stage2 before power pilot');checkpins();checkpins('SAMPLER_SEAL.json');d=read('DESIGN.json');arms=[a for a in d['levels'] if a!='K0']
    save('EXECUTION_SEAL.json',dict(before_draw=True,pins=[pin(OUT/'experiment419.py'),pin(OUT/'PROTOCOL.json'),pin(OUT/'DESIGN.json')]))
    z,ss,qs=stage('pilot',419100000,8,arms,2800);export_cases(ss,'pilot');bb=boot(ss,arms,'pilot');inj=injection();k=z['cells']['K0'];tests={}
    for axis in d['axes']:
        diff=bb['paired'][axis+'0_minus_K0'];tests[axis]={m:dict(diff[m],separated=diff[m]['bootstrap95'][0]>0 or diff[m]['bootstrap95'][1]<0) for m in ['E8','S2']}
    checks=dict(K0_E8=.23<=k['E8']['median']<=.57,K0_joint=k['joint']>=2,injected397=inj['E8']<=.30,endpoint_separation=all(v['separated'] for a in tests.values() for v in a.values()))
    power=dict(pass_=all(checks.values()),checks=checks,K0_E8=k['E8']['median'],K0_joint=k['joint'],injected397=inj,endpoints=tests);save('POWER.json',power)
    eligible=[];screen={}
    for a in arms:
        c=z['cells'][a];diff=bb['paired'][a+'_minus_'+a+'_NULL']['E8'];tests0=dict(E8=c['E8']['median'] is not None and c['E8']['median']<=.30,S2=c['S2']['median']<=150,triangle=c['floor_hits']['triangle_agreements']>=3,below_own_null=diff['bootstrap95'][1]<0)
        screen[a]=dict(pass_=all(tests0.values()),checks=tests0,arm_minus_null_E8=diff)
        if all(tests0.values()):eligible.append(a)
    eligible.sort(key=lambda a:(abs(z['cells'][a]['S2']['median']-66)/66+abs(z['cells'][a]['E8']['median']-.227)/.227,a))
    selected=eligible[:3] if power['pass_'] else []
    save('SELECTION.json',dict(selected=selected,eligible_ignoring_power=eligible,power_pass=power['pass_'],screen=screen,reason='Frozen E8≤.30,S2≤150,triangle hits≥3/8 and upper paired95 arm-minus-null E8<0. At most3, sorted by frozen normalized distance. Mandatory power failure forbids main.'))
    save('INTERPOLATION.json',interpolate(z))
    if not power['pass_']:
        reason='Mandatory pilot power failed: '+', '.join(k for k,v in checks.items() if not v)+'. Main is forbidden.';ver='PILOT_STOP'
    elif not selected:reason='Power passed, but no level met every frozen advancement condition. No main draw.';ver='PILOT_STOP'
    else:reason='Power passed and frozen levels selected for32 fresh groups.';ver='PILOT_COMPLETE'
    save('VERDICT.json',dict(verdict=ver,reason=reason,readable=False,next='Test a smaller non-anchor action-contamination dose on fresh synthetic groups, keeping the ring scaffold and measuring equal-token read-bank agreement.'))
    assert clock('Stage2 complete')-start<=3000

def main_stage():
    start=clock('Stage3 before fresh main');sel=read('SELECTION.json');assert sel['power_pass'] and sel['selected'];checkpins();checkpins('SAMPLER_SEAL.json');checkpins('EXECUTION_SEAL.json')
    arms=sel['selected'];save('MAIN_FREEZE.json',dict(before_draw=True,selection=pin(OUT/'SELECTION.json'),execution=pin(OUT/'EXECUTION_SEAL.json')))
    z,ss,qs=stage('main',419200000,32,arms,3900);z.update(verdict(z['cells'],arms));save('MAIN.json',z);export_cases(ss,'main');boot(ss,arms,'main')
    save('VERDICT.json',dict(verdict=z['verdict'],reason='Frozen32-group main and2000 language-stratified whole-group bootstrap complete.',gates=z['gates'],readable=False,next='Independently replicate the closest dose on new public books while keeping its key prior, source factory and matched-null rule fixed.'))
    assert clock('Stage3 complete')-start<=4200

def bundle():
    b=dict(verdict=read('VERDICT.json'),design=read('DESIGN.json'),anatomy_text=(OUT/'ANATOMY.md').read_text(),rehearsal=read('REHEARSAL.json'))
    for n in ['pilot','main','power','selection','interpolation','placement']:
        if (OUT/(n.upper()+'.json')).exists():b[n]=read(n.upper()+'.json')
    return b

def report():
    b=bundle();text=render(b);p=ROOT/'notes/STRUCTURED_KEY_DOSE_FRONTIER_20261030.md';p.write_text(text);assert text==render(json.loads(json.dumps(b)))
    save('REPORT_VALIDATION.json',dict(status='PASS',pure_renderer=True,report=pin(p)))
if __name__=='__main__':
    try:os.nice(10)
    except OSError:pass
    if sys.argv[1]=='pilot':pilot();report()
    elif sys.argv[1]=='main':main_stage();report()
    elif sys.argv[1]=='report':report()
    else:raise ValueError(sys.argv[1])
