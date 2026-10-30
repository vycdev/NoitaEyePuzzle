"""Step547 serial synthetic calibration. No rung or actual-input entry point."""
from sampling547 import *
from scoring547 import rescore
from finalize547 import *
ORIGIN=REPO/'results/language_prior_tiebreak_conditional_n7_20261030'

def verify_pins():
    for name,pin in read('COPY_PINS.json')['files'].items():assert digest(ORIGIN/name)==pin,(name,'historical drift')
    assert digest(ROOT/'generated/language_model.json')=='d69c62ed11563544df6923ff99a370eaf7d82ffaaf4c8d811bd3bb8816fd40e6'
    if (ROOT/'PROTOCOL.json').exists():
        for name,pin in read('PROTOCOL.json')['code_sha256'].items():assert digest(ROOT/name)==pin,(name,'frozen drift')

def freeze():
    clock('stage1_before');assert not (ROOT/'PROTOCOL.json').exists()
    names=['base531.py','scoring531.py','sampling531.py','oracle531.py','model518.py','source448.py','source_probability.py','source_bounds.py','language436.py','enumerate_n9_531.cpp','STAGE1.json','PROTOCOL.json','SOURCE_REBUILD_ORIGINAL.json']
    save('COPY_PINS.json',dict(origin=str(ORIGIN.relative_to(REPO)),files={n:digest(ORIGIN/n) for n in names}))
    verify_pins()
    save('PROTOCOL.json',dict(task=547,lane=2,N=9,L=13,characters=125,seed_start=547100000,source='POS: unchanged531 B2-sampled latent source, with params.n=9; same L13 geometry and f=3,m=1. Matched-prior calibration, compare531 POS26/40, not REAL.',
        workers=1,cap_seconds=10800,collection_cutoff_seconds=7200,collection_cutoff_from='START.monotonic, including setup and controls',target_material_ties=60,minimum_ties_for_verdict=30,
        model_sha256=digest(ROOT/'generated/language_model.json'),source_geometry_sha256=digest(ROOT/'SOURCE_DESIGN.json'),
        enumerator='Byte-identical531 enumerate_n9_531.cpp, compiled-O3-std=c++17; complete125117395200legal tuples and10160640reader/shuffle blocks required. Capped packets ungraded.',
        A='Unchanged exact Fraction coefficient masses and uniform correlated latent source. Full physical catalogue, including zero-source classes. Lexical class-MAP tie breaking.',
        B2='Unchanged448/531 order5 alpha1/2 source scorer. Integrate all latent geometries and six global namings. Float64 arithmetic. Global class-MAP exact truth is win; outside A tie is loss.',
        material_tie='Unchanged531: truth in exact A maximum set and some tied alternative has50*minimum global naming distance>125. Full tie width retained, including gate-equivalent alternatives.',
        selection='A-only output sealed before truth membership/distance screening. No B2 computed for selection. Record every attempted candidate, completed disposition and source rejection attempts. No resampling based on B2.',
        sealing='After selection closes, score B2 for all retained ties and seal all candidate A snapshots, inputs and final outputs together before B2 grading. Solver and evaluator directories separate; procedural blinding only.',
        uncertainty='Exact two-sided95% Clopper-Pearson binomial interval; endpoints certified by rational inversion in dyadic brackets of width2^-56. Use bracket lower endpoint conservatively for lower-bound power and chance comparison.',
        chance='Exact inclusive rational Poisson-binomial upper tail, per-tie probability1/w. Strict p<1/100.',
        power='Repeat observed retained widths in generation order, starting with first width, for each future n. Smallest critical k with exact PB tail<.01. Common Bernoulli alternative at p_hat=wins/ties and conservative CP lower bound, as531. Exact alternative tail>=4/5. Scan n1..4096; if no crossing report n*>4096, not infinite. If p<=all null per-tie probabilities, stochastic dominance proves no finite n*. Certify every pre-crossing critical-count plateau maximum with exact integer binomial tails.',
        compute_hours='n* times mean completed end-to-end packet wall time divided by observed material tie rate, divided by3600. Include generation and A scoring; B2 rescoring excluded and reported separately.',
        decision=dict(POWERED_N9='n* at p_hat<=60 AND hours<=8 AND CP lower>observed mean chance',MARGINAL_N9='same feasible n* and hours, CP lower<=observed mean chance',PRIOR_TOO_WEAK_N9='otherwise; rest rung(c)>=5steps',FAILED_CONTROL='any oracle/scoring/finalizer mismatch; stop',INCOMPLETE='fewer than30ties or hard3hour limit; no statistical verdict'),
        controls='Actual finalizer exercises every verdict and strict/inclusive boundary, plus uniquely B2-winning and losing score fixtures. Original531 first two oracle fixture generators, seeds518900000/1, regenerated withN9 and compared to independent scatter decoder on full class sets and coefficient counts.',
        excluded='Calibration cases never reused as rung evidence. No sealed rung in547; no Eyes, private fixture, historical Eye answer, games/saves/login/contact/post/process/settings/eventlogs; no shared ledger changes or other clone writes.',
        owned=['results/language_prior_n9_calibration_20261030/','notes/LANGUAGE_PRIOR_N9_CALIBRATION_20261030.md','notes/pending/step547_IDEAS_ROWS.md'],
        input_allowlist=['exact531 source/code/model/protocol/STAGE1 files in COPY_PINS.json','448 SOURCE_DESIGN via local copy','local synthetic547 generated files'],
        code_sha256={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp')},checkpoint=clock('stage1_protocol_before_any_new_case')))
    try:
        rehearse()
        for name in ['enumerate_n9_531','scatter547']:
            subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/(name+'.cpp')),'-o',str(ROOT/'generated'/name)],check=True)
        save('BUILD.json',dict(compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],commands=['clang++ -O3 -std=c++17 '+name+'.cpp -o generated/'+name for name in ['enumerate_n9_531','scatter547']],executables={name:digest(ROOT/'generated'/name) for name in ['enumerate_n9_531','scatter547']}))
        fixtures=oracle_checks()
        save('STAGE1.json',dict(status='PASS',fixtures=fixtures,checkpoint=clock('stage1_checkpoint')))
    except Exception as e:
        save('STAGE1.json',dict(status='FAILED_CONTROL',reason=repr(e),checkpoint=clock('stage1_failed_control')));raise
    print('Stage1 PASS',flush=True)

