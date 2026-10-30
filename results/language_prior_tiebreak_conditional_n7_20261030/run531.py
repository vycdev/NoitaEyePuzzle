"""One-worker conditional material-tie experiment. Synthetic inputs only."""
from sampling531 import *
from scoring531 import rescore
from finish531 import *

ORIGIN=REPO/'results/language_prior_rung_c_n7_short_20261030'

def verify_pins():
    for name,pin in read('COPY_PINS.json')['sha256'].items():assert digest(ORIGIN/name)==pin,(name,'historical drift')
    for path,pin in read('SOURCE_REBUILD_ORIGINAL.json')['source_pins'].items():assert digest(REPO/path)==pin
    assert digest(ROOT/'generated/language_model.json')=='d69c62ed11563544df6923ff99a370eaf7d82ffaaf4c8d811bd3bb8816fd40e6'
    assert digest(ROOT/'generated/word_shapes.json')=='dc847b25b979ced64315cf93dcb4266f6bdf377739c2cc5cbbf069fbeff65631'
    if (ROOT/'PROTOCOL.json').exists():
        for name,pin in read('PROTOCOL.json')['code_sha256'].items():assert digest(ROOT/name)==pin,(name,'frozen code drift')

def freeze():
    clock('stage0_before');assert not (ROOT/'PROTOCOL.json').exists();verify_pins()
    p=dict(task=531,N=7,L=13,characters=125,budget_seconds=12600,workers=1,
        material_tie='UNCHANGED 525: truth in exact Fraction A maximum set; at least one tied rival has 50*minimum_global_naming_distance>125. Full top tie width w includes all classes, including <=2% alternatives.',
        source='Unchanged 525/518 geometry, fork tree, motif placements and 12% edits. REAL uses frozen books final20%; POS uses reset B2 strings; NEG uses pooled B2 unigram iid strings. Frequency match is in the population, not forced finite histograms.',
        baseline='Complete physical class catalogue including zero-source classes; exact TC Fraction masses times 349 uniform-latent correlated likelihood; lexical MAP ties.',
        B2='Byte-pinned 448 pooled order5 alpha1/2 Markov scorer. Full latent geometry and six global namings marginalized; Float64 scorer unchanged. Global classMAP, lexical exact numerical ties, outside-A-tie is loss.',
        B2_model_sha256=digest(ROOT/'generated/language_model.json'),dictionary_sha256=digest(ROOT/'generated/word_shapes.json'),
        conditional_sampling='Fresh independent seed per candidate. Select with A only after per-case A seal: keep ONLY material-tie cases. Record all generated candidates, discarded reason and source-rejection attempts. B2 is not computed or revealed for selection. Stop at specified kept count or generated cap; no resampling by B2 quality.',
        sealing='A-only per-case output sealed before membership/distances screening. After conditional collection, B2 outputs for all retained cases and nulls sealed as a stage before any B2 truth-win/margin grading. All generated/discarded A artifacts included in stage seals. Procedural answer separation, not OS blinding.',
        stage1=dict(calibration='All15 material ties in 525 sealed L13 CALIBRATION; explicitly excluded diagnostics, not fresh pilot cases.',POS_start=531000000,POS_kept=40,POS_generated_cap=None,
            estimator='p_POS=exact B2 global truth wins/40 in fresh POS material ties only. Old REAL calibration reported separately, no pooling. Common Bernoulli alternative with this plug-in probability.',
            power='Use observed40 POS widths for prospective n40 null schedule, probabilities1/w. Smallest k with exact inclusive rational PB upper tail<1/100. Exact binomial(40,p_POS) P(W>=k) must be>=4/5; otherwise PRIOR_TOO_WEAK_N7, skip stages2/3. This is estimated prospective power, not a confidence guarantee.',
            margins='Truth B2_log2 minus each exact A-tied rival B2_log2; primary margin is minimum over rivals. Exhaustive finite sums with original Float64 arithmetic; report quartiles, mean, exact numerical tie/win indicators and posterior gain. Stage1 is excluded power prediction, not a graded recovery rung.'),
        stage2=dict(arms=['POS','NEG','REAL'],kept_per_arm=20,cap_generated_per_arm=80,starts=dict(POS=531100000,NEG=531110000,REAL=531120000),REAL_languages='alternate EN/FI by generated candidate index, not by accepted count',null_start=531130000,null_count=12,
            pass_rule='All arms complete20ties; POS exact PB p<1/20; POSwins-NEGwins>=3; NEGwins inside inclusive equal-tailed95% PB chance band; all12nullsclean. Otherwise UNPOWERED_CONDITIONAL, no stage3. REAL is measured but not a pilot pass criterion.'),
        stage3=dict(arm='REAL',start=531200000,kept=40,cap_generated=160,REAL_languages='alternate EN/FI by generated candidate index',null_start=531210000,null_count=12,
            pass_rule='Complete40ties and all12nullsclean: exact inclusive PB p<1/100 -> TIEBREAK_PASS; 1/100<=p<1/10 -> TIEBREAK_WEAK; otherwise TIEBREAK_NONE. Insufficient ties or dirty nulls -> TIEBREAK_NONE; never claim the nominal rung passed.',
            bits='Primary equivalent bits/tie=mean log2 B2 truth posterior minus log2 A truth posterior, normalized over full catalogue. Also report conditional-A-tie posterior gain and descriptive log2(observed win rate/mean chance rate); zero wins gives null for logarithm.'),
        stage4=dict(always=True,N=9,L=13,tag=531300000,key_seed=531300001,cap_seconds=1500,probe='Full unchanged enumerator generalized to N9 by525; one fresh REAL English packet. Progress is completed sorted-reader/shuffle blocks and accumulated legal tuples. Extrapolate elapsed/fraction. Never grade partial N9 output.'),
        chance='Exact rational inclusive upper PB tail with probabilities1/w. NEG band is inclusive integer equal-tailed95% predictive interval (quantiles.025,.975). Strict p boundaries.',
        nulls='12 independent uniform random N7 ciphertext packets per performed pilot/rung, matched lengths. Same pipeline. Clean iff B2 maxposterior<.5 and frozen word_shape detector not readable. Detector tries6namings, bodywise spaces, words>=4, trainingcount>=5, >=5words and >=80%hits.',
        rest_rule='PRIOR_TOO_WEAK_N7, UNPOWERED_CONDITIONAL or TIEBREAK_NONE => N7 rung(c) rests. Continue at N9 only if Stage4 block-based full-time extrapolation<3600seconds/packet; no automatic new task.',
        controls='Two original518oracle fixtures; mismatch FAILED_CONTROL. Rehearse all finalizer verdicts and strict boundaries before generating any new case. Incomplete only for external blocker or hard measured time limit.',
        time_rule='Check monotonic clock before each stage and each N7 enumeration; checkpoint after each stage. Reserve2000seconds for mandatory N9 probe and closeout. Time reserve exhaustion is a hard task time-limit outcome, not a statistical stop.',
        verdicts=['FAILED_CONTROL','PRIOR_TOO_WEAK_N7','UNPOWERED_CONDITIONAL','TIEBREAK_PASS','TIEBREAK_WEAK','TIEBREAK_NONE','INCOMPLETE'],
        owned=['results/language_prior_tiebreak_conditional_n7_20261030/','notes/LANGUAGE_PRIOR_TIEBREAK_CONDITIONAL_N7_20261030.md','notes/pending/step531_IDEAS_ROWS.md'],
        input_allowlist=['step525 exact named protocol/calibration/L13 seals and corresponding generated input/output/catalogue/answer files','step525 generated model/dictionary/books','step518 historical oracle algorithm via525 copy','nine public book paths in SOURCE_REBUILD_ORIGINAL.json','local task files'],
        forbidden='No Eye/private/historical Eye answer access; no steps523/524paths, otherclonewrites, sharedledger/map/README/AGENTS edits; no unrelated processes or system settings.',
        code_sha256={x.name:digest(x) for x in ROOT.iterdir() if x.suffix in ('.py','.cpp')},checkpoint=clock('stage0_protocol_before_new_generation'))
    save('PROTOCOL.json',p);rehearse()
    from oracle531 import tiny_checks
    try:
        fixtures=tiny_checks();save('SMOKE.json',dict(status='PASS',fixtures=fixtures,checkpoint=clock('stage0_checkpoint')))
    except Exception as e:
        save('SMOKE.json',dict(status='FAIL',reason=repr(e),checkpoint=clock('stage0_failed_control')));raise
    print('Stage0 protocol, finalizer rehearsal and two independent oracle fixtures PASS',flush=True)

