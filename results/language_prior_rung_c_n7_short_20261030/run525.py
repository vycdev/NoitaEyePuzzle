"""Frozen step525 orchestration; one computational worker, synthetic only."""
from base525 import *
from finish525 import rehearse,finalize,decide,poisson_tail

LENGTHS=(13,15,17,19,30)

def alignment(truth,text):
    return min(sum(x!=perm[y] for x,y in zip(truth,text)) for perm in PERMS)

def tie_grade(stem):
    got=grade(stem);out=read(f'generated/solver/{stem}.output.json');ans=read(f'generated/evaluator/{stem}.answer.json')
    truth=canon(x for b in ans['plaintext'] for x in b);rows=out['rows']
    tr=next(r for r in rows if tuple(r['plaintext'])==truth);maximum=max(Q(r['A_weight']) for r in rows)
    top=[r for r in rows if Q(r['A_weight'])==maximum];is_top=Q(tr['A_weight'])==maximum
    ds=[alignment(truth,r['plaintext']) for r in top];material=is_top and any(50*d>len(truth) for d in ds)
    got['tie']=dict(truth_top=is_top,width=len(top),truth_weight=tr['A_weight'],top_weight=str(maximum),strict_miss=not is_top,tie_miss=is_top and not got['arms']['A']['correct'],truth_top_tie=is_top and len(top)>1,material=material,distances=ds,gate_equivalent_top_count=sum(50*d<=len(truth) for d in ds),material_win=material and got['arms'].get('B2',{}).get('correct',False))
    return got

def calibration():
    assert read('SMOKE.json')['status']=='PASS';assert read('FINALIZER_REHEARSAL.json')['status']=='PASS';clock('stage1_calibration_before');cells=[]
    for L in LENGTHS:
        clock(f'cal_L{L}_before');stems=[generate(525000000+i,L,'en' if i<16 else 'fi') for i in range(32)]
        for stem in stems:select(stem,False)
        seal(f'CAL_L{L}',stems);rows=[tie_grade(s) for s in stems];sizes=[r['classes'] for r in rows];widths=[r['tie']['width'] for r in rows]
        c=dict(L=L,characters=9*L+8,accuracy=sum(r['arms']['A']['correct'] for r in rows),of=32,median_catalogue=statistics.median(sizes),catalogue_range=[min(sizes),max(sizes)],strict_misses=sum(r['tie']['strict_miss'] for r in rows),tie_misses=sum(r['tie']['tie_miss'] for r in rows),truth_top_ties=sum(r['tie']['truth_top_tie'] for r in rows),material_ties=sum(r['tie']['material'] for r in rows),tie_width_range=[min(widths),max(widths)],tie_widths=widths,rows=rows)
        c['Q1']=c['accuracy']<=16 and c['median_catalogue']>=4;c['Q2']=c['material_ties']>=8;cells.append(c)
        save('CALIBRATION_PROGRESS.json',dict(cells=cells,checkpoint=clock(f'cal_L{L}_checkpoint')))
        print(json.dumps({k:v for k,v in c.items() if k not in ('rows','tie_widths')}),flush=True)
    q1=next((c['L'] for c in cells if c['Q1']),None);q2=next((c['L'] for c in cells if c['Q2']),None)
    selected=q1 if q1 is not None else q2
    save('CALIBRATION.json',dict(selected_L=selected,hurdle='Q1' if q1 is not None else 'Q2' if q2 is not None else None,cells=cells,paired_seeds=list(range(525000000,525000032)),A_only=True,checkpoint=clock('stage1_checkpoint')))

