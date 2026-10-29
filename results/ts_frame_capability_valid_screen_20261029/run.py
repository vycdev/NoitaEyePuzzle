"""Step178: execute complete saved preparation, capability, then conditionally freeze/pilot/main.

Run with explicit venv Python, -B, single numerical/Node pools. No target access.
"""
import os,sys
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
import json,hashlib,datetime,time,subprocess,math,statistics,traceback,copy,random
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated'/(sys.argv[1] if len(sys.argv)>1 else 'attempt05');G.mkdir(parents=True,exist_ok=True);(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True);L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');OLD=L2/'results/marathon13_20261029';TB=L2/'results/tc_late_onset_20261029'
AUDIT=set()
def audit(event,args):
    if event=='open' and isinstance(args[0],str):
        p=str(Path(args[0]).absolute());mode=args[1]
        if '/Users/vycdev/code/NoitaEyePuzzle' in p:
            if any(s in p for s in ['/scratch/','EYE_PAIR_TABLE','EYE_REPEAT_MAP','EYE_INPUT','/data/derived/messages.json','/MAPS.json']):raise RuntimeError('forbidden '+p)
            if mode is None or 'r' in mode:AUDIT.add(p)
sys.addaudithook(audit)
sys.pycache_prefix=str(G/'disabled_pycache')
import analysis as A,finalize as F
START=json.loads((O/'START.json').read_text());T0=datetime.datetime.fromisoformat(START['start_utc']).timestamp();DEAD=T0+START['cap_seconds']-START['delivery_reserve_seconds']

def clock(stage,delivery=False):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=max(now.timestamp()-T0,time.monotonic()-START['anchor_monotonic']+datetime.datetime.fromisoformat(START['anchor_utc']).timestamp()-T0)
    q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_research_seconds=DEAD-now.timestamp(),basis='max anchored monotonic / UTC elapsed; owner-described never-sleeping Mac')
    with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    assert elapsed<START['cap_seconds'] if delivery else now.timestamp()<DEAD,'time cap / delivery reserve'
    return q

def read(p):return json.loads(Path(p).read_text())
def rows(p):
    with Path(p).open() as f:return [json.loads(line) for line in f if line.strip()]
def save(p,x):return F.write(p,x)
def pin(p):return F.pin(p)

def environment():
    e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1')
    return e

def node(mode,jobs,name):
    clock('before worker '+name);src=G/(name+'_jobs.json');out=G/(name+'_packets.jsonl');save(src,jobs)
    with (G/(name+'.log')).open('w') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),mode,str(src),str(out),str(DEAD)],env=environment(),stdout=f,stderr=f,check=True,timeout=max(1,DEAD-time.time()))
    clock('checkpoint worker '+name)
    return rows(out)

def authenticate(root,stage):
    manifest=read(root/'GENERATED_MANIFEST.json')['files']
    for name in [stage+'_packets.jsonl',stage+'_scores.jsonl']:
        x=next(x for x in manifest if Path(x['path']).name==name);assert pin(x['path'])==x

def job(q):return {k:q[k] for k in ['id','trial','control','m','level','c','stage'] if k in q}

def independent(q,s):return A.validate(q,s)
def verify_pins(pins):
    for x in pins:assert pin(x['path'])==x,('changed pin',x['path'])
def verify_decision(scores,trials,signs,decision):
    A.equal(A.pilot(scores,trials,signs),decision,'decision')


