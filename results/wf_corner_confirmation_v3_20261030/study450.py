"""Step450 serial synthetic confirmation. All entry points write only this task's files."""
from base449 import *
try: os.nice(10)
except OSError: pass
PREV=ROOT/'results/wf_corner_confirmation_20261030'
ARMS=['WF00','WF10','WFD11','OR0']
ALL=['K0','WF11',*ARMS]
MAIN_RULES=[
 'median E8 ≤ .227, with .227 inside the arm\'s empirical central 95%;',
 'median S2 in [55, 80];',
 'median triangle support ≥ 25 with zero conflicts;',
 'six-floor joint rate ≥ K0 − .15 (UNKNOWN closure fails).']

def summary(ss):
    arms=[a for a in ALL if any(s['id']==a for s in ss)];finalizer(ss,[a for a in arms if a!='K0'])
    out={}
    for a in [a+n for a in arms for n in ('','_NULL')]:
        rs=[s for s in ss if s['id']==a];c=cell(rs);c['joint_rate']=c['joint']/c['n']
        for k in CARD:
            vv=[s[k] for s in rs];c[k]=dict(median=statistics.median(vv) if all(v is not None for v in vv) else None,central95=nearest95(vv),missing=sum(v is None for v in vv))
        out[a]=c
    return dict(cells=out,n=len({s['trial'] for s in ss}))

def array_criteria(E,S,T,J,F,K):
    # Central95 uses the same empirical nearest-rank definition as summary().
    n=E.shape[1];sorted_e=np.sort(E,axis=1);lo=max(1,math.ceil(.025*n))-1;hi=max(1,math.ceil(.975*n))-1
    return (np.median(E,axis=1)<=.227)&(sorted_e[:,lo]<=.227)&(sorted_e[:,hi]>=.227)&(np.median(S,axis=1)>=55)&(np.median(S,axis=1)<=80)&(np.median(T,axis=1)>=25)&(F.sum(axis=1)==0)&(J.mean(axis=1)>=K.mean(axis=1)-.15)

