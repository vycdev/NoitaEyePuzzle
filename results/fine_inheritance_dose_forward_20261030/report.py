"""Owned serialized reducer and exact paired decision."""
import json,math,statistics,random
from oracle import FIVE,FLOORS,joint
DOSES=(40,60,70,80,90,100);FAMILIES=('K0','LF4-TC6')
def test(pairs):
    plus=sum(a is False and b is True for a,b in pairs);minus=sum(a is True and b is False for a,b in pairs);n=plus+minus
    return {'plus':plus,'minus':minus,'unknown':sum(a is None or b is None for a,b in pairs),'p':sum(math.comb(n,k) for k in range(plus,n+1))/2**n}
def core(rows,required=32):
    index={(r['trial'],r['family'],r['dose']):r for r in rows}
    if len(index)!=len(rows):raise ValueError('duplicate paired group')
    ids=sorted({r['trial'] for r in rows});pairs=[]
    for t in ids:
        if (t,'K0',40) in index and (t,'K0',100) in index:pairs.append((joint(index[t,'K0',40]['hits']),joint(index[t,'K0',100]['hits'])))
    x=test(pairs)
    if len(ids)!=required or len(pairs)!=required or x['unknown']: verdict='MISSING_MAIN'
    else:verdict='ENDPOINT_JOINT_RESTORATION' if x['p']<=.05 else 'RESTORATION_UNRESOLVED'
    return {'primary':x,'n':len(ids),'paired':len(pairs),'verdict':verdict}
def reports(rows,required=32,bootstrap=True):
    result=core(rows,required);idx={(r['trial'],r['family'],r['dose']):r for r in rows};ids=sorted({r['trial'] for r in rows}); result['curves']={};result['contrasts']={};result['reversals']={}
    for group in ('all','en','fi'):
        result['curves'][group]={}
        for f in FAMILIES:
            result['curves'][group][f]={}
            for q in DOSES:
                rr=[r for r in rows if r['family']==f and r['dose']==q and (group=='all' or r['language']==group)]
                def metric(fn):
                    vals=[fn(r) for r in rr];ok=[v for v in vals if v is not None];return {'mean':statistics.mean(ok) if ok else None,'undefined':len(vals)-len(ok)}
                item={'n':len(rr),'five_joint':sum(joint(r['hits']) is True for r in rr),'six_joint':sum(r['six_joint'] is True for r in rr),'corner5':sum(r['corner5'] is True for r in rr),'corner6':sum(r['corner6'] is True for r in rr),'corner5_undefined':sum(r['corner5'] is None for r in rr),'corner6_undefined':sum(r['corner6'] is None for r in rr),'floor_counts':{k:{str(v):sum(r['hits'][k] is v for r in rr) for v in (True,False,None)} for k in FLOORS},'triangle_conflicts':sum(r['graph']['triangle_failures']>0 for r in rr),'other_floor_fails_with_triangle':{k:sum(r['hits']['triangle_agreements'] is True and r['hits'][k] is False for r in rr) for k in FIVE if k!='triangle_agreements'},'closure_status':{s:sum(r['graph']['closure_status']==s for r in rr) for s in ('UNKNOWN','AT_LEAST','EXACT')}}
                for field in ('S2','E8','selected_count','tail_count','literal_nat','literal_indep'):item[field]=metric(lambda r:r[field])
                for k in (16,24,32):item[f'coverage{k}']=metric(lambda r:r['coverage'][str(k)]['rate'])
                item['triangle_support']=metric(lambda r:r['graph']['triangle_agreements'])
                item['bins']=[{'count':sum(r['bins'][i]['count'] for r in rr),'opportunities':sum(r['bins'][i]['opportunities'] for r in rr),'undefined':sum(r['bins'][i]['rate'] is None for r in rr)} for i in range(5)]
                result['curves'][group][f][str(q)]=item
    rng=random.Random(624100001);en=[t for t in ids if next(r for r in rows if r['trial']==t)['language']=='en'];fi=[t for t in ids if t not in en]
    draws=[[rng.choice(en) for _ in en]+[rng.choice(fi) for _ in fi] for _ in range(2000)] if bootstrap and en and fi else []
    for f in FAMILIES:
        result['contrasts'][f]={};result['reversals'][f]=[]
        for lo,hi in [(40,100)]+list(zip(DOSES,DOSES[1:])):
            p={t:(joint(idx[t,f,lo]['hits']),joint(idx[t,f,hi]['hits'])) for t in ids if (t,f,lo) in idx and (t,f,hi) in idx};valid={t:int(b)-int(a) for t,(a,b) in p.items() if a is not None and b is not None};bs=sorted(statistics.mean(valid[t] for t in d if t in valid) for d in draws if any(t in valid for t in d))
            result['contrasts'][f][f'{hi}-{lo}']=test(p.values())|{'n':len(valid),'effect':statistics.mean(valid.values()) if valid else None,'ci95':[bs[int(.025*(len(bs)-1))],bs[int(.975*(len(bs)-1))]] if bs else None}
            descriptive={}
            selectors={name:(lambda r,name=name:r[name]) for name in ('S2','E8','selected_count','literal_nat','literal_indep')}
            selectors.update({f'coverage{k}':(lambda r,k=k:r['coverage'][str(k)]['rate']) for k in (16,24,32)})
            selectors.update({f'bin{i+1}':(lambda r,i=i:r['bins'][i]['rate']) for i in range(5)})
            for name,fn in selectors.items():
                delta={}
                for t in p:
                    a,b=fn(idx[t,f,lo]),fn(idx[t,f,hi])
                    if a is not None and b is not None:delta[t]=b-a
                boot=sorted(statistics.mean(delta[t] for t in d if t in delta) for d in draws if any(t in delta for t in d))
                descriptive[name]={'n':len(delta),'undefined':len(p)-len(delta),'mean':statistics.mean(delta.values()) if delta else None,'ci95':[boot[int(.025*(len(boot)-1))],boot[int(.975*(len(boot)-1))]] if boot else None}
            result['contrasts'][f][f'{hi}-{lo}']['descriptive']=descriptive
            if hi!=100 or lo!=40:
                result['reversals'][f]+=[{'trial':t,'from':lo,'to':hi,'failed_floors':[k for k in FIVE if idx[t,f,hi]['hits'][k] is False]} for t,(a,b) in p.items() if a is True and b is False]
    return result