def conditional(stage,arm,start,kept_target,cap):
    assert read('SMOKE.json')['status']=='PASS';verify_pins();clock(stage+'_'+arm+'_collection_before')
    selected=[];candidates=[]
    i=0
    while len(selected)<kept_target and (cap is None or i<cap):
        if clock(stage+'_'+arm+'_draw')['remaining_seconds']<2000:raise TimeoutError('Task time limit: mandatory N9 and closeout reserve reached')
        tag=start+i;stem=generate(tag,13,'en' if i%2==0 else 'fi') if arm=='REAL' else make_synthetic(tag,13,arm)
        select(stem,False);seal('A_'+stem,[stem]);shutil.copyfile(ROOT/f'generated/solver/{stem}.output.json',ROOT/f'generated/solver/{stem}.A_snapshot.json');row=tie_grade(stem);tie=row['tie']
        reason='material_tie' if tie['material'] else 'strict_A_miss' if tie['strict_miss'] else 'untied' if tie['width']==1 else 'nonmaterial_tie'
        if tie['material']:selected.append(stem)
        ans=read(f'generated/evaluator/{stem}.answer.json')
        candidates.append(dict(stem=stem,tag=tag,source_language=row['language'],keep=tie['material'],reason=reason,tie=tie,source_rejection_attempts=ans['attempts']))
        i+=1
        save(stage+'_'+arm+'_SELECTION.json',dict(arm=arm,target=kept_target,cap=cap,selected=selected,candidates=candidates,generated=i,checkpoint=clock(stage+'_'+arm+'_selection_progress')))
        if len(selected)%10==0 or len(selected)==kept_target:print(f'{stage} {arm}: {len(selected)}/{kept_target} ties from {i} draws',flush=True)
    return dict(arm=arm,selected=selected,candidates=candidates,generated=i,complete=len(selected)==kept_target)

