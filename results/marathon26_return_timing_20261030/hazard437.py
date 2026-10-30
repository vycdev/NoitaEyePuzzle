from study437 import *
import numpy as np
from scipy.stats import beta

def anatomy(S):
    risk=[0]*64;first=[0]*64
    for a,b in itertools.combinations(S,2):
        d=C.lcp(a,b)
        if not 0<d<min(len(a),len(b)):continue
        alive=True
        for ell in range(1,min(65,len(a)-d,len(b)-d)):
            if alive:
                risk[ell-1]+=1
                if a[d+ell]==b[d+ell]:first[ell-1]+=1;alive=False
    r=C.lag_count(S)
    return dict(risk=risk,first=first,returns=r['lag_counts'],opportunities=r['opportunities'])

def ratio(a,b):return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=b!=0)

def summarize(cs,seed):
    n=len(cs);r=np.random.default_rng(seed)
    # Same whole-group indices for all cells within a historical cohort.
    lang=[c.get('language','witness') for c in cs];groups=[]
    for l in sorted(set(lang)):groups.append(np.array([j for j,x in enumerate(lang) if x==l]))
    ix=np.concatenate([r.choice(g,(2000,len(g))) for g in groups],axis=1)
    arrays={k:np.array([c[k] for c in cs],float) for k in ['risk','first','returns','opportunities']}
    pools={k:v.sum(axis=0) for k,v in arrays.items()};reps={k:v[ix].sum(axis=1) for k,v in arrays.items()}
    out=dict(n=n,seed=seed,resamples=2000,unit='Whole original nine-body group, stratified by language where available; witness relabels are correlated instrument checks.',pooled={k:v.astype(int).tolist() for k,v in pools.items()})
    for key,num,den in [('first_h','first','risk'),('recurrent_rate','returns','opportunities')]:
        out[key]=dict(per_lag=clean(ratio(pools[num],pools[den]).tolist()),per_lag95=clean(np.nanquantile(ratio(reps[num],reps[den]),[.025,.975],axis=0).T.tolist()),windows=[])
        for lo,hi in C.EDGES:
            est=float(ratio(np.array(pools[num][lo:hi].sum()),np.array(pools[den][lo:hi].sum())))
            rr=ratio(reps[num][:,lo:hi].sum(axis=1),reps[den][:,lo:hi].sum(axis=1))
            out[key]['windows'].append(dict(numerator=int(pools[num][lo:hi].sum()),denominator=int(pools[den][lo:hi].sum()),rate=clean(est),bootstrap95=clean(np.nanquantile(rr,[.025,.975]).tolist())))
    early=ratio(reps['first'][:,:4].sum(axis=1),reps['risk'][:,:4].sum(axis=1));late=ratio(reps['first'][:,4:8].sum(axis=1),reps['risk'][:,4:8].sum(axis=1))
    out['first_h_late_minus_early95']=clean(np.nanquantile(late-early,[.025,.975]).tolist())
    return out

def cp(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]