def oracle_checks():
    receipts=[]
    for i in range(2):
        clock('stage1_N9_oracle_'+str(i)+'_before');tag=518900000+i;r=random.Random(tag);p=dict(n=9,a=3,f=3,m=1)
        key=old.make_key(p,r);text=[[r.randrange(3) for _ in range(1+(i+b)%7)] for b in range(9)];ct=old.encode(key,text);p['lengths']=list(map(len,ct));stem='oracle'+str(tag)+'_N9'
        save(f'generated/solver/{stem}.input.json',dict(tag=tag,params=p,ciphertext=ct))
        got=enumerate_packet(stem)
        native=ROOT/f'generated/solver/{stem}.native';scatter=native.with_suffix('.scatter.tsv')
        proc=subprocess.run([str(ROOT/'generated/scatter547'),str(native),str(scatter)],capture_output=True,text=True,check=True,timeout=max(1,clock(stem+'_scatter_before')['remaining_seconds']-1200))
        expected=collections.defaultdict(collections.Counter)
        for line in scatter.read_text().splitlines():
            state,flat,count=line.split('\t');expected[tuple(map(int,flat))][int(state)]+=int(count)
        actual={tuple(row['plaintext']):collections.Counter({int(k):v for k,v in row['coefficients'].items()}) for row in got['classes']}
        assert actual==expected,(stem,len(actual),len(expected))
        stats=json.loads(proc.stderr);assert stats['complete_keys']==got['stats']['complete_keys']
        row=dict(tag=tag,N=9,classes=len(actual),coefficient_cells=sum(len(x) for x in actual.values()),class_set_mismatches=0,count_mismatches=0,native_stats=got['stats'],scatter_stats=stats,scatter_sha256=digest(scatter),checkpoint=clock(stem+'_checkpoint'))
        receipts.append(row);save('ORACLE_PROGRESS.json',dict(fixtures=receipts));print(json.dumps(row),flush=True)
    return receipts