def diagnostic_row(stem):
    g=tie_grade(stem);out=read(f'generated/solver/{stem}.output.json');ans=read(f'generated/evaluator/{stem}.answer.json')
    truth=canon(x for b in ans['plaintext'] for x in b);rows=out['rows'];tr=next(r for r in rows if tuple(r['plaintext'])==truth)
    maximum=max(Q(r['A_weight']) for r in rows);top=[r for r in rows if Q(r['A_weight'])==maximum];assert g['tie']['material']
    margins=[tr['B2_log2']-r['B2_log2'] for r in top if r is not tr]
    selected=out['arms']['B2']['selected'];selected_in_top=any(r['plaintext']==selected for r in top)
    logz=lse(r['B2_log2'] for r in top)
    return dict(stem=stem,tag=g['tag'],width=len(top),win=g['tie']['material_win'],B2_selected_in_A_top=selected_in_top,margin_bits=min(margins),per_rival_margin_bits=margins,B2_numerical_tie=any(m==0 for m in margins),posterior_gain_bits=g['gain_bits'],conditional_tie_gain_bits=tr['B2_log2']-logz+math.log2(len(top)),grade=g)

def describe(xs):
    return dict(mean=statistics.mean(xs),quantiles=np.quantile(xs,[0,.25,.5,.75,1]).tolist())