def resample(ss,seed=465050000):
    z=summary(ss);trials=sorted({s['trial'] for s in ss});by={(s['id'],s['trial']):s for s in ss};n=len(trials)
    rng=np.random.default_rng(seed);langs=[np.array([j for j,t in enumerate(trials) if by['K0',t]['language']==l]) for l in ['en','fi']]
    assert all(len(v)==n//2 for v in langs)
    ix=np.concatenate([rng.choice(v,(2000,len(v))) for v in langs],axis=1)
    metrics={};rep={};rates={};hz={}
    for a in z['cells']:
        rs=[by[a,t] for t in trials];metrics[a]={};rep[a]={}
        for k in list(dict.fromkeys(['E8','S2',*CARD,*FLOORS,'joint'])):
            v=[s[k] for s in rs]
            if any(x is None for x in v):metrics[a][k]=dict(missing=True);continue
            v=np.array(v,float);fun=np.mean if k=='joint' else np.median;rr=fun(v[ix],axis=1);rep[a][k]=rr
            metrics[a][k]=dict(estimate=float(fun(v)),bootstrap95=np.quantile(rr,[.025,.975]).tolist())
        arrays={k:np.array([s['hazard'][k] for s in rs],float) for k in ['risk','first']}
        pools={k:v.sum(axis=0) for k,v in arrays.items()};reps={k:v[ix].sum(axis=1) for k,v in arrays.items()}
        def divide(x,y):return np.divide(x,y,out=np.full_like(x,np.nan,dtype=float),where=y!=0)
        windows=[];hr=[]
        for lo,hi in C.EDGES:
            num=pools['first'][lo:hi].sum();den=pools['risk'][lo:hi].sum();r=divide(reps['first'][:,lo:hi].sum(axis=1),reps['risk'][:,lo:hi].sum(axis=1));hr.append(r)
            windows.append(dict(first=int(num),risk=int(den),rate=float(num/den) if den else None,bootstrap95=clean(np.quantile(r,[.025,.975]).tolist())))
        h=divide(hr[1],hr[0]);hpoint=windows[1]['rate']/windows[0]['rate'] if windows[0]['rate'] and windows[1]['rate'] is not None else None
        hz[a]=dict(H=dict(estimate=hpoint,bootstrap95=clean(np.quantile(h,[.025,.975]).tolist()),undefined_resamples=int(np.isnan(h).sum())),windows=windows,pooled={k:v.astype(int).tolist() for k,v in pools.items()})
        vv=lambda k:np.array([s[k] for s in rs],float)[ix]
        kr=np.array([by['K0',t]['joint'] for t in trials],float)[ix]
        passed=array_criteria(vv('E8'),vv('S2'),vv('triangle_agreements'),vv('joint'),vv('triangle_failures'),kr)
        rates[a]=dict(pass_count=int(passed.sum()),resamples=2000,rate=float(passed.mean()))
    paired={}
    if 'WFD11' in metrics:
        paired={k:dict(estimate=metrics['WFD11'][k]['estimate']-metrics['WF11'][k]['estimate'],bootstrap95=np.quantile(rep['WFD11'][k]-rep['WF11'][k],[.025,.975]).tolist()) for k in ['E8','S2'] if k in rep['WFD11'] and k in rep['WF11']}
    return dict(metrics=metrics,hazards=hz,pass_rates=rates,paired_distinct_action=paired,resamples=2000,seed=seed,unit='language-stratified matched whole nine-body group; identical indices across all arms/nulls',central95_definition='empirical nearest ranks ceil(.025n),ceil(.975n)',H_definition='pooled first-return h(5-8)/h(1-4); resample whole groups before pooling'),ix

def decide450(z,b,controls):
    c=z['cells']['WF11'];k=z['cells']['K0'];g=criteria(c,k);p=placement(c)
    original=b['pass_rates']['WF11']['rate'];null=b['pass_rates']['WF11_NULL']['rate']
    if not all(controls.values()):v='FAILED_CONTROL'
    elif abs(null-original)<=.15:v='NULL_REACHES'
    elif c['E8']['median'] is not None and (c['E8']['median']>=.30 or (c['S2']['median'] is not None and c['S2']['median']>80)):v='SHRINK'
    elif all(g.values()):v='CORNER'
    elif [x for x,ok in g.items() if not ok]==['E8_median'] and contains(c['S2']['central95'],66) and all(p.values()):v='EYE_CONSISTENT'
    else:v='PARTIAL'
    quals=[];paired=b['paired_distinct_action'];h=b['hazards']['WF11']['H']
    if v!='SHRINK' and c['E8']['missing']==0 and ((paired.get('E8',{}).get('estimate',float('-inf'))>=.08) or (paired.get('S2',{}).get('estimate',float('-inf'))>=40)):quals.append('IDENTICAL_ACTION_ARTEFACT')
    if h['undefined_resamples']==0 and h['bootstrap95'][1] is not None and h['bootstrap95'][1]<1:quals.append('HAZARD_SHAPE_MISMATCH')
    return dict(verdict=v,qualifiers=quals,criteria=g,failed_criteria=[x for x,ok in g.items() if not ok],card_v5=p,card_v5_pass=all(p.values()),controls=controls,original_pass_rate=original,null_pass_rate=null,paired_distinct_action=paired,H=h,readable=False,readability_search=False)

def make_fixture(template,kind):
    rows0=[]
    for i in range(32):
        for a in ['K0','WF11','WFD11']:
            for null in [False,True]:
                s=copy.deepcopy(template);s.update(id=a+('_NULL' if null else ''),trial=450080000+i,language='en' if i<16 else 'fi',control=null,closure_status='AT_LEAST',triangle_failures=0,doubles=0)
                s.update(FLOORS);s['triangle_agreements']=28;s['hits']={k:True for k in FLOORS};s['joint']=True
                r=10 if i%8==0 else 20 if i%8==1 else 14;total=66
                if a=='K0':r=28
                if null:total=140;r=70
                if a=='WF11' and not null:
                    if kind=='EYE_CONSISTENT':r=12 if (i%16<7 or i==7) else 16
                    if kind in ['SHRINK','SHRINK_S2']:
                        r=14 if i%16<8 else 34
                        if kind=='SHRINK_S2':total=66 if i%16<8 else 110;r=14 if i%16<8 else 22
                    if kind=='PARTIAL':total=54 if (i%16<8 or i==8) else 66;r=10 if (i%16<8 or i==8) else 14
                    if kind=='UNKNOWN_closure':s['closure_status']='UNKNOWN';s['hits']['closures']=False;s['joint']=False
                if a=='WFD11' and not null:
                    if kind in ['IDENTICAL_ACTION_ARTEFACT','BOTH_qualifiers']:r=22
                    if kind=='S2_qualifier':total=110;r=22
                if a=='WF11' and null and kind in ['NULL_REACHES','NULL_zero_zero']:
                    total=66;r=10 if i%8==0 else 20 if i%8==1 else 14
                if kind=='NULL_zero_zero' and a=='WF11':total=140;r=70
                s['lag_counts']=[0]*64;s['lag_counts'][0]=r//2;s['lag_counts'][4]=r-r//2;s['lag_counts'][16]=total-r
                s['S2']=total;s['E8']=r/total;s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
                # Synthetic per-group card values exercise aggregation, not a physical-encoder claim.
                for k,v in CARD.items():s[k]=v*(.9 if i%2 else 1.1) if v else (-.1 if i%2 else .1)
                first=[0]*64;first[0]=2;first[4]=3
                if kind in ['HAZARD_SHAPE_MISMATCH','BOTH_qualifiers']:first[0]=12;first[4]=1
                risk=[];alive=36
                for x in first:risk.append(alive);alive-=x
                s['hazard']=dict(first=first,risk=risk,returns=s['lag_counts'],opportunities=[36]*64)
                rows0.append(s)
    return rows0

def stage0():
    start=clock('Stage0 replay hashes and row rehearsal')
    seal=json.loads((PREV/'REPLAY437_SEAL.json').read_text());verified=[]
    for p in seal['pins']:assert pin(p['path'])==p;verified.append(p)
    for p in json.loads((PREV/'COPIES.json').read_text()):
        assert pin(ROOT/p['source'])['sha256']==p['sha256']
        if p['copy'].endswith('/common419.py'):
            # 449 explicitly changed only its local awake cap after its copy manifest.
            expected=(ROOT/p['source']).read_text().replace('CAP=14400','CAP=10800').replace("'four-hour time cap'","'three-hour time cap'")
            assert (ROOT/p['copy']).read_text()==expected
            save('PRECHECK_CORRECTION.json',dict(issue='An overbroad source-copy equality assertion encountered the documented449 clock-only local edit.',replay_hashes_matched=True,scoring_code_unchanged=True,allowed_exact_edits=['CAP=14400 -> CAP=10800','four-hour time cap -> three-hour time cap'],fixture_repair=False))
        else:assert pin(ROOT/p['copy'])['sha256']==p['sha256']
    qs=rows(PREV/'generated/replay437_packets.jsonl');ss=rows(PREV/'generated/replay437_scores.jsonl')
    assert [scored(q,True) for q in qs]==ss,'legacy scorer mismatch'
    trials=sorted({s['trial'] for s in ss});checked(qs,ss,['WF00','WF11'],trials)
    save('REPLAY_HASH_VALIDATION.json',dict(status='PASS',pins=verified,packets=48,score_rows=48,recomputed_scores_match=True,physical_characters=24648,no_doubles=True,prior_449_immutable=True))
    branches=[];controls=dict(injected397=True,K0_E8=True,OR0_minus_K0_S2=True)
    kinds=['FAILED_CONTROL','NULL_REACHES','NULL_zero_zero','SHRINK','SHRINK_S2','CORNER','EYE_CONSISTENT','PARTIAL','UNKNOWN_closure','IDENTICAL_ACTION_ARTEFACT','S2_qualifier','HAZARD_SHAPE_MISMATCH','BOTH_qualifiers','NO_qualifiers']
    for kind in kinds:
        f=make_fixture(ss[0],kind);p=GEN/'rehearsal';p.mkdir(exist_ok=True);stream(p/(kind+'_rows.jsonl'),f)
        f=rows(p/(kind+'_rows.jsonl'));z=summary(f);b,ix=resample(f,450060000);co=dict(controls)
        if kind=='FAILED_CONTROL':co['injected397']=False
        d=decide450(z,b,co);(OUT/'rehearsal').mkdir(exist_ok=True);save('rehearsal/'+kind+'_summary.json',dict(summary=z,resample=b,decision=d))
        expected=kind if kind in ['FAILED_CONTROL','NULL_REACHES','SHRINK','CORNER','EYE_CONSISTENT','PARTIAL'] else 'SHRINK' if kind=='SHRINK_S2' else 'NULL_REACHES' if kind in ['UNKNOWN_closure','NULL_zero_zero'] else 'CORNER'
        assert d['verdict']==expected,(kind,d['verdict'],d)
        eq=[]
        if kind in ['IDENTICAL_ACTION_ARTEFACT','S2_qualifier','BOTH_qualifiers']:eq.append('IDENTICAL_ACTION_ARTEFACT')
        if kind in ['HAZARD_SHAPE_MISMATCH','BOTH_qualifiers']:eq.append('HAZARD_SHAPE_MISMATCH')
        assert d['qualifiers']==eq,(kind,d['qualifiers'],eq)
        if kind=='UNKNOWN_closure':assert not z['cells']['WF11']['joint_rate'] and not d['criteria']['joint']
        branches.append(dict(fixture=kind,expected=expected,actual=d['verdict'],qualifiers=d['qualifiers'],status='PASS'))
    faults=[]
    for field in ['S2','support','key','null']:
        for mode in ['missing','duplicate','altered']:
            a,b=copy.deepcopy(qs),copy.deepcopy(ss);label=field+'_'+mode
            if field=='S2':
                if mode=='missing':del b[0]['S2']
                elif mode=='duplicate':a.append(copy.deepcopy(a[0]));b.append(copy.deepcopy(b[0]))
                else:b[0]['S2']+=1
            elif field=='support':
                if mode=='missing':del b[0]['triangle_agreements']
                elif mode=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
                else:b[0]['triangle_agreements']+=1
            elif field=='key':
                if mode=='missing':del a[0]['key']
                elif mode=='duplicate':a[0]['key']['deck'][0]=a[0]['key']['deck'][1]
                else:a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
            else:
                if mode=='missing':a.pop(1);b.pop(1)
                elif mode=='duplicate':a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
                else:a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
            try:checked(a,b,['WF00','WF11'],trials)
            except (AssertionError,KeyError,ValueError,IndexError):faults.append(dict(fault=label,rejected=True))
            else:raise AssertionError('fault accepted '+label)
    save('REHEARSAL.json',dict(status='PASS',branches=branches,faults=faults,fixture_repairs=[read('FIXTURE_REPAIR.json')],seconds=clock('Stage0 complete')-start))
    assert clock('Stage0 cap')-start<=1800

def export450(name,trials,arms,seconds=1200):
    start=clock(name+' before generation');jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in arms]
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');assert not dst.exists()
    e=env();e['EDIT_NAMESPACE']='465000000'
    with (GEN/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker450.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=e,stdout=f,stderr=f,timeout=seconds,check=True)
    qs=rows(dst);ss=[scored(q,False) for q in qs];stream(GEN/(name+'_scores.jsonl'),ss)
    # WFD is a fixed-action key with the same physical inverse-machine audit as WF.
    save(name.upper()+'_VALIDATION.json',checked(qs,ss,[a for a in arms if a!='K0'],trials))
    save(name.upper()+'_SEAL.json',dict(pins=[pin(dst),pin(GEN/(name+'_scores.jsonl'))],seconds=clock(name+' export complete')-start))
    return qs,ss