def collect():
    clock('stage2_before');verify_pins();assert read('STAGE1.json')['status']=='PASS'
    start=read('START.json');deadline=start['monotonic']+7200;save('COLLECTION_LIMIT.json',dict(deadline_monotonic=deadline))
    selected=[];candidates=[];a_seals={};i=0
    while len(selected)<60 and time.monotonic()<deadline:
        clock('stage2_candidate_before');tag=547100000+i;beg=time.monotonic();stem=make_synthetic(tag,13,'POS')
        try:
            select(stem,False)
        except TimeoutError as e:
            candidates.append(dict(stem=stem,tag=tag,complete=False,keep=False,reason='incomplete_time_limit',packet_total_seconds=time.monotonic()-beg,partial_stats=read(f'generated/solver/{stem}.partial_stats.json'),blocker=str(e)))
            break
        shutil.copyfile(ROOT/f'generated/solver/{stem}.output.json',ROOT/f'generated/solver/{stem}.A_snapshot.json')
        a_seals[stem]=dict(input=digest(ROOT/f'generated/solver/{stem}.input.json'),output=digest(ROOT/f'generated/solver/{stem}.A_snapshot.json'),catalogue=digest(ROOT/f'generated/solver/{stem}.catalogue.json'),checkpoint=clock(stem+'_A_sealed_before_selection'))
        save('A_SEALS.json',dict(files=a_seals))
        row=tie_grade(stem);tie=row['tie'];assert 'B2' not in read(f'generated/solver/{stem}.output.json')['arms']
        reason='material_tie' if tie['material'] else 'strict_A_miss' if tie['strict_miss'] else 'untied' if tie['width']==1 else 'nonmaterial_tie'
        if tie['material']:selected.append(stem)
        ans=read(f'generated/evaluator/{stem}.answer.json');stats=read(f'generated/solver/{stem}.catalogue.json')['stats']
        candidates.append(dict(stem=stem,tag=tag,source='POS',complete=True,keep=tie['material'],reason=reason,tie=tie,source_rejection_attempts=ans['attempts'],packet_wall_seconds=stats['seconds'],packet_total_seconds=time.monotonic()-beg,classes=row['classes']))
        i+=1
        save('STAGE2_SELECTION.json',dict(selected=selected,candidates=candidates,complete_packets=i,attempted_packets=len(candidates),material_ties=len(selected),checkpoint=clock('stage2_selection_checkpoint')))
        print(f"Stage2: {i} complete packets, {len(selected)} ties; latest {reason},width={tie['width']},seconds={stats['seconds']}",flush=True)
    save('STAGE2_SELECTION.json',dict(selected=selected,candidates=candidates,complete_packets=sum(c['complete'] for c in candidates),attempted_packets=len(candidates),material_ties=len(selected),stop_reason='target_60_ties' if len(selected)==60 else 'two_hour_total_elapsed_limit',checkpoint=clock('stage2_collection_checkpoint')))
    # The cutoff applies only to collecting catalogues, not subsequent scoring.
    (ROOT/'COLLECTION_LIMIT.json').unlink()
    before=time.monotonic()
    for stem in selected:rescore(stem)
    save('B2_TIMING.json',dict(ties=len(selected),seconds=time.monotonic()-before))
    files={}
    for c in candidates:
        stem=c['stem']
        for suffix in (['input','output','catalogue','A_snapshot'] if c['complete'] else ['input','partial_stats']):
            name=f'generated/solver/{stem}.{suffix}.json';files[name]=digest(ROOT/name)
    files['STAGE2_SELECTION.json']=digest(ROOT/'STAGE2_SELECTION.json');files['A_SEALS.json']=digest(ROOT/'A_SEALS.json')
    save('STAGE2_SEAL.json',dict(files=files,protocol_sha256=digest(ROOT/'PROTOCOL.json'),checkpoint=clock('stage2_all_A_B2_sealed_before_grading')))
    print('Stage2 sealed; no B2 outcomes graded',flush=True)