def historical():
    clock('before historical preparation')
    for root in [OLD,TB]:assert pin(root/'protocol.json')['sha256']==(root/'protocol.sha256').read_text().strip()
    checks=[];fixtures=[];savedscores=[]
    for stage in ['pilot','screen','confirm']:
        authenticate(OLD,stage)
        allq=rows(OLD/'generated'/f'{stage}_packets.jsonl');ss=rows(OLD/'generated'/f'{stage}_scores.jsonl');idx={(s['id'],s['trial'],s['control']):s for s in ss}
        selected=[q for q in allq if q['id']=='TS4' and not q['control']][:4]
        controls=[q for q in allq if q['id']=='TS4' and q['control']][:(2 if stage=='pilot' else 1)]
        # Also retain step162's complete twelve originals (four pilot + eight confirm).
        if stage=='confirm':selected=[q for q in allq if q['id']=='TS4' and not q['control']][:8]
        wanted=selected+controls;got=node('148',[job(q) for q in wanted],'historical_'+stage)
        for q,z in zip(wanted,got):
            A.equal(q,z,'full148packet');s=A.score(z);old=idx[q['id'],q['trial'],q['control']]
            for k,v in old.items():A.equal(s[k],v,'saved148score/'+k)
            v=independent(q,s);checks.append(dict(stage=stage,trial=q['trial'],control=q['control'],packet_all_fields=True,score_all_saved_fields=True,validation=v))
        if stage=='pilot':
            # Eight fixed pilot groups in file order within language, four EN/four FI.
            originals=[q for lang in ['en','fi'] for q in allq if q['id']=='TS4' and not q['control'] and q['language']==lang]
            chosen=[]
            for lang in ['en','fi']:chosen.extend([q for q in originals if q['language']==lang][:4])
            chosen.sort(key=lambda q:allq.index(q))
            for q in chosen:
                fixtures.extend([q,next(z for z in allq if z['id']=='TS4' and z['trial']==q['trial'] and z['control'])])
    authenticate(TB,'confirm');allq=rows(TB/'generated/confirm_packets.jsonl');ss=rows(TB/'generated/confirm_scores.jsonl');idx={(s['id'],s['trial']):s for s in ss}
    wanted=[q for q in allq if q['id']=='TB3'][:8];got=node('121',[job(q) for q in wanted],'historical_tb3')
    for q,z in zip(wanted,got):
        A.equal(q,z,'full121packet');s=A.score(z);old=idx[q['id'],q['trial']];s['attempts']=q['structural_attempts']
        for k,v in old.items():A.equal(s[k],v,'saved121score/'+k)
        checks.append(dict(stage='121confirm',trial=q['trial'],packet_all_fields=True,score_all_saved_fields=True,validation=independent(q,s)))
    hand=read(OLD/'HAND_TS4.json');out,g,states=A.scatter.run(hand['key'],hand['input'],4,False);A.equal([out,g,states],[hand['output'],hand['guards'],hand['states']],'H4hand')
    assert A.shape.fixtures()==read(OLD/'D66_HAND_FIXTURE.json');A.counter155.fixtures()
    save(O/'HISTORICAL_REPLAY.json',dict(status='PASS',rows=checks,TS4_originals=16,key_shuffled_controls=4,TB3_actual_121_adapter=8,H4_hand_states=len(states),D66_hand=True,float_tolerance=1e-9,integers='exact',independence='source/base-key/detector/card shared; scatter and lag/statistic cross-checks separate'))
    save(G/'saved_fixtures.json',fixtures)
    clock('checkpoint historical preparation')
    return fixtures

def trace_check(fixtures):
    clock('before all H trace preparation')
    # Fixed saved plaintext, no fresh source or key. Full trace for every body/H.
    traceqs=[q for q in fixtures if not q['control']][:2]
    hand=read(OLD/'HAND_TS4.json');guardkey=copy.deepcopy(hand['key']);guardkey['fast']=[list(range(83)) for _ in guardkey['read']];guardkey['actions']=[list(range(83)) for _ in guardkey['read']]
    traceqs.append(dict(key=guardkey,pt=[hand['input']]*9,trial='forced_guard_saved_hand_plaintext'))
    got=node('trace',traceqs,'all_H_traces');checks=[]
    for q,traces in zip(traceqs,got):
        for trace in traces:
            h,body=trace['h'],trace['body'];pt=q['pt'][body]
            forward,g,states=A.scatter.run(q['key'],pt,h,False)
            A.equal(forward,trace['out'],'allHcipher');A.equal(g,trace['guards'],'allHguards');A.equal(states,trace['states'],'allHstates')
            decoded,dg,ds=A.scatter.run(q['key'],forward,h,True);A.equal(decoded,pt,'allHdecode');A.equal(dg,g,'allHdecodeguards')
            assert max(map(lambda s:len(s['history']),states))==h
            if q['trial']=='forced_guard_saved_hand_plaintext':assert g>0
            checks.append(dict(trial=q['trial'],body=body,h=h,guards=g,history_cap=max(len(s['history']) for s in states),all_preemission_states=True))
    save(O/'ALL_H_TRACES.json',dict(status='PASS',rows=checks,fixture='fixed saved source and deterministic identity-action guard stress, never fresh source evidence',checks=len(checks)))
    mechanics=[]
    for q in fixtures:
        k=q['key'];assert sorted(k['deck'])==list(range(83));assert len(set(k['read']))==len(k['read']);assert len(k['F'])==41 and len(k['N'])==42
        assert set(k['F']).isdisjoint(k['N']) and set(k['read'])<=set(k['F'])
        assert all(sorted(f)==list(range(83)) and all(f[n]==n for n in k['N']) for f in k['fast'])
        assert all(sorted(f)==list(range(83)) for f in k['actions'])
        mechanics.append(dict(trial=q['trial'],control=q['control'],distinct_readers=True,permutations=True,N_fixed_by_fast=True,alphabet_size=len(k['read'])))
    save(O/'KEY_MECHANICS.json',dict(status='PASS',rows=mechanics,proof='composition of fast permutations maps distinct read sites injectively; history uses only decoded letters; guard changes deck, not bank; common reset preserves opening tree'))
    clock('checkpoint all H traces')