def stage1():
    start=clock('Stage1 before development');assert read('REHEARSAL.json')['status']=='PASS'
    save('WFD_RULE.json',dict(before_run=True,rule='WF11 except hole starts at (32+a) mod41 instead of (32+floor(a/3)) mod41. Same random orientation choices, affine deck, readers and common shift.',injectivity='Letter0 is identity before common shift. Every other letter moves exactly the complement of a distinct contiguous five-site hole on both 41-site parity rails; distinct support implies distinct permutations, for either orientation. A<=30<41.',covariance='Emit D(r_a), update D <- D U_a. Shared right action U gives sigma=(D_j U)(D_i U)^-1=D_j D_i^-1, fixed on shared words; unequal decks cannot merge.',no_double='T preserves even/odd rails and fixes82. U=S o T, S(x)=x+1 mod83. Readers are even sites0..58. For even reader s, T(s) is even<=80 so U(s) is odd, never equal to any current even reader. Thus raw consecutive ciphertext labels differ for every input and every deck.',pins=[pin(OUT/'keys450.cjs'),pin(OUT/'worker450.cjs')]))
    trials=balanced(465000000,4);qs,ss=export450('development',trials,['K0','WF11','WFD11'])
    checks=[]
    for q in qs:
        if q['control']:continue
        k=q['key'];d=k['deck'];other=d[1:]+d[:1]
        sigma={x:y for x,y in zip(d,other)};comparisons=0
        for seq in q['pt']:
            u=d[:];v=other[:]
            for a in seq:
                assert v[k['read'][a]]==sigma[u[k['read'][a]]]
                u=[u[x] for x in k['actions'][a]];v=[v[x] for x in k['actions'][a]]
                assert all(v[j]==sigma[u[j]] for j in range(83));comparisons+=83
        if q['id']=='WFD11':assert len(set(map(tuple,k['actions'])))==len(k['read'])
        checks.append(dict(id=q['id'],trial=q['trial'],fixed_sigma_site_checks=comparisons,physical_characters=verify437(q),distinct_actions=len(set(map(tuple,k['actions']))),alphabet=len(k['read'])))
    forks={a:dict(identical=sum(s['fork_identical_actions'] for s in ss if s['id']==a),pairs=sum(s['fork_pairs'] for s in ss if s['id']==a)) for a in ['WF11','WFD11']}
    save('DEVELOPMENT.json',dict(status='PASS',groups=4,trials=trials,forks=forks,checks=checks,seconds=clock('Stage1 complete')-start))
    assert clock('Stage1 cap')-start<=2100