def summarize(rows,generated):
    ps=[Q(1,r['width']) for r in rows];wins=sum(r['win'] for r in rows);tail=poisson_tail(ps,wins);chance=sum(ps)
    return dict(n=len(rows),generated=generated,wins=wins,chance_expected=float(chance),chance_expected_exact=str(chance),p_value=float(tail),exact_p_value=str(tail),chance_band95=chance_band(ps),width_counts=dict(collections.Counter(r['width'] for r in rows)),margin_bits=describe([r['margin_bits'] for r in rows]),posterior_gain_bits=describe([r['posterior_gain_bits'] for r in rows]),conditional_tie_gain_bits=describe([r['conditional_tie_gain_bits'] for r in rows]),choice_enrichment_bits=math.log2(wins/float(chance)) if wins else None,rows=rows)

def historical_calibration():
    clock('stage1_historical_before');cal=json.loads((ORIGIN/'CALIBRATION.json').read_text());cell=next(c for c in cal['cells'] if c['L']==13);sealrecord=json.loads((ORIGIN/'CAL_L13_SEAL.json').read_text())
    for name,pin in sealrecord['files'].items():assert digest(ORIGIN/name)==pin
    stems=[]
    for row in cell['rows']:
        if not row['tie']['material']:continue
        stem=f"{row['tag']}_L13";stems.append(stem)
        for folder,suffix in [('solver','input'),('solver','output'),('solver','catalogue'),('evaluator','answer')]:
            dest=ROOT/f'generated/{folder}/{stem}.{suffix}.json';dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ORIGIN/f'generated/{folder}/{stem}.{suffix}.json',dest)
        assert tie_grade(stem)==row
    assert len(stems)==15
    save('HISTORICAL_CALIBRATION_IMPORT.json',dict(stems=stems,original_calibration_sha256=digest(ORIGIN/'CALIBRATION.json'),original_L13_seal_sha256=digest(ORIGIN/'CAL_L13_SEAL.json'),checkpoint=clock('stage1_historical_import_checkpoint')))
    return stems

def stage1():
    clock('stage1_before');assert read('SMOKE.json')['status']=='PASS'
    historical=historical_calibration();pos=conditional('POWER','POS',531000000,40,None)
    allstems=historical+[r['stem'] for r in pos['candidates']];inputs_seal('POWER',allstems)
    for stem in historical+pos['selected']:rescore(stem)
    seal('POWER',allstems)
    oldrows=[diagnostic_row(s) for s in historical];posrows=[diagnostic_row(s) for s in pos['selected']]
    pred=power_prediction([r['width'] for r in posrows],Q(sum(r['win'] for r in posrows),40))
    result=dict(status='POWERED' if pred['passed'] else 'PRIOR_TOO_WEAK_N7',samples=dict(CALIBRATION=summarize(oldrows,32),POS=summarize(posrows,pos['generated'])),prediction=pred,selection_file='POWER_POS_SELECTION.json',checkpoint=clock('stage1_checkpoint'))
    save('STAGE1.json',result);print(json.dumps({k:v for k,v in result.items() if k!='samples'}),flush=True)
    for arm,x in result['samples'].items():print(json.dumps(dict(arm=arm,**{k:v for k,v in x.items() if k!='rows'})),flush=True)

