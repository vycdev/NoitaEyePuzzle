from study419 import *
def injection():
    clock('Stage2 before physical397 injections')
    raw=json.loads((ROOT/'results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json').read_text());cases=[x for x in raw['cases'] if x['N']==83];packets=[]
    import random
    for i in range(8):
        v=cases[i%2];r=random.Random(419400000+i);alpha=r.randrange(1,83);beta=r.randrange(83)
        k=dict(v['key'],deck=[(alpha*x+beta)%83 for x in range(83)],S=v['key']['Q'],id='K0',H=0)
        S=[]
        for pt in v['plaintext']:
            d=k['deck'][:];s=[]
            for a in pt:s.append(d[k['read'][a]]);d=[d[j] for j in k['actions'][a]]
            S.append(s)
        packets.append(dict(id='I397',trial=419400000+i,key=k,pt=v['plaintext'],S=S,artificial_power_control=True))
    p=GEN/'injected397_packets.jsonl';stream(p,packets);scores=[]
    for q in rows(p):
        verify(q);z=C.lag_count(q['S']);assert z['E8']==0 and z['S2']==66
        scores.append(dict(id=q['id'],trial=q['trial'],E8=z['E8'],S2=z['S2'],support=min(len(set(s[2:])) for s in q['S'])))
    stream(GEN/'injected397_scores.jsonl',scores)
    return dict(n=8,median_E8=statistics.median(s['E8'] for s in scores),median_S2=statistics.median(s['S2'] for s in scores),median_support=statistics.median(s['support'] for s in scores),all_physical=True,scope='Eight affine face relabellings of the committed three-body witness; correlated equality kernels. Instrument response only, not natural-source/nine-body population power.',packets=pin(p),scores=pin(GEN/'injected397_scores.jsonl'))
def export_cases(ss,name):
    import csv
    fields=['id','trial','language','control','S2','E8','b','bc',*MARGINALS,*FLOORS,'triangle_failures','joint','doubles','counts','max_triangle_overlap','closure_status']
    with (OUT/(name.upper()+'_CASES.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ss)
def pilot():
    start=clock('Stage2 before pilot freeze');checkpins();checkpins('SAMPLER_SEAL.json')
    save('EXECUTION_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_pilot=True,pins=[pin(OUT/'run419.py'),pin(OUT/'PROTOCOL.json')]))
    z,ss,qs=stage('pilot',419100000,8,ARMS,2400);export_cases(ss,'pilot');i=injection();b=z['cells']['K0']
    ok=.38<=b['E8']['median']<=.52 and b['joint']>=2 and i['median_E8']<=.30
    power=dict(pass_=ok,baseline_E8=b['E8']['median'],baseline_joint=b['joint'],baseline_n=8,required_baseline_E8=[.38,.52],required_joint_min=2,injected397=i)
    save('POWER.json',power)
    eligible=[a for a in ARMS if z['cells'][a]['E8']['median'] is not None and z['cells'][a]['E8']['median']<=.35 and z['cells'][a]['floor_hits']['triangle_agreements']>=3]
    selected=eligible if ok else []
    save('SELECTION.json',dict(selected=selected,eligible_ignoring_power=eligible,power_pass=ok,reason='Frozen pilot median E8≤.35 and triangle-floor hits≥3/8; main prohibited if either mandatory power condition fails.'))
    if not ok:save('VERDICT.json',dict(verdict='FAILED_CONTROL',reason='The mandatory pilot baseline or injected-witness power condition failed. The task forbids main.',readable=False,next='Independently diagnose the unchanged K0 baseline’s six-floor pilot calibration on the sealed419 packets before another structured-key comparison.'))
    elif not selected:save('VERDICT.json',dict(verdict='NONE',reason='No frozen arm met both pilot advancement conditions. No main draw is authorized by this stage rule.',readable=False,next='Construct a legal structured K0 key prior that keeps natural-text read-origin windows above25 distinct faces while suppressing early relative fixed-face visits.'))
    else:save('VERDICT.json',dict(verdict='PILOT_COMPLETE',reason='Pilot power passed; the selected fixed arms await the fresh main stage.',readable=False,next='Run the frozen selected arms on the fresh32-group main cohort.'))
    assert clock('Stage2 complete')-start<=2700
def main_stage():
    start=clock('Stage3 before fresh main freeze');checkpins('EXECUTION_SEAL.json');sel=read('SELECTION.json');assert sel['power_pass'] and sel['selected']
    save('MAIN_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_main=True,selection=pin(OUT/'SELECTION.json'),protocol=pin(OUT/'PROTOCOL.json'),execution=pin(OUT/'EXECUTION_SEAL.json')))
    z,ss,qs=stage('main',419200000,32,sel['selected'],4200);export_cases(ss,'main');bootstrap(ss,sel['selected'])
    save('VERDICT.json',dict(verdict=z['verdict'],reason='The frozen32-group main and2,000 whole-group bootstraps are complete.',escape=z['escape'],partial=z['partial'],gates=z['gates'],readable=False,next='Independently replicate the best structured K0 key prior on fresh public books with the same source, late-return and six-floor gates.' if z['escape'] else 'Trace natural-source read-origin revisits and early relative fixed-face visits under the best structured K0 prior on the sealed419 packets.'))
    assert clock('Stage3 complete')-start<=4500
if __name__=='__main__':
    try:os.nice(10)
    except OSError:pass
    if sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='main':main_stage()
    else:raise ValueError(sys.argv[1])