def stage2():
    start=clock('Stage2 freeze');assert read('DEVELOPMENT.json')['status']=='PASS'
    files=['study450.py','keys450.cjs','worker450.cjs','counters426.py','base449.py','experiment437.py','study437.py','study419.py','common419.py','physical419.py','triangle419.py','hazard437.py','block_null419.cjs','canonical419.cjs','keys437.cjs','keys426.cjs','keys419.cjs','keys406.cjs']
    save('PROTOCOL.json',dict(step=450,before_fresh_confirmation=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),primary='WF11',secondary=['WF00','WF10','WFD11','K0','OR0'],nulls='Every original has its own inherited isomorph-block null; not certified mixing.',n=32,languages=dict(en=16,fi=16),trials=balanced(465200000,32),timing_trials=balanced(465100000,2),development_trials=read('DEVELOPMENT.json')['trials'],namespace=465000000,main_criteria_verbatim=MAIN_RULES,floors=FLOORS,unknown_closure_fails=True,resamples=2000,resample_seed=465050000,card_v5=dict(implementation='step172 canonical counters426.py; empirical central95 contains every published scalar and all four return marginals',values=CARD),H=dict(definition='pooled first-return h(5-8)/h(1-4), pool whole-group risk/event numerators; whole-group bootstrap95',eye=1.41,eye_hazards=[.0286,.0403],undefined='Any undefined H bootstrap draw makes its interval unknown; cannot award hazard qualifier.'),verdict_order=['FAILED_CONTROL','NULL_REACHES','SHRINK','CORNER','EYE_CONSISTENT','PARTIAL'],controls=dict(injected397='E8 exactly0 and S2 exactly66; physical decode',K0_E8='median in [.23,.57], inherited437 calibration bounds, not a confidence-interval containment test',OR0_minus_K0_S2='difference of medians >150'),null_reaches='Absolute difference of original and own-null main-criteria bootstrap pass rates <=.15, including zero/zero as the literal stated rule. Same K0 original floor reference and same indices. Card is not a main criterion.',qualifiers=dict(IDENTICAL_ACTION_ARTEFACT='verdict != SHRINK and paired difference of medians WF-D minus WF11 >=.08 E8 or >=40 S2; report shared-index bootstrap95; interval exclusion is not an additional threshold',HAZARD_SHAPE_MISMATCH='WF11 pooled H bootstrap95 upper endpoint <1'),runtime='2-group pilot, excluded from main. Double full32 runtime forecast must fit remaining 60min main budget; else freeze24 balanced before scoring fresh main. No adaptive arm selection.',worker_processes=1,threads=1,interpreter='/Users/vycdev/eyeloop/venv/bin/python',data_root='/Users/vycdev/code/NoitaEyePuzzle',no_eye_arrays=True,no_key_recovery=True,no_readability_search=True,pins=[pin(OUT/f) for f in files],input_closure=pin(OUT/'INPUT_CLOSURE.json')))
    assert clock('Stage2 complete')-start<=900