def decision_writer(rows,required=32):
    result=core(rows,required)
    return json.loads(json.dumps(result,allow_nan=False)), f"Verdict: {result['verdict']}; primary: {json.dumps(result['primary'],sort_keys=True)}"
def render(rows,required=32,bootstrap=True):
    decision,decision_md=decision_writer(rows,required)
    t=reports(rows,required,bootstrap);assert all(t[k]==v for k,v in decision.items());ids={r['trial'] for r in rows};expected={(i,f,q) for i in ids for f in FAMILIES for q in DOSES};actual={(r['trial'],r['family'],r['dose']) for r in rows};
    if len(ids)!=required or actual!=expected:t['verdict']='MISSING_MAIN';decision_md='Verdict: MISSING_MAIN; incomplete full packet'
    lines=['# Dose table','','| Family | 40 | 60 | 70 | 80 | 90 | 100 |','|---|---:|---:|---:|---:|---:|---:|']
    for f in FAMILIES:lines.append('| '+f+' | '+' | '.join(str(t['curves']['all'][f][str(q)]['five_joint']) for q in DOSES)+' |')
    lines.extend(['',decision_md])
    return json.dumps(t,sort_keys=True,indent=2,allow_nan=False)+'\n','\n'.join(lines)+'\n'

def narrative(t):
    p=t['primary'];lines=['# Fine inheritance doses — step 624','',f"**{t['verdict']}.** No readable Eye text appeared or was sought; no Eye data were read or fitted.",'','The 32 paired synthetic blocks use six nested NAT donor-position doses, 16 English and 16 Finnish, and two matched families. The first 25 positions are fixed. This changes sharing arrangement, motifs and edits as well as donor positions; it does not isolate a causal copying effect. Step 592 is chronology-qualified and step 615 failed its controls; neither is pooled here.','', '| Family | 40% | 60% | 70% | 80% | 90% | 100% |','|---|---:|---:|---:|---:|---:|---:|']
    for f in FAMILIES:lines.append('| '+f+' | '+' | '.join(str(t['curves']['all'][f][str(q)]['five_joint']) for q in DOSES)+' |')
    effect=t['contrasts']['K0']['100-40'];lines.extend(['',f"K0 100%-minus-40% five-floor joint: {effect['effect']} (descriptive stratified block-bootstrap 95% interval {effect['ci95']}); +only {p['plus']}, −only {p['minus']}, unknown {p['unknown']}; exact one-sided McNemar p={p['p']}. The prespecified decision uses p≤.05 alone; zero discordance gives p=1.",'','The current five floors are passages ≥18, extras ≥13, closures ≥69, noncommuting ≥119 and triangle support ≥25 with no conflicts. The separately reported historical sixth floor requires at least four distinct offsets. The common onset corners add S2 45–95, first-bin rate ≤6/144 and second-bin rate ≥8/144 to the five-floor joint (C5) or the historical six-floor joint (C6). A capped closure count remains UNKNOWN.','', 'Literal run coverage marks the union of positions in each first body belonging to a matching run of at least 16, 24 or 32 tokens in the second body, after that pair’s actual shared opening; exposure sums first-body post-opening positions over ordered body pairs. Actual endpoint agreement can exceed selected donor positions when endpoint tokens coincide.','', 'Pooled and language-specific curves, all floors and undefined values, occupancy bins, reversals, endpoint and adjacent contrasts and their descriptive whole-block intervals are in [TABLES.json](../results/fine_inheritance_dose_forward_20261030/TABLES.json); compact observations are in [ROWS.json](../results/fine_inheritance_dose_forward_20261030/ROWS.json). Source/key authentication, controls, power, pilot, regeneration and rebuild receipts are in the [result directory](../results/fine_inheritance_dose_forward_20261030/). Canonical passage discovery and the endpoint factory are shared dependencies.','', 'The fixed books and synthetic source/key law limit generalization. Sparse counts do not establish monotonicity, a transition point, source solution, equivalence or impossibility. This supplies no cipher signal, weights, removed bits or recovery-gate credit.'])
    return '\n'.join(lines)+'\n'