def pilot():
    clock('stage2_before');assert read('STAGE1.json')['prediction']['passed']
    groups={arm:conditional('PILOT',arm,start,20,80) for arm,start in [('POS',531100000),('NEG',531110000),('REAL',531120000)]}
    nulls=[null_packet(531130000+i,13) for i in range(12)];ss=[r['stem'] for group in groups.values() for r in group['candidates']]+nulls;inputs_seal('PILOT',ss)
    for group in groups.values():
        for stem in group['selected']:rescore(stem)
    for stem in nulls:select(stem,True)
    seal('PILOT',ss);arms={arm:summarize([diagnostic_row(s) for s in g['selected']],g['generated']) for arm,g in groups.items()};ng=[grade_null(s) for s in nulls]
    complete=all(g['complete'] for g in groups.values());difference=arms['POS']['wins']-arms['NEG']['wins'];lo,hi=arms['NEG']['chance_band95'];clean=all(n['clean'] for n in ng)
    passed=complete and Q(arms['POS']['exact_p_value'])<Q(1,20) and difference>=3 and lo<=arms['NEG']['wins']<=hi and clean
    result=dict(passed=passed,complete=complete,arms=arms,difference=difference,NEG_in_band=lo<=arms['NEG']['wins']<=hi,nulls_clean=clean,nulls_clean_count=sum(n['clean'] for n in ng),nulls=ng,checkpoint=clock('stage2_checkpoint'))
    save('PILOT.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('arms','nulls')}),flush=True)

def rung():
    clock('stage3_before');assert read('PILOT.json')['passed'];g=conditional('RUNG','REAL',531200000,40,160)
    ns=[null_packet(531210000+i,13) for i in range(12)];ss=[r['stem'] for r in g['candidates']]+ns;inputs_seal('RUNG',ss)
    for stem in g['selected']:rescore(stem)
    for stem in ns:select(stem,True)
    seal('RUNG',ss);s=summarize([diagnostic_row(stem) for stem in g['selected']],g['generated']);ng=[grade_null(stem) for stem in ns]
    result=dict(complete=g['complete'],summary=s,exact_p_value=s['exact_p_value'],nulls_clean=all(n['clean'] for n in ng),nulls_clean_count=sum(n['clean'] for n in ng),nulls=ng,checkpoint=clock('stage3_checkpoint'));save('RUNG.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('summary','nulls')}),flush=True)

def n9():
    verify_pins();clock('stage4_N9_before');source=generate(531300000,13,'en');ans=read(f'generated/evaluator/{source}.answer.json');p=params(13);p['n']=9
    key=old.make_key(p,random.Random(531300001));ct=old.encode(key,ans['plaintext']);assert physical(key,ans['plaintext'])==ct;stem='531300000_N9_L13'
    save(f'generated/solver/{stem}.input.json',dict(tag=531300000,language='en',params=p,ciphertext=ct));save(f'generated/evaluator/{stem}.answer.json',dict(key=key,plaintext=ans['plaintext'],book=ans['book']))
    q=split(canon(x for b in ct for x in b),p['lengths']);path=ROOT/f'generated/solver/{stem}.native';out=path.with_suffix('.n9.tsv');path.write_text('9\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in q)+'\n')
    proc=subprocess.run([str(ROOT/'generated/enumerate_n9_531'),str(path),str(out),'1500'],capture_output=True,text=True,check=True,timeout=1560)
    stats=json.loads(proc.stderr);fullblocks=math.comb(8,2)*math.factorial(9);fulltuples=math.comb(8,2)*sum(math.comb(3,k)*math.comb(6,k)*math.factorial(3)*math.factorial(6)*6**(3-k)*33**k for k in range(4))
    fraction=stats['blocks']/fullblocks;tf=stats['key_combinations_containing_first_label']/fulltuples
    if not stats['capped']:assert stats['blocks']==fullblocks and stats['key_combinations_containing_first_label']==fulltuples
    save('N9_TIMING.json',dict(status='CAPPED' if stats['capped'] else 'COMPLETE',stats=stats,full_shuffle_reader_blocks=fullblocks,fraction=fraction,full_legal_tuples=fulltuples,tuple_fraction=tf,extrapolated_seconds=stats['seconds']/fraction,tuple_extrapolated_seconds=stats['seconds']/tf,input_sha256=digest(ROOT/f'generated/solver/{stem}.input.json'),partial_tsv_sha256=digest(out),caveat='Single packet and traversal order; partial catalogue never graded.',checkpoint=clock('stage4_checkpoint')))
    print(json.dumps(read('N9_TIMING.json')),flush=True)

def audit():
    clock('audit_before');verify_pins();truths=reps=seals=0
    # A-only snapshots are preserved separately because retained cases are later rescored.
    for path in sorted(ROOT.glob('*_SEAL.json')):
        if path.name.startswith('A_'):continue
        for name,pin in json.loads(path.read_text())['files'].items():assert digest(ROOT/name)==pin,(path.name,name)
        seals+=1
    for path in sorted((ROOT/'generated/solver').glob('*.output.json')):
        stem=path.name.removesuffix('.output.json');out=json.loads(path.read_text());pkt=read(f'generated/solver/{stem}.input.json')
        for row in out['rows']:assert physical(row['key'],split(row['plaintext'],pkt['params']['lengths']))==pkt['ciphertext'];reps+=1
        ap=ROOT/f'generated/evaluator/{stem}.answer.json'
        if ap.exists():
            ans=json.loads(ap.read_text());truth=canon(x for b in ans['plaintext'] for x in b);tr=next(r for r in out['rows'] if tuple(r['plaintext'])==truth);assert Q(tr['A_weight'])>0;truths+=1
    for path in sorted(ROOT.glob('*_SELECTION.json')):
        selection=json.loads(path.read_text());assert [r['stem'] for r in selection['candidates'] if r['keep']]==selection['selected']
        for row in selection['candidates']:
            got=tie_grade(row['stem'])['tie'];got.pop('material_win');expected=dict(row['tie']);expected.pop('material_win');assert got==expected
            original=read(f"generated/solver/{row['stem']}.A_snapshot.json");pin=read('A_'+row['stem']+'_SEAL.json')['files'][f"generated/solver/{row['stem']}.output.json"]
            assert digest(ROOT/f"generated/solver/{row['stem']}.A_snapshot.json")==pin
            seals+=1
    s=read('STAGE1.json') if (ROOT/'STAGE1.json').exists() else None
    if s:
        for sample in s['samples'].values():
            for row in sample['rows']:assert diagnostic_row(row['stem'])==row
        assert s['prediction']==power_prediction([r['width'] for r in s['samples']['POS']['rows']],Q(s['samples']['POS']['wins'],40))
    save('FINAL_AUDIT.json',dict(status='PASS',planted_truths=truths,representatives=reps,seals=seals,historical_and_frozen_pins_preserved=True,checkpoint=clock('audit_checkpoint')))
    print(json.dumps(read('FINAL_AUDIT.json')),flush=True)

def finish():
    def maybe(name):return read(name) if (ROOT/name).exists() else None
    s=maybe('STAGE1.json');p=maybe('PILOT.json');r=maybe('RUNG.json');n=maybe('N9_TIMING.json');failure=maybe('LIMIT.json')
    eligible=n and n['extrapolated_seconds']<3600
    nexttask='Calibrate A material-tie widths and B2 margins on fresh exhaustive N9 synthetic catalogues before any sealed N9 pilot.' if eligible else 'Develop and independently validate a faster exact N9 catalogue enumerator before another language-prior rung.'
    d=dict(control=read('SMOKE.json')['status']=='PASS',power=s['prediction'] if s else None,stage1=s,pilot=p,pilot_detail=p,rung=r,rung_detail=r,n9=n,audit=maybe('FINAL_AUDIT.json'),clock=clock('final_report_checkpoint'),next=nexttask,incomplete=bool(failure),blocker=failure['reason'] if failure else None)
    print(finalize(d),flush=True)

def manifest():
    files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),regenerate='See REPRODUCE.md',checkpoint=clock('manifest_checkpoint')))

if __name__=='__main__':
    try:save('PRIORITY.json',dict(nice=os.nice(10),workers=1))
    except PermissionError:save('PRIORITY.json',dict(nice_adjustment='denied by sandbox; one worker retained'))
    globals()[sys.argv[1]]()