def make_synthetic(tag,L,arm):
    # POS and NEG differ only in the distribution of latent strings.
    r=random.Random(tag);p=params(L);key=old.make_key(p,r);op=openings(p)
    tables=Source(read('generated/language_model.json')).tables
    def window(n):
        seq=[];context=0
        for t in range(n):
            k=min(t+1,len(tables)) if arm=='POS' else 1
            probs=tables[k-1].reshape(-1,3)[context if arm=='POS' else 0]
            u=r.random();x=0 if u<probs[0] else 1 if u<probs[0]+probs[1] else 2
            seq.append(x);context=(context*3+x)%3**min(len(tables)-1,t+1)
        return seq
    for attempt in range(10000):
        base=window(max(p['lengths']));text=[base[:n] for n in p['lengths']]
        for t,g,children in p['forks']:
            vals=r.sample(range(3),len(children))
            for child,v in zip(children,vals):
                for b in child:text[b][t]=v
        for b in range(9):
            for t in range(op[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(2);text[b][t]=v+(v>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']);motif=window(m)
        for b,off in zip((1,2),p['motif_offsets']):
            s=r.randint(op[b]+1,len(text[b])-m-off)
            for at in (s,s+off):text[b][at:at+m]=motif
        for t,g,children in p['forks']:
            child=r.randrange(len(children));v=window(1)
            for b in children[child]:text[b][t+1:t+2]=v
        if old.tree(text)==p['prefix']:break
    else:raise RuntimeError('synthetic source rejection cap')
    ct=old.encode(key,text);assert physical(key,text)==ct;stem=f'{tag}_L{L}'
    save(f'generated/solver/{stem}.input.json',dict(tag=tag,language=arm,params=p,ciphertext=ct))
    save(f'generated/evaluator/{stem}.answer.json',dict(key=key,plaintext=text,source=arm,attempts=attempt+1))
    return stem

def summary(rows):
    s=gain_summary(rows);material=[r for r in rows if r['tie']['material']]
    s.update(material_n=len(material),material_wins=sum(r['tie']['material_win'] for r in material),chance_expected=float(sum((Q(1,r['tie']['width']) for r in material),Q(0))))
    return s

def inputs_seal(stage,stems):
    save(stage+'_INPUT_SEAL.json',dict(files={f'generated/solver/{s}.input.json':digest(ROOT/f'generated/solver/{s}.input.json') for s in stems},protocol_sha256=digest(ROOT/'PROTOCOL.json'),checkpoint=clock(stage+'_inputs_sealed')))

def pilot():
    clock('stage2_pilot_before');cal=read('CALIBRATION.json');L=cal['selected_L'];assert L is not None
    assert read('FINALIZER_REHEARSAL.json')['status']=='PASS'
    groups={arm:[make_synthetic(start+i,L,arm) if arm!='REAL' else generate(start+i,L,'en' if i<6 else 'fi') for i in range(12)] for arm,start in [('POS',525100000),('NEG',525110000),('REAL',525120000)]}
    ns=[null_packet(525130000+i,L) for i in range(12)];stems=sum(groups.values(),[])+ns;inputs_seal('PILOT',stems)
    for stem in stems:select(stem,True)
    seal('PILOT',stems)
    details={arm:[tie_grade(s) for s in ss] for arm,ss in groups.items()};arms={arm:summary(rows) for arm,rows in details.items()};nulls=[grade_null(s) for s in ns]
    binding=dict(difference=arms['POS']['material_wins']-arms['NEG']['material_wins'],positive=arms['REAL']['positive'],mean_gain=arms['REAL']['mean_bits'],nulls_clean=all(n['clean'] for n in nulls))
    passed=binding['difference']>=4 and binding['positive']>=8 and binding['mean_gain']>0 and binding['nulls_clean']
    status='PASS' if passed else 'UNPOWERED' if binding['difference']<4 else 'PILOT_ONLY'
    result=dict(status=status,arms=arms,binding=binding,rows=details,nulls=nulls,nulls_clean=sum(n['clean'] for n in nulls),checkpoint=clock('stage2_checkpoint'));save('PILOT.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','nulls')}),flush=True)

def rung():
    clock('stage3_rung_before');assert read('PILOT.json')['status']=='PASS';L=read('CALIBRATION.json')['selected_L']
    ss=[generate(525200000+i,L,'en' if i<16 else 'fi') for i in range(32)];ns=[null_packet(525210000+i,L) for i in range(32)];stems=ss+ns;inputs_seal('RUNG',stems)
    for stem in stems:select(stem,True)
    seal('RUNG',stems);rows=[tie_grade(s) for s in ss];nulls=[grade_null(s) for s in ns];s=summary(rows);material=[r for r in rows if r['tie']['material']]
    tail=poisson_tail([Q(1,r['tie']['width']) for r in material],s['material_wins'])
    b=dict(exact_valid=sum(r['arms']['B2']['correct'] and r['arms']['B2']['accuracy']>=.98 and r['arms']['B2']['exact_reencryption'] for r in rows),nulls_clean=all(n['clean'] for n in nulls),material_n=s['material_n'],p_value=float(tail),significant=tail<Q(1,100))
    result=dict(summary=s,binding=b,rows=rows,nulls=nulls,nulls_clean=sum(n['clean'] for n in nulls),exact_p_value=str(tail),checkpoint=clock('stage3_checkpoint'));save('RUNG.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','nulls')}),flush=True)