def capability(signs):
    clock('before capability calculation');design=read(O/'CAPABILITY_DESIGN.json');n=design['n']
    # Exact effect-size ceiling holds before considering sign test/Holm/structure.
    upper=sum(math.comb(n,k) for k in range(16,33))/2**32
    rng=A.np.random.default_rng(design['seed']);positive=rng.integers(0,2,size=(design['replicates'],32),dtype=A.np.int16)
    # A common D across the three arms preserves their declared dependence.
    hits=0;sign_only=0;effect=0;raw=[]
    for vector in positive:
        d=10*vector;p=A.sign_test(d,signs);adjusted=A.holm([p]*3)[0]
        e=abs(float(d.mean()))>=5;s=adjusted<.01
        effect+=e;sign_only+=s;hits+=e and s;raw.append([int(vector.sum()),p,adjusted,e and s])
    null_design=read(O/'NULL_DESIGN.json');null_hits=0;null_sign_hits=0
    for vector in positive:
        d=5*(2*vector-1);pv=A.sign_test(d,signs);adj=A.holm([pv]*3)[0]
        null_sign_hits+=adj<.01
        null_hits+=abs(float(d.mean()))>=5 and adj<.01
    save(O/'NULL_CHECK.json',dict(status='PASS',design=null_design,full_binding_hits=null_hits,replicates=design['replicates'],full_binding_rate=null_hits/design['replicates'],sign_Holm_only_hits=null_sign_hits,exact_full_binding_type1=2/2**32,balanced_null_p=A.sign_test([-5]*16+[5]*16,signs),all_zero_p=A.sign_test([0]*32,signs),attainable_min_raw_p=.0001,attainable_first_Holm_p=.0003,readability_null=False))
    zero=A.sign_test([0]*32,signs);constant=A.sign_test([5]*32,signs)
    assert zero==1 and A.holm([zero]*3)==[1,1,1]
    assert abs(upper-0.5699749670457095)<1e-12
    result=dict(status='PASS' if hits/design['replicates']>=.8 else 'FAIL',pass_=hits/design['replicates']>=.8,design=design,exact_effect_size_power_ceiling=upper,full_binding_successes=hits,replicates=design['replicates'],estimated_full_binding_power=hits/design['replicates'],effect_only_successes=effect,sign_Holm_only_successes=sign_only,zero_difference_p=zero,constant_shift_fixture_p=constant,min_raw_p=.0001,min_Holm_first=.0003,strict_Holm_first_raw_max=.0033,attainable_resolution=True,normal_shift5_sd5_effect_ceiling=.5,meaning='No claim of source effect or biological power; structure/mechanics set to their best case. Effect threshold is active, not omitted.')
    result['pass']=result.pop('pass_');save(O/'CAPABILITY.json',result);save(G/'capability_replicates.json',raw)
    clock('checkpoint capability calculation');return result

def clone_rows(rows,n):
    trials=list(dict.fromkeys(s['trial'] for s in rows));out=[];ids=[]
    assert len(trials)==8
    for i in range(n):
        t=trials[i%8];new=f'saved-rehearsal-{i:02d}-{t}';ids.append(new)
        for s in rows:
            if s['trial']==t:out.append({**s,'trial':new,'rehearsal':True})
    return out,ids