def diagnostic(stem):
    g=tie_grade(stem);out=read(f'generated/solver/{stem}.output.json');ans=read(f'generated/evaluator/{stem}.answer.json');truth=list(canon(x for b in ans['plaintext'] for x in b));rows=out['rows']
    m=metric_rows(rows,truth);assert m['win']==g['tie']['material_win'] and g['tie']['material']
    tr=next(r for r in rows if r['plaintext']==truth);top=[r for r in rows if Q(r['A_weight'])==Q(g['tie']['top_weight'])]
    margins=[tr['B2_log2']-r['B2_log2'] for r in top if r is not tr]
    return dict(stem=stem,tag=g['tag'],**m,per_rival_margin_bits=margins,posterior_gain_bits=g['gain_bits'],B2_numerical_tie=any(x==0 for x in margins),B2_selected_in_A_top=out['arms']['B2']['selected'] in [r['plaintext'] for r in top],grade=g)

def describe(xs):
    return dict(mean=statistics.mean(xs),quantiles=np.quantile(xs,[0,.25,.5,.75,1]).tolist()) if xs else dict(mean=None,quantiles=None)

def grade_calibration():
    clock('stage3_before');verify_pins();sealrecord=read('STAGE2_SEAL.json')
    for name,pin in sealrecord['files'].items():assert digest(ROOT/name)==pin
    selection=read('STAGE2_SELECTION.json');rows=[diagnostic(s) for s in selection['selected']];n=len(rows);wins=sum(r['win'] for r in rows);widths=[r['width'] for r in rows]
    cs=[c for c in selection['candidates'] if c['complete']];chance=sum((Q(1,w) for w in widths),Q(0));p=Q(wins,n)
    summary=dict(n=n,packets_complete=len(cs),packets_attempted=len(selection['candidates']),tie_rate=n/len(cs),reason_counts=dict(collections.Counter(c['reason'] for c in selection['candidates'])),width_schedule=widths,width_counts=dict(collections.Counter(widths)),wins=wins,chance_expected=float(chance),chance_expected_exact=str(chance),chance_rate=float(chance/n),chance_rate_exact=str(chance/n),p_value=float(pb_tail(widths,wins)),exact_p_value=str(pb_tail(widths,wins)),p_hat=float(p),p_hat_exact=str(p),interval95=clopper_pearson(wins,n),margin_bits=describe([r['margin_bits'] for r in rows]),posterior_gain_bits=describe([r['posterior_gain_bits'] for r in rows]),packet_seconds=describe([c['packet_wall_seconds'] for c in cs]),packet_total_seconds=describe([c['packet_total_seconds'] for c in cs]),rows=rows,checkpoint=clock('stage3_grading_checkpoint'))
    save('STAGE3.json',summary);print(json.dumps({k:v for k,v in summary.items() if k!='rows'}),flush=True)
    seconds_per_tie=summary['packet_total_seconds']['mean']/summary['tie_rate']
    clock('stage3_power_before')
    power=dict(width_schedule=widths,extension_rule='Cyclic repeat in generation order',alternative='common Bernoulli',p_hat=str(p),lower_p=summary['interval95']['conservative_lower'],chance_rate_exact=summary['chance_rate_exact'],seconds_per_tie=seconds_per_tie,plugin=minimum_power(widths,p,seconds_per_tie),lower=minimum_power(widths,Q(summary['interval95']['conservative_lower']),seconds_per_tie),checkpoint=clock('stage3_power_checkpoint'))
    save('POWER.json',power);print(json.dumps({k:v for k,v in power.items() if k not in ('plugin','lower')}),flush=True)
    for name in ('plugin','lower'):print(name,json.dumps({k:v for k,v in power[name].items() if k!='prior_n_plateau_certificates'}),flush=True)

