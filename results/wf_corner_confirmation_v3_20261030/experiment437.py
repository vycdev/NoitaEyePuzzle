from study437 import *
from hazard437 import anatomy,summarize
import numpy as np

oldverify=verify
def verify437(q):
    if q['id'] in ['K0','OR0']:return oldverify(q)
    k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n));assert len(set(k['read']))==len(k['read'])
    for a,ps in enumerate(k['tapes']):
        p=list(range(n))
        for x,y in ps:p[x],p[y]=p[y],p[x]
        assert [k['S'][x] for x in p]==k['actions'][a]
        assert sorted(k['actions'][a])==list(range(n))
        assert all(k['actions'][a][s]!=k['read'][a] for s in k['read'])
    out=C.physical_decode(q);assert out['guards']==0
    for pt,ct in zip(q['pt'],q['S']):assert codec(k,pt)==ct and codec(k,ct,True)==pt
    return out['characters']
inherited.verify=verify437

def execute(name,base,n,arms,seconds):
    start=clock('Stage '+name+' serialized exporter')
    trials=balanced(base,n);jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in ['K0']+arms]
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');assert not dst.exists();src.write_text(json.dumps(jobs)+'\n')
    save(name.upper()+'_PROTOCOL.json',dict(before_draw=True,trials=trials,arms=['K0']+arms,budget=seconds,source_namespace=437000000,source_reference_root='/Users/vycdev/code/NoitaEyePuzzle',pins=[pin(OUT/p) for p in ['worker437.cjs','keys437.cjs','experiment437.py','DESIGN.json']]))
    e=env();e['EDIT_NAMESPACE']='437000000'
    with (GEN/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker437.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=e,stdout=f,stderr=f,timeout=seconds,check=True)
    qs=rows(dst);ss=[]
    for q in qs:
        s=score(q);s['hazard']=anatomy(q['S']);w=s['hazard'];e=sum(w['first'][:4])/sum(w['risk'][:4]) if sum(w['risk'][:4]) else None;l=sum(w['first'][4:8])/sum(w['risk'][4:8]) if sum(w['risk'][4:8]) else None
        s['h14']=e;s['h58']=l;s['hazard_ratio']=e/l if e is not None and l else None
        if not q['control']:
            k=q['key'];s['distinct_actions']=len(set(map(tuple,k['actions'])));s['alphabet']=len(k['read'])
            s['equal_token_returns']=0;s['equal_token_opportunities']=0
            for i,j in itertools.combinations(range(9),2):
                d=C.lcp(q['S'][i],q['S'][j])
                for lag in range(1,33):
                    t=d+lag
                    if q['pt'][i][t]==q['pt'][j][t]:s['equal_token_opportunities']+=1;s['equal_token_returns']+=q['S'][i][t]==q['S'][j][t]
        ss.append(s)
    sp=GEN/(name+'_scores.jsonl');stream(sp,ss);save(name.upper()+'_CLOSED_SEAL.json',dict(before_aggregate=True,pins=[pin(dst),pin(sp)]))
    save(name.upper()+'_VALIDATION.json',validate(qs,ss,arms,trials));runnode('detector419.cjs',[dst,GEN/(name+'_detector.json')],name+'_detector',max(60,int(seconds-(clock(name+' before detector')-start))))
    z=finalizer(rows(sp),arms,name=='main');save(name.upper()+'_AGGREGATE.json',z)
    fields=['id','trial','language','control','E8','S2','h14','h58','hazard_ratio','b','bc',*MARGINALS,*FLOORS,'triangle_failures','joint','doubles','counts','distinct_actions','alphabet','equal_token_returns','equal_token_opportunities']
    with (OUT/(name.upper()+'_CASES.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ss)
    return z,ss,qs,trials

def boot(ss,arms,trials,name):
    by={(s['id'],s['trial']):s for s in ss};en=[j for j,t in enumerate(trials) if by['K0',t]['language']=='en'];fi=[j for j,t in enumerate(trials) if by['K0',t]['language']=='fi'];r=np.random.default_rng(437050000+(name=='main'));ix=np.concatenate([r.choice(en,(2000,len(en))),r.choice(fi,(2000,len(fi)))],axis=1)
    stream(GEN/(name+'_bootstrap_indices.jsonl'),ix.tolist());out={};reps={}
    for a in [a+s for a in ['K0']+arms for s in ('','_NULL')]:
        out[a]={};reps[a]={}
        for k in ['E8','S2','h14','h58','hazard_ratio','b','bc',*MARGINALS,*FLOORS,'joint']:
            values=[by[a,t][k] for t in trials]
            if any(v is None for v in values):out[a][k]=dict(missing=True);continue
            v=np.array(values,float);fun=np.mean if k=='joint' else np.median;rr=fun(v[ix],axis=1);reps[a][k]=rr;out[a][k]=dict(estimate=float(fun(v)),bootstrap95=np.quantile(rr,[.025,.975]).tolist())
    paired={a+'_minus_own_null':{k:dict(estimate=out[a][k]['estimate']-out[a+'_NULL'][k]['estimate'],bootstrap95=np.quantile(reps[a][k]-reps[a+'_NULL'][k],[.025,.975]).tolist()) for k in reps[a] if k in reps[a+'_NULL']} for a in ['K0']+arms}
    z=dict(metrics=out,paired=paired,resamples=2000,seed=437050000+(name=='main'),unit='Language-stratified matched whole-group resamples shared across cells and nulls.')
    save(name.upper()+'_BOOTSTRAP.json',z);return z,ix,by

def factorial(by,trials,ix):
    cells={};effects={}
    for f in read('DESIGN.json')['families']:
        cells[f]={c:{k:clean(statistics.median([by[f+c,t][k] for t in trials])) if all(by[f+c,t][k] is not None for t in trials) else None for k in ['E8','S2','hazard_ratio','triangle_agreements']} for c in ['00','01','10','11']}
        effects[f]={}
        for dial,plus,minus in [('A',['10','11'],['00','01']),('B',['01','11'],['00','10'])]:
            es={}
            for metric in ['S2','E8','hazard_ratio']:
                if any(by[f+c,t][metric] is None for c in plus+minus for t in trials):es[metric]=dict(missing=True);continue
                v=np.array([sum(by[f+c,t][metric] for c in plus)/2-sum(by[f+c,t][metric] for c in minus)/2 for t in trials]);rep=np.mean(v[ix],axis=1);es[metric]=dict(estimate=float(v.mean()),bootstrap95=np.quantile(rep,[.025,.975]).tolist(),paired_group_contrasts=v.tolist())
            passes={}
            for metric,scale in [('E8',.227),('hazard_ratio',1.)]:
                q=es[metric]
                if q.get('missing'):passes[metric]=False;continue
                excluded=q['bootstrap95'][0]>0 or q['bootstrap95'][1]<0;cross=abs(es['S2']['estimate'])/66;target=abs(q['estimate'])/scale
                passes[metric]=bool(excluded and cross<.5*target)
            effects[f][dial]=dict(effects=es,B_power=any(passes.values()) if dial=='B' else None,passes=passes,normalization='S2/66,E8/.227,h14/h58 ratio/1')
    lines=['Cells are group medians E8 / S2; paired effects average over the other dial.','','|Family|A0B0|A0B1|A1B0|A1B1|','|---|---|---|---|---|']
    for f,cs in cells.items():lines.append('|'+f+'|'+'|'.join(f"{cs[c]['E8']:.6g} / {cs[c]['S2']:.6g}" for c in ['00','01','10','11'])+'|')
    lines+=['','|Family|B effect E8 [paired95]|B effect S2|B effect hazard ratio [paired95]|B power|','|---|---|---:|---|---|']
    for f,ds in effects.items():
        e=ds['B']['effects'];fmt=lambda q:'undefined' if q.get('missing') else f"{q['estimate']:.6g} {q['bootstrap95']}"
        lines.append(f"|{f}|{fmt(e['E8'])}|{e['S2']['estimate']:.6g}|{fmt(e['hazard_ratio'])}|{ds['B']['B_power']}|")
    z=dict(cells=cells,effects=effects,report=lines);save('DIALS.json',z);return z

def injection():
    # Saved397 instrument witness, not a new source group or floor population.
    qs=rows(OLD/'generated/injected397_packets.jsonl');v=[]
    for q in qs:
        oldverify(q);s=C.lag_count(q['S']);assert s['E8']==0 and s['S2']==66;v.append(s['E8'])
    return dict(n=len(v),E8=statistics.median(v),S2=66,saved_pin=pin(OLD/'generated/injected397_packets.jsonl'),scope='Correlated affine witness relabels, no natural nine-body floor credit.')

def aggregate_report(z,bootz,ss):
    lines=['|Arm|E8|S2|Five lag medians|Triangle|Joint floors|Six floor hits|','|---|---:|---:|---|---:|---:|---|']
    for a,c in z['cells'].items():
        if a.endswith('_NULL'):continue
        lines.append(f"|{a}|{c['E8']['median']:.6g}|{c['S2']['median']:.6g}|{c['lag_profile_medians']}|{c['triangle_agreements']['median']}|{c['joint']}/{c['n']}|{list(c['floor_hits'].values())}|")
    return dict(report=lines,cells=z['cells'],groups=z['n'],case_scores='Per-group full fingerprints in CASES.csv; nulls and paired intervals in BOOTSTRAP.json. Floors descriptive at n8.')

def pilot():
    start=clock('Stage4 fullsize pilot start');d=read('DESIGN.json');arms=d['arms']+['OR0']
    # Source/prior scripts copied or byte-pinned before any fresh source group.
    save('EXECUTION_SEAL.json',dict(before_draw=True,pins=[pin(OUT/p) for p in ['keys437.cjs','worker437.cjs','experiment437.py','DESIGN.json','TOY_PROTOCOL.json']]))
    z,ss,qs,trials=execute('pilot',437100000,8,arms,2100);bz,ix,by=boot(ss,arms,trials,'pilot');dials=factorial(by,trials,ix);inj=injection();c=z['cells']
    controls=dict(injected397=inj['E8']<=.30,K0_E8=.23<=c['K0']['E8']['median']<=.57,OR0_minus_K0_S2=c['OR0']['S2']['median']-c['K0']['S2']['median']>150)
    power=any(v['B']['B_power'] for v in dials['effects'].values());selected=[];eligible=[]
    for f in d['families']:
        aa=[f+x for x in ['00','01','10','11'] if c[f+x]['E8']['median'] is not None and c[f+x]['E8']['median']<=.30 and c[f+x]['S2']['median']<=150]
        eligible+=aa
        if aa:selected.append(min(aa,key=lambda a:(abs(c[a]['S2']['median']-66)/66+abs(c[a]['E8']['median']-.227)/.227,a)))
    opportunity=read('HAZARD.json')['opportunity_reweighting']['opportunity_limited'];v=decide(all(controls.values()),opportunity,False,power,bool(selected))
    elapsed=clock('Stage4 doubled forecast')-start;packets=2*32*(len(selected)+1);forecast=2*elapsed/len(qs)*packets+120;fits=forecast<=min(3600,CAP-clock('Stage4 forecast clock')-1200)
    if v=='PILOT_COMPLETE' and not fits:v='PILOT_STOP'
    save('POWER.json',dict(calibrated_controls=controls,B_power=power,injected397=inj,OR0_minus_K0_S2=c['OR0']['S2']['median']-c['K0']['S2']['median'],reference='Only calibrated three controls; floors descriptive. B-power required; A-only separation insufficient.'))
    save('SELECTION.json',dict(selected=selected if v=='PILOT_COMPLETE' else [],eligible_cells=eligible,forecast_doubled_seconds=forecast,forecast_fits=fits,pilot_seconds=elapsed))
    save('PILOT.json',aggregate_report(z,bz,ss));save('VERDICT.json',dict(verdict=v,reason='Three calibrated controls, B-only power, advancement and doubled forecast evaluated by frozen rules.',readable=False,next=NEXT))
    report();assert clock('Stage4 complete')-start<=2700

def main_stage():
    start=clock('Stage5 fresh main start');arms=read('SELECTION.json')['selected'];assert arms and read('VERDICT.json')['verdict']=='PILOT_COMPLETE'
    z,ss,qs,trials=execute('main',437200000,32,arms,3000);bz,ix,by=boot(ss,arms,trials,'main');gs=corner(z,arms);v=decide(main=z,arms=arms)
    save('MAIN.json',aggregate_report(z,bz,ss));save('VERDICT.json',dict(verdict=v,gates=gs,readable=False,next=NEXT));report();assert clock('Stage5 complete')-start<=3600

if __name__=='__main__':globals()[sys.argv[1]]()