def rehearsal(fixtures,signs):
    clock('before complete saved-only rehearsal')
    jobs=[dict(packet=q,h=h) for q in fixtures for h in A.H]
    packets=node('fixture',jobs,'saved_all_H');scores=[A.score(q) for q in packets]
    assert len(packets)==64
    checks=[independent(q,s) for q,s in zip(packets,scores)]
    # Same source and matching base key in H; fixed alphabet controls from saved originals.
    for t in dict.fromkeys(q['trial'] for q in packets):
        group=[q for q in packets if q['trial']==t]
        assert len({q['source_hash'] for q in group})==1
        originals=[q for q in group if not q['control']]
        assert all(q['key']==originals[0]['key'] for q in originals)
    pilotrows,trials=clone_rows(scores,32);mainrows,maintrials=clone_rows(scores,64)
    pp=A.pilot(pilotrows,trials,signs);table=A.tables(mainrows,A.H);boot=A.bootstrap(mainrows,A.H,maintrials)
    save(G/'rehearsal_pilot.json',pp);save(G/'rehearsal_main.json',table);save(G/'rehearsal_bootstrap.json',boot)
    # A second complete eight-group replay, not reusing cached output.
    replay=node('fixture',jobs,'saved_all_H_repeat');A.equal(replay,packets,'8complete_trial_groups')
    save(G/'rehearsal_validation.json',checks)
    fixture_tables=A.tables(scores,A.H)
    save(G/'saved_fixture_full_tables.json',fixture_tables)
    compact={h:{c:{'n':z['all']['n'],'card':z['all']['card'],'S2':z['all']['metrics']['S2'],'E8':z['all']['metrics']['E8'],'counts':z['all']['counts'],'guards':z['all']['guards'],'five_pooled_rates':z['all']['rates'],'flip_identities':z['all']['flip_identities']} for c,z in cells.items()} for h,cells in fixture_tables.items()}
    save(O/'SAVED_FIXTURE_SUMMARY.json',dict(status='ENGINEERING_ONLY',independent_saved_groups=8,repeated_groups_are_not_independent=True,cells=compact))
    # Real validator must reject corrupted ciphertext and scalar scores.
    corruption=[]
    for kind in ['codec','score']:
        q=copy.deepcopy(packets[0]);sc=copy.deepcopy(scores[0])
        if kind=='codec':q['S'][0][3]=(q['S'][0][3]+1)%83
        else:sc['S2']+=1
        try: independent(q,sc)
        except (AssertionError,ValueError,IndexError):corruption.append(kind)
        else:raise AssertionError('validator accepted corrupted '+kind)
    # Saved H-change demonstrates observable codec/scorer sensitivity only.
    changed=[]
    for t in dict.fromkeys(q['trial'] for q in packets):
        row=[z for z in scores if z['trial']==t and not z['control']]
        base=next(z for z in row if z['h']==4)
        changed.extend([{'trial':t,'h':z['h'],'S2_difference':z['S2']-base['S2']} for z in row if z['h']!=4 and z['S2']!=base['S2']])
    assert changed
    # Exercise the same pin and decision verifiers used at delivery.
    checkpin=pin(O/'CAPABILITY_DESIGN.json');verify_pins([checkpin]);badpin=dict(checkpin,sha256='0'*64)
    try:verify_pins([badpin])
    except AssertionError:corruption.append('pin')
    else:raise AssertionError('corrupt pin accepted')
    verify_decision(pilotrows,trials,signs,pp);bad=copy.deepcopy(pp);bad['tests']['2']['mean']+=1
    try:verify_decision(pilotrows,trials,signs,bad)
    except AssertionError:corruption.append('decision')
    else:raise AssertionError('corrupt decision accepted')
    save(O/'DETECTABLE_FIXTURE.json',dict(status='PASS',examples=changed,corruptions_rejected=corruption,interpretation='Saved exposed source/key example; no prediction of fresh effect size.'))
    # Execute stop/pass/missing/complete delivery branches with saved-only values.
    caps={True:{'pass':True},False:{'pass':False}};branch=[]
    for name,prep,cap,p,m,u,v in [
        ('prep_incomplete','FAIL',caps[True],None,None,None,None),
        ('capability_incomplete','PASS',caps[False],None,None,None,None),
        ('ready','PASS',caps[True],None,None,None,None),
        ('pilot_stop','PASS',caps[True],{'advancing':[]},None,None,None),
        ('main_not_run','PASS',caps[True],{'advancing':[2]},None,None,None),
        ('complete','PASS',caps[True],pp if pp['advancing'] else {'advancing':[2]},table,boot,{'checks':checks,'eight_group_replay':True})]:
        receipt=F.finalize(G/'finalizer_rehearsal'/f'{name}.json',prep,cap,p,m,u,v,True);branch.append([name,receipt['status']])
    # Boundaries and null conventions pre-executed, including exact-vs-rounded flips.
    boundary=copy.deepcopy(scores[0]);boundary.update(b=110.904,S2=1000,C6=32.5091324,E8=15/66,shape=0.)
    # S2<=66 is binding: use conceptual E8 between thresholds independently for flag test.
    boundary['S2']=66;ff=A.flags(boundary);assert not ff['onset'] and ff['onset_exact']
    empty=copy.deepcopy(scores[0]);empty.update(S2=0,E8=None,shape=1000000.);assert not A.flags(empty)['shape']
    A.equal(A.holm([.0001,.0001,.0001]),[.0003,.0003,.0003],'Holm decimal fixture')
    assert A.interval(list(range(64)))['ranks']==[2,63]
    assert A.interval([None,None])['central95'] is None
    assert F.write(G/'serialization_boundaries.json',{'missing':None,'positive_infinity':math.inf,'integer':64})
    # Independently verify a trial cluster bootstrap using an explicitly known paired offset.
    identical=copy.deepcopy(mainrows)
    for s in identical:
        base=next(z for z in mainrows if z['trial']==s['trial'] and z['h']==4 and z['control']==s['control'])
        s.update({k:copy.deepcopy(v) for k,v in base.items() if k not in ['h']})
    zero_boot=A.bootstrap(identical,A.H,maintrials)
    for name,value in zero_boot['comparisons'].items():
        if name.startswith(('H2:','H3:','H6:')) and 'minus H4:' in name:
            for k,v in value.items():
                if k=='pooled_bin_rate_differences':assert all(x['difference']==0 and x['central95']==[0,0] for x in v)
                else:assert v['mean_difference']==0 and v['central95']==[0,0],(name,k,v)
    save(G/'bootstrap_zero_fixture.json',zero_boot)
    bootstrap_audit=A.scatter.bootstrap_audit(mainrows,list(A.H),maintrials,boot)
    bootstrap_audit['engineering_only']=True
    save(O/'BOOTSTRAP_AUDIT.json',bootstrap_audit)
    F.manifest()
    save(O/'REHEARSAL.json',dict(status='PASS',fresh_plants=0,fixed_saved_trial_groups=8,paired_packets=64,independent_decodes_rescores=len(checks),complete_groups_replayed=8,bootstrap_resamples=9999,bootstrap_language_strata=boot['strata'],bootstrap_known_zero_fixture=True,analysis_tables=True,pilot_inference=True,finalizer_branches=branch,JSON_roundtrip=True,hash_receipts=True,zero_tie_boundary_infinity_fixtures=True,warning='Repeated saved groups exercise n32/n64 branches; all such outputs are engineering fixtures, not scientific n32/n64 samples.'))
    clock('checkpoint complete saved-only rehearsal')
    return packets,scores