def freeze():
    clock('stage0_freeze_before')
    protocol=dict(task=525,N=7,L_options=list(LENGTHS),calibration_seeds=list(range(525000000,525000032)),length_geometry='518 params(L): nine bodies length L, body4 L+8; unchanged motif3 offsets3,4; exact fork tree;12% edits. Same excluded32 seeds regenerated perL,16EN16FI,uniform frozen books within language; heldout80-100%,training0-60%.',Q1='UNCHANGED: shortest L with A exact classMAP <=16/32 AND median complete catalogue>=4.',Q2='Only if no Q1: shortest L with>=8/32 material ties. Truth belongs to exact maximum A tie and at least one tied class differs by>2% under each of six global namings. Distance minimized globally over all bodies. <=2% is gate-equivalent, not a material miss.',baseline='Complete physical classes; exact Fraction TC masses times unchanged349 uniform latent source likelihood; lexical tie.',B2='Byte-identical448 source448.py order5 pooled alpha1/2 Markov likelihood, all latent geometry and6namings marginalized; TC masses unchanged; Float64 exact lexical tie. Never scored during calibration.',B2_model_sha256=digest(ROOT/'generated/language_model.json'),source_rebuild_sha256=digest(ROOT/'SOURCE_REBUILD.json'),detector=dict(dictionary_sha256=digest(ROOT/'generated/word_shapes.json'),rule='518 word_hit unchanged:6namings,space splits perbody,length>=4,trainingcount>=5,readable iff>=5words and>=80%hits; class-shape proxy only.'),pilot=dict(cases_per_arm=12,POS_tags=list(range(525100000,525100012)),NEG_tags=list(range(525110000,525110012)),REAL_tags=list(range(525120000,525120012)),null_tags=list(range(525130000,525130012)),POS='Latent base and motif independently reset B2 order5 strings; BE iid B2 unigram. Same forks,noise,geometry and rejection. Independent legal TC key.',NEG='Same construction and key law; latent strings iid pooled B2 unigram, matching symbol frequencies; no sequential dependence.',REAL='Frozen book source,6EN6FI.',material_win='Count exact B2 global classMAP truth on material A tie cases only, unrestricted pipeline; B2 outside A top set loses. Tie width w includes all exact A top classes.',pass_rule='POS material wins minus NEG material wins>=4 AND REAL mean truth log2posterior gain>0 AND>=8/12 per-case positive gains AND all12nullsclean.',fail_rule='difference<4:UNPOWERED and no rung; otherwise failed REAL/null requirements:PILOT_ONLY and no rung.'),rung=dict(tags=list(range(525200000,525200032)),null_tags=list(range(525210000,525210032)),languages='16EN16FI',RUNG_C_PASS='>=24/32 exact B2 classes each>=98% aligned and legal exact reencryption;32clean nulls',TIEBREAK_PASS='Rung<24/32 exact choices; exact material-tie wins above independent chance with p<.01 inclusive one-sided rational Poisson-binomial probabilities1/w; all32nulls clean. Wins must reencrypt exactly.',PILOT_ONLY='Neither positive verdict; contaminated nulls prohibit positive verdict.'),nulls='Independent uniform random N7 ciphertext, nine matched lengths, no opening constraints; clean iff no B2 classposterior>=.5 and word_shape clean.',sealing='All input/output files of an entire stage sealed before evaluator grading. Procedural separation,not OS blinding.',fallback='Only if bothQ1Q2fail: N9 exhaustive enumerator generalized only array size,N check,progress clock; one fresh REAL packet L13 tag525300000,20minute monotonic cap. Report shuffleblock and tuple coverage, linear extrapolated time and traversal-order caveat. NO_MISS_REGIME_N7.',verdicts=['FAILED_CONTROL','UNPOWERED','PILOT_ONLY','RUNG_C_PASS','TIEBREAK_PASS','NO_MISS_REGIME_N7','INCOMPLETE'],controls='Two original518tiny oracle fixtures; any mismatch FAILED_CONTROL. Every verdict rehearsed through actual finalizer before calibration and Stage2.',budget_seconds=12600,workers=1,owned=['results/language_prior_rung_c_n7_short_20261030/','notes/LANGUAGE_PRIOR_RUNG_C_N7_SHORT_TIEBREAK_20261030.md','notes/pending/step525_IDEAS_ROWS.md'],forbidden='No Eye/private/historical Eye answer reads; no524/523/506paths; no otherclonewrites/sharedledgers.',code_sha256={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp')},checkpoint=clock('protocol_frozen_before_calibration'))
    save('PROTOCOL.json',protocol);rehearse()
    from oracle525 import tiny_checks
    try:
        receipt=tiny_checks();save('SMOKE.json',dict(status='PASS',fixtures=receipt,checkpoint=clock('stage0_checkpoint')))
    except Exception as e:
        save('SMOKE.json',dict(status='FAIL',reason=repr(e),checkpoint=clock('stage0_failed_control')));raise
    print('Stage0 freeze, two oracle fixtures and finalizer rehearsal PASS',flush=True)

def finish():
    clock('finish_before');cal=read('CALIBRATION.json') if (ROOT/'CALIBRATION.json').exists() else {};p=read('PILOT.json') if (ROOT/'PILOT.json').exists() else None;r=read('RUNG.json') if (ROOT/'RUNG.json').exists() else None
    data=dict(control=read('SMOKE.json')['status']=='PASS',qualified=cal.get('selected_L') is not None,calibration=cal,pilot=p['binding'] if p else None,pilot_detail=p,rung=r['binding'] if r else None,rung_detail=r,n9=read('N9_TIMING.json') if (ROOT/'N9_TIMING.json').exists() else None,clock=clock('final_report_checkpoint'),next='Test B2 tie-breaking on fresh N7 material-tie cases with a conditional-on-ties power pilot, keeping untied cases out of the power contrast.')
    v=finalize(data);print(v,flush=True)

if __name__=='__main__':
    try:
        priority=os.nice(10);save('PRIORITY.json',dict(nice=priority,workers=1))
    except PermissionError:save('PRIORITY.json',dict(nice_adjustment='denied; one worker retained'))
    command=sys.argv[1]
    if command=='sources':prepare_sources()
    elif command=='freeze':freeze()
    elif command=='calibration':calibration()
    elif command=='pilot':pilot()
    elif command=='rung':rung()
    elif command=='finish':finish()