def stage3():
    start=clock('Stage3 timing pilot before generation');p=read('PROTOCOL.json');checkpins('PROTOCOL.json')
    qs,ss=export450('timing',p['timing_trials'],ALL)
    elapsed=clock('Stage3 forecast')-start;forecast=2*elapsed*16+180;remaining=min(3600-elapsed,CAP-clock('Stage3 forecast total')-1200)
    n=32 if forecast<=remaining else 24;trials=p['trials'] if n==32 else balanced(465200000,24)
    save('TIMING.json',dict(pilot_groups=2,pilot_packets=len(qs),pilot_seconds=elapsed,double_forecast32_seconds=forecast,remaining_main_seconds=remaining,n=n,cut_before_main_draw=True,cut_reason=None if n==32 else 'Doubled32-group forecast does not fit remaining main-stage budget.',trials=trials))
    qs,ss=export450('main',trials,ALL,max(60,int(3600-(clock('Stage3 before main')-start))))
    runnode('detector419.cjs',[GEN/'main_packets.jsonl',GEN/'main_detector.json'],'main_independent_detector',600)
    save('MAIN_DETECTOR.json',json.loads((GEN/'main_detector.json').read_text()))
    z=summary(ss);b,ix=resample(ss);save('MAIN_AGGREGATE.json',z);save('RESAMPLE_SUMMARY.json',b);stream(GEN/'main_bootstrap_indices.jsonl',ix.tolist())
    fields=list(dict.fromkeys(['id','trial','language','control','E8','S2',*CARD,*FLOORS,'triangle_failures','closure_status','joint','counts','lag_counts','h14','h58','hazard','distinct_actions','alphabet','fork_identical_actions','fork_pairs']))
    with (OUT/'PER_GROUP_ROWS.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ss)
    save('MAIN_COMPLETE.json',dict(status='PASS',groups=n,originals=len(qs)//2,nulls=len(qs)//2,seconds=clock('Stage3 complete')-start))
    assert clock('Stage3 cap')-start<=3600

def stage4():
    start=clock('Stage4 verdict');z=read('MAIN_AGGREGATE.json');b=read('RESAMPLE_SUMMARY.json');inj=injection()
    controls=dict(injected397=inj['E8']==0 and inj['S2']==66,K0_E8=.23<=z['cells']['K0']['E8']['median']<=.57,OR0_minus_K0_S2=z['cells']['OR0']['S2']['median']-z['cells']['K0']['S2']['median']>150)
    save('CONTROLS.json',dict(controls=controls,injected397=inj,OR0_minus_K0_S2=z['cells']['OR0']['S2']['median']-z['cells']['K0']['S2']['median']))
    save('VERDICT.json',decide450(z,b,controls));clock('Stage4 complete')

if __name__=='__main__':globals()[sys.argv[1]]()