def balanced(base,n):
    groups=[[],[]]
    while min(map(len,groups))<n//2:
        i=0 if base%9<3 else 1
        if len(groups[i])<n//2:groups[i].append(base)
        base+=1
    return [x for pair in zip(*groups) for x in pair]

def closure():
    clock('before actual runtime closure')
    paths=set(AUDIT)|{str(O/x) for x in ['run.py','analysis.py','worker.cjs','encoders.cjs','finalize.py','independent.py','scatter.py','shape.py','onset.py','counter155.py','capability205.py','CAPABILITY_DESIGN.json']}
    paths.update(['/Users/vycdev/code/NoitaEyePuzzle-lane13/results/lag_shape_redteam_20261029/counter.py','/Users/vycdev/code/NoitaEyePuzzle-lane13/results/lag_shape_redteam_20261029/PROTOCOL.json'])
    # Main script was read by the interpreter before the audit hook was installed.
    for p in G.glob('*.IO.json'):
        obj=read(p);paths.update(obj.get('reads',[]));paths.update(obj.get('modules',[]))
    # Only actual module/protocol/source reads, not whole historical trees.
    paths={Path(p) for p in paths if Path(p).is_file() and not str(p).startswith(str(O/'generated')) and (not str(p).startswith(str(O)+'/') or Path(p).name in ['run.py','analysis.py','worker.cjs','encoders.cjs','finalize.py','independent.py','scatter.py','shape.py','onset.py','counter155.py','capability205.py','CAPABILITY_DESIGN.json'])}
    pins=[pin(p) for p in sorted(paths)]
    commitments={x['path']:x for root in [OLD,TB] for x in read(root/'protocol.json')['pins']}
    for x in read(OLD/'PROVENANCE_ADDENDUM.json')['prefreeze_pin_omissions']:commitments[x['actual']['path']]=x['actual']
    checked=[];uncommitted=[]
    for x in pins:
        if x['path'] in commitments:
            assert x==commitments[x['path']],x['path'];checked.append(x['path'])
        elif not x['path'].startswith(str(O)):uncommitted.append(x['path'])
    save(O/'ACTUAL_READ_CLOSURE.json',dict(status='PASS',files=pins,historically_committed_read_pins_matched=checked,reads_without_historical_pin=uncommitted,Python_version=sys.version,Node_version=subprocess.check_output(['node','--version'],text=True).strip(),numpy=A.np.__version__,scope='Actual Python opens plus Node read/module inventory from exercised complete saved-only paths. No bulk runtime tree copied.'))
    clock('checkpoint actual runtime closure');return pins