def audit():
    clock('audit_before');verify_pins();receipts=read('STAGE2_SEAL.json')
    for name,pin in receipts['files'].items():assert digest(ROOT/name)==pin
    counts=truths=0
    for c in read('STAGE2_SELECTION.json')['candidates']:
        if not c['complete']:continue
        stem=c['stem'];pkt=read(f'generated/solver/{stem}.input.json');out=read(f'generated/solver/{stem}.output.json');snap=read(f'generated/solver/{stem}.A_snapshot.json');assert set(snap['arms'])=={'A'}
        assert digest(ROOT/f'generated/solver/{stem}.A_snapshot.json')==read('A_SEALS.json')['files'][stem]['output']
        got=tie_grade(stem)['tie'];got.pop('material_win');oldtie=dict(c['tie']);oldtie.pop('material_win');assert got==oldtie
        for r in out['rows']:assert physical(r['key'],split(r['plaintext'],pkt['params']['lengths']))==pkt['ciphertext'];counts+=1
        ans=read(f'generated/evaluator/{stem}.answer.json');assert physical(ans['key'],ans['plaintext'])==pkt['ciphertext'];truths+=1
    s=read('STAGE3.json')
    for row in s['rows']:assert diagnostic(row['stem'])==row
    # Independent grouped polynomial reproduces the PB tail without per-case DP.
    poly=[1];den=1
    for w,count in collections.Counter(s['width_schedule']).items():
        factor=[math.comb(count,k)*(w-1)**(count-k) for k in range(count+1)];nxt=[0]*(len(poly)+len(factor)-1)
        for i,x in enumerate(poly):
            for j,y in enumerate(factor):nxt[i+j]+=x*y
        poly=nxt;den*=w**count
    assert Q(sum(poly[s['wins']:]),den)==Q(s['exact_p_value'])
    # Scipy independently checks interval inversion and numerical power at n*.
    from scipy.stats import beta
    cp=s['interval95'];lo=0. if s['wins']==0 else float(beta.ppf(.025,s['wins'],s['n']-s['wins']+1));hi=1. if s['wins']==s['n'] else float(beta.ppf(.975,s['wins']+1,s['n']-s['wins']))
    assert abs(lo-cp['lower'])<1e-12 and abs(hi-cp['upper'])<1e-12
    save('FINAL_AUDIT.json',dict(status='PASS',planted_truths=truths,catalogue_representatives=counts,stage_seal_files=len(receipts['files']),A_only_selection=True,independent_grouped_PB=True,independent_CP=True,frozen_pins_preserved=True,checkpoint=clock('audit_checkpoint')))
    print(json.dumps(read('FINAL_AUDIT.json')),flush=True)

def finish():
    control=read('STAGE1.json')['status']=='PASS';s=read('STAGE3.json') if (ROOT/'STAGE3.json').exists() else None;p=read('POWER.json') if (ROOT/'POWER.json').exists() else None
    d=dict(control=control,ties=s['n'] if s else 0,stage3=s,power=p,clock=clock('final_report_checkpoint'))
    verdict=decide(d)
    if verdict=='POWERED_N9':n=p['plugin']['n_star'];d['next']=f'Run a fresh sealed N9 POS/NEG/REAL rung withn={n}ties and the frozen547 cyclic width schedule and source/solver settings; never reuse547calibration cases.'
    elif verdict=='PRIOR_TOO_WEAK_N9':d['next']='Rest N9 rung(c) for at least5steps and calibrate a substantively different synthetic source length before any new language-prior rung.'
    else:d['next']='Complete a larger fresh N9 material-tie calibration under the same frozen source and solver before considering any sealed rung.'
    if verdict=='INCOMPLETE':d['blocker']='The two-hour total-elapsed catalogue cutoff yielded fewer than30material ties; the pre-registered rule forbids a power verdict. Descriptive grading and exact power are still reported.'
    if not control:d['blocker']=read('STAGE1.json').get('reason')
    print(finalize(d),flush=True)

def manifest():
    files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),checkpoint=clock('manifest_checkpoint')))

if __name__=='__main__':
    if not (ROOT/'PRIORITY.json').exists():
        try:save('PRIORITY.json',dict(nice=os.nice(10),workers=1))
        except PermissionError:save('PRIORITY.json',dict(nice_adjustment='denied by sandbox; single worker retained',workers=1))
    globals()[sys.argv[1]]()