def stage1():
    start=clock('Stage1 saved packets only')
    cohorts={};inputs=[]
    for label,p in [('426',OLD/'generated/pilot_packets.jsonl'),('419',ROOT/'results/structured_key_dose_frontier_20261030/generated/pilot_packets.jsonl'),('406',ROOT/'results/marathon24_structured_key_late_returns_20261030/generated/pilot_packets.jsonl'),('I397',OLD/'generated/injected397_packets.jsonl')]:
        if not p.exists():inputs.append(dict(label=label,path=str(p),present=False));continue
        inputs.append(dict(label=label,pin=pin(p),present=True))
        for q in rows(p):
            if q.get('control'):continue
            key=label+'_'+q['id'];cohorts.setdefault(key,[]).append(dict(anatomy(q['S']),trial=q['trial'],language=q.get('language','witness')))
    stream(GEN/'saved_hazard_cases.jsonl',[dict(id=k,**c) for k,cs in cohorts.items() for c in cs])
    cells={a:summarize(cs,437010000+j) for j,(a,cs) in enumerate(cohorts.items())}
    clock('Stage1 before sole descriptive Eye access')
    subprocess.run([sys.executable,str(OUT/'eye_opportunities437.py'),'stage1-descriptive-only'],cwd=ROOT,env=env437(),check=True)
    eye=read('EYE_OPPORTUNITIES.json');risk=eye['first_return_risk'];first=[risk[i]-risk[i+1] for i in range(64)]
    ew=[]
    for lo,hi in C.EDGES:
        k=sum(first[lo:hi]);n=sum(risk[lo:hi]);ew.append(dict(numerator=k,denominator=n,rate=k/n,binomial95=cp(k,n)))
    recurring=[dict(numerator=k,denominator=sum(eye['recurrent_opportunities'][lo:hi]),rate=k/sum(eye['recurrent_opportunities'][lo:hi]),binomial95=cp(k,sum(eye['recurrent_opportunities'][lo:hi]))) for (lo,hi),k in zip(C.EDGES,eye['published_return_bins'])]
    k0=cells['426_K0'];kp=k0['pooled'];rates=ratio(np.array(kp['returns']),np.array(kp['opportunities']));weights=np.array(eye['recurrent_opportunities']);rw=rates*weights
    reweighted=float(rw[:8].sum()/rw[:32].sum());actual=float(sum(kp['returns'][:8])/sum(kp['returns'][:32]))
    flat=not(ew[0]['binomial95'][1]<ew[1]['binomial95'][0] or ew[1]['binomial95'][1]<ew[0]['binomial95'][0])
    # Operational reproduction within K0 whole-group uncertainty about its reweighted E8.
    cs=cohorts['426_K0'];r=np.random.default_rng(437019999);en=[j for j,c in enumerate(cs) if c['language']=='en'];fi=[j for j,c in enumerate(cs) if c['language']=='fi'];ix=np.concatenate([r.choice(en,(2000,len(en))),r.choice(fi,(2000,len(fi)))],axis=1)
    hits=np.array([c['returns'] for c in cs]);opp=np.array([c['opportunities'] for c in cs]);pred=ratio(hits[ix].sum(axis=1),opp[ix].sum(axis=1))*weights;rep=pred[:,:8].sum(axis=1)/pred[:,:32].sum(axis=1);ci=np.quantile(rep,[.025,.975]).tolist();reproduced=ci[0]<=15/66<=ci[1]
    limited=flat and reproduced
    out=dict(inputs=inputs,cells=cells,eye=dict(first_h_windows=ew,recurrent_windows=recurring,interval_caveat='Binomial intervals are reference intervals conditional on independent at-risk ticks; shared bodies and repeated ticks violate that model. The Eye is one group, so no nondegenerate whole-group bootstrap or population significance claim is possible.',flat_by_reference_interval=flat),opportunity_reweighting=dict(K0_pooled_E8=actual,Eye_E8_published=15/66,reweighted_K0_E8=reweighted,reweighted_bootstrap95=ci,reproduces_Eye=reproduced,opportunity_limited=limited,reason='Recurrent opportunities are identical across lag1..64 for all groups; first-risk survival alone cannot be substituted into recurrent E8.'),definition=read('ACCESS_PROTOCOL.json')['hazard'])
    lines=['Primary h is first-return hazard; recurrent rate counts every agreement and corresponds to E8. Each historical cell uses2,000 whole-group resamples.','','|Saved cell|h1–4|h5–8|h5–8 minus h1–4 paired95|','|---|---:|---:|---|']
    for a,c in cells.items():
        w=c['first_h']['windows'];lines.append(f"|{a}|{w[0]['rate']:.6g}|{w[1]['rate']:.6g}|{c['first_h_late_minus_early95']}|")
    lines+=['','Eye first-return h1–4 / h5–8: '+str([w['rate'] for w in ew[:2]])+'; reference intervals '+str([w['binomial95'] for w in ew[:2]])+'.','Eye recurrent h1–4 / h5–8: '+str([w['rate'] for w in recurring[:2]])+'.',out['eye']['interval_caveat'],'','K0 pooled recurrent E8='+str(actual)+'; reweighted with Eye opportunities='+str(reweighted)+'; bootstrap95='+str(ci)+'. Opportunity-limited criterion: '+str(limited)+'.','Reweighting changes no recurrent E8 because all36 pairs are observable at every lag1–64. Survival-conditioned first-return risk does change after an agreement; that is an outcome of cipher/source jointly, not an independently manipulable source exposure. The wide first-return reference intervals do not establish a refractory onset in the Eye. Mechanism flatness/falling is cell-specific; see all64 lag estimates and intervals in HAZARD.json.']
    out['report']=lines;save('HAZARD.json',out);save('VERDICT.json',dict(verdict='OPPORTUNITY_LIMITED' if limited else 'STAGE1_COMPLETE',next=NEXT));report();assert clock('Stage1 complete')-start<=2100

if __name__=='__main__':stage1()