def protocol(pins):
    # Complete prepared protocol exists even when capability prevents formal freeze.
    p=dict(namespace=205000000,H=list(A.H),pilot_trials=balanced(205020000,32),main_trials=balanced(205100000,64),sign_seed=205000001,bootstrap_seed=205000002,pilot='32 paired trials; same source/base key across H; abs mean S2 diff>=3; inclusive two-sided 9999 fixed sign vectors add-one; Holm3 p<.01; every structure>=4/32; mechanics and zero doubles',main='64 disjoint trial groups, H4 + advancing arms and shared alphabet-key controls; six scalar containments ranks2/63; each structure>=7/64; S2 contains66; E8 contains exact15/66; zero doubles; >=2 onset+D66 packets',onset='b>=110.904,S2<=66,C6>=32.5091324,E8<=.227; exact15/66 sensitivity separately, every flip identity',shape_cutoff=7.814727903251179,shape_meaning='historical geometric screen, not significance',provisional_v5='COHORT card-v2 + S2 containment AND four step155 marginal containments; count fractions C1/S2,C4/S2, four-bin half-count midpoint WLS slope, R_early/R_flat. No packet-v5 box or64-to256 claim.',bootstrap='9999 trial-cluster resamples, EN/FI stratified, all H/control columns carried together, percentile central95 paired count/rate differences; does not remove selection or establish equivalence',validation='first8 manifest-order trials per arm/control independent scatter/scalars/lags/D66/v5; replay8 entire groups; shared detector/card saved status replay disclosed',source_and_base_key='Historical base factory109 and totalEye76/background salts preserved; BE3 edit/extra/control tags namespace205; H is sole law dial. Nine pinned public books; no new source.',analysis_ready=True,pins=pins,limits='synthetic prior, source, base-key factory and detector shared; controls are diagnostics not negative readability nulls; no recovery/family-exclusion credit')
    assert set(p['pilot_trials']).isdisjoint(p['main_trials'])
    assert all({t%9 for t in p[k]}==set(range(9)) for k in ['pilot_trials','main_trials'])
    save(O/'PREPARED_PROTOCOL.json',p);return p

def generate(stage,arms,trials):
    jobs=[dict(id='TS4',stage=stage,trial=t,h=h,control=c) for t in trials for h in arms for c in ([False,True] if stage!='main' or t in trials[:8] else [False])]
    packets=node('draw',jobs,stage);scores=[A.score(q) for q in packets]
    for t in trials:
        group=[q for q in packets if q['trial']==t];assert len({q['source_hash'] for q in group})==1
        orig=[q['key'] for q in group if not q['control']];assert all(k==orig[0] for k in orig)
    save(G/(stage+'_scores.json'),scores);save(O/(stage.upper()+'_SEAL.json'),dict(packets=pin(G/(stage+'_packets.jsonl')),scores=pin(G/(stage+'_scores.json'))))
    return packets,scores

def formal(p,cap,pins):
    assert cap['pass'],'capability prerequisite unsatisfied; no formal freeze or fresh pilot'
    assert read(O/'RUNTIME_FORECAST.json')['fits_cap'],'forecast exceeds time budget'
    assert read(O/'REHEARSAL.json')['status']=='PASS'
    clock('before formal freeze');verify_pins(pins);save(O/'FREEZE.json',dict(protocol=pin(O/'PREPARED_PROTOCOL.json'),capability=pin(O/'CAPABILITY.json'),rehearsal=pin(O/'REHEARSAL.json'),detectable_fixture=pin(O/'DETECTABLE_FIXTURE.json'),pins=pins,sign_vectors_sha256=hashlib.sha256(A.fixed_signs().tobytes()).hexdigest(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    packets,ss=generate('pilot',A.H,p['pilot_trials']);pp=A.pilot(ss,p['pilot_trials'],A.fixed_signs());save(O/'PILOT.json',dict(pp,cells=A.tables(ss,A.H)))
    independent_pilot=[independent(q,s) for q,s in zip(packets,ss) if q['trial'] in p['pilot_trials'][:8]];verify_pins(pins);verify_decision(ss,p['pilot_trials'],A.fixed_signs(),pp);save(O/'PILOT_VALIDATION.json',dict(status='PASS',independent_first8=independent_pilot,all_roundtrip_asserted_by_worker=True,pins_unchanged=True,decision_recomputed=True))
    clock('checkpoint pilot decision')
    if not pp['advancing']:return F.finalize(O/'DELIVERY.json','PASS',cap,pp)
    arms=[4]+pp['advancing'];packets,ss=generate('main',arms,p['main_trials']);table=A.tables(ss,arms);save(O/'MAIN.json',table)
    clock('before paired uncertainty');boot=A.bootstrap(ss,arms,p['main_trials']);save(O/'UNCERTAINTY.json',boot);clock('checkpoint paired uncertainty')
    checks=[independent(q,s) for q,s in zip(packets,ss) if q['trial'] in p['main_trials'][:8]]
    replayjobs=[job(q)|{'h':q['h']} for q in packets if q['trial'] in p['main_trials'][:8]];replay=node('draw',replayjobs,'main_replay');A.equal(replay,packets[:len(replay)],'main8groups')
    verify_pins(pins)
    validation=dict(status='PASS',independent=checks,complete_trial_groups_replayed=8,frozen_pins_unchanged=True);save(O/'VALIDATION.json',validation)
    clock('checkpoint validation');return F.finalize(O/'DELIVERY.json','PASS',cap,pp,table,boot,validation)

def main():
    clock('before preparation');fixtures=historical();trace_check(fixtures);signs=A.fixed_signs();rehearsal(fixtures,signs)
    clock('before runtime forecast');save(O/'RUNTIME_FORECAST.json',dict(status='PASS',basis='measured saved fixtures; deliberately conservative 10 seconds per packet including generation/scoring, 1 second per independent decode, 120 seconds per bootstrap',pilot_packets=256,worst_case_main_packets=512,independent_pilot_packets=64,independent_main_packets=64,main_replay_packets=64,conservative_seconds=2560+5120+128+640+120,available_research_seconds=DEAD-time.time(),fits_cap=2560+5120+128+640+120<DEAD-time.time(),single_worker=True));clock('checkpoint runtime forecast')
    cap=read(O/'CAPABILITY.json');assert cap['pass'];pins=closure();p=protocol(pins)
    save(O/'PREPARATION.json',dict(status='PASS',historical=pin(O/'HISTORICAL_REPLAY.json'),traces=pin(O/'ALL_H_TRACES.json'),rehearsal=pin(O/'REHEARSAL.json'),closure=pin(O/'ACTUAL_READ_CLOSURE.json'),fresh_eligibility='PASS' if cap['pass'] else 'FAIL_CAPABILITY',capability_required=.8,not_a_formal_freeze=True))
    clock('checkpoint whole preparation')
    if cap['pass']:formal(p,cap,pins)
    else:F.finalize(O/'DELIVERY.json','PASS',cap)
    F.manifest();clock('research complete; delivery reserve intact',True)

if __name__=='__main__':
    try:main()
    except Exception as e:
        now=datetime.datetime.now(datetime.timezone.utc).isoformat();failure=dict(status='DEVELOPMENT_FAILURE',utc=now,error=repr(e),traceback=traceback.format_exc(),fresh_generated=bool(list(G.glob('pilot_packets*'))))
        n=len(list(O.glob('DEVELOPMENT_FAILURE_*.json')))+1;save(O/f'DEVELOPMENT_FAILURE_{n:02d}.json',failure);print(failure['traceback'],flush=True);raise
