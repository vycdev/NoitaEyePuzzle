"""COPYVAL: paired endpoint trimming and fresh puzzle-copy retraction weights.

One serial worker. The rule sees ciphertext and physical chart repairs only;
planted letters are evaluated after the two outputs and window atoms are sealed.
"""
from cv1314_evidence import *
from cv1314_trim import trim, eye_row
import argparse, csv, statistics
from scipy.stats import binomtest

DEV = ROOT/'generated/tt1311/dev.jsonl'
HIST = ROOT/'results/copyend_1312_20261111'
LAWS_USED = ('L1249','W8','C0nd')

def loadlines(p):
    return [json.loads(s) for s in Path(p).read_text().splitlines()]

def append(p,x):
    with Path(p).open('a') as f:f.write(json.dumps(x,sort_keys=True,allow_nan=False)+'\n')

def wilson(k,n):
    if not n:return [0.,1.]
    z=1.959963984540054;den=1+z*z/n
    center=(k/n+z*z/(2*n))/den
    radius=z*math.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))/den
    return [center-radius,center+radius]

def incidence(rows):
    k=sum(r['countable'] and r['zero_wrong'] for r in rows);good=[r for r in rows if r['countable']]
    return dict(plants=len(rows),resolved=len(good),unresolved=len(rows)-len(good),zero_wrong=k,
        wilson95=wilson(k,len(rows)),mean_wrong_pairs=statistics.mean(r['wrong_pairs'] for r in good) if good else None,
        wrong_pair_mean_denominator=len(good),mean_wrong_pairs_emitted=statistics.mean(r['wrong_pairs'] for r in rows),
        failure_cases=[r['case'] for r in rows if not r['countable'] or not r['zero_wrong']])

def rule_name(on,k):return f"trim_{'on' if on else 'off'}_rich{k}_redundant"

def cv_candidates(row,fs,rule):
    if row.get('historical_unresolved') or row.get('unresolved'):return []
    edges=[];core=row['core_labels']
    for f in fs:
        if f['forward_passed_tests']<rule['min_tests']:continue
        w=f['window'];lo,hi=(f['keep_start'],f['keep_stop']) if rule['endpoint_trim'] else (0,w['n'])
        group=(w['i'],w['j'],w['t']-w['s'])
        for k in range(lo,hi):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if core[OFF[a[0]]+a[1]]==core[OFF[b[0]]+b[1]]:edges.append((a,b,group,w['id'],k))
    return edges

# Use the unchanged1312 closure/support implementation with this one explicit
# endpoint switch; the score, repairs and redundant support are otherwise equal.
candidates=cv_candidates
apply.__globals__['candidates']=cv_candidates
atom_features.__globals__['candidates']=cv_candidates

def reachable(edges):
    graph=[set() for _ in CELLS]
    for a,b in edges:
        u,v=OFF[a[0]]+a[1],OFF[b[0]]+b[1];graph[u].add(v);graph[v].add(u)
    seen=set();parts=[]
    for u in range(len(CELLS)):
        if u in seen:continue
        todo=[u];seen.add(u);cc=[]
        while todo:
            x=todo.pop();cc.append(list(CELLS[x]))
            for y in graph[x]:
                if y not in seen:seen.add(y);todo.append(y)
        parts.append(sorted(cc))
    return sorted(parts,key=lambda g:g[0])

def reference(row,fs,rule):
    # Independent reachability and joint component signatures for deletion
    # support; the candidate endpoints are independently enumerated here.
    ee=[];base=geometry()['S3']['fixed_background']
    if not row.get('historical_unresolved') and not row.get('unresolved'):
        for f in fs:
            if f['forward_passed_tests']<rule['min_tests']:continue
            w=f['window']
            for k in range(w['n']):
                if rule['endpoint_trim'] and not f['keep_start']<=k<f['keep_stop']:continue
                a=[w['i'],w['s']+k];b=[w['j'],w['t']+k]
                if row['core_labels'][OFF[a[0]]+a[1]]==row['core_labels'][OFF[b[0]]+b[1]]:
                    ee.append((a,b,(w['i'],w['j'],w['t']-w['s'])))
    maps=[]
    for excluded in [None]+sorted({g for a,b,g in ee}):
        pp=reachable(base+[[a,b] for a,b,g in ee if g!=excluded]);maps.append({tuple(c):i for i,g in enumerate(pp) for c in g})
    out=collections.defaultdict(list)
    for c in CELLS:out[tuple(m[c] for m in maps)].append(list(c))
    return sorted(out.values(),key=lambda g:g[0])

def window_units(fs,atoms):
    by=collections.defaultdict(list)
    for a in atoms:
        if not a['is_background']:by[a['window']].append(a)
    units=[]
    for f in fs:
        aa=by[f['id']]
        if not aa:continue
        unique={tuple(sorted((tuple(a['a']),tuple(a['b'])))):a for a in aa}
        aa=list(unique.values());span=f['keep_stop']-f['keep_start'];tails=f['window']['n']-span
        redundant=min(a['support'] for a in aa)
        # Six bins, frozen before fresh plants. All four requested features
        # contribute. No post-answer fitting or sparse-bin selection.
        tests='3-4' if f['forward_passed_tests']<=4 else '5+'
        quality='strong' if span>=24 and tails<=8 and redundant>=3 else 'medium' if span>=16 and tails<=16 and redundant>=2 else 'weak'
        units.append(dict(window_id=f['id'],window=f['window'],passed_tests=f['forward_passed_tests'],
            tested_span=span,untested_left_tail=f['left_untested_tail'],untested_right_tail=f['right_untested_tail'],
            untested_tails=tails,redundant_count=redundant,redundant_max=max(a['support'] for a in aa),
            bin=tests+'|'+quality,ties=[[a['a'],a['b']] for a in aa],kept_ties=len(aa)))
    return units

def stage0():
    clock('stage0_before')
    assert not (R/'START.json').exists(),'PRESERVE_RUN'
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=9000,workers=1,
        initial_free_bytes=49200000*1024,initial_free_gib=49200000*1024/2**30,
        head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        novelty='814 proves richness;1085 measures its transport;1310 untrimmed core,1311 fixed margins,1312 tested ends without equal-threshold untrimmed partners. No exact paired comparison found in these notes or IDEAS. Richness is an allowed baseline.',
        owned=['scripts/cv1314_*','generated/cv1314','results/copyval_1314_20261111','notes/COPYVAL_20261111.md','notes/pending/step1314_IDEAS_ROWS.md','notes/EYE_FACTS.md fact60 and solver line'],
        no_eye_key_fit=True,owner_recovery_gate_unchanged=True))
    inputs=[pin(DEV),pin(ROOT/'generated/tt1311/trim_dev.jsonl'),pin(ROOT/'generated/ce1312/dev_rules.jsonl'),
        pin(ROOT/'generated/ce1312/fresh.jsonl')]
    for p in ('results/overlap_1251_20261110/REBUILT_CONTRACT.json','results/editcells_1267_20261110/REPAIRED_CONTRACT.json',
        'results/editcells_1267_20261110/EYE_S3.json','results/eyegeom_1279_20261110/EYE_GEOMETRY.json',
        'results/eyegeom_1279_20261110/SOURCES.json','results/tiecore_1310_20261111/TIE_CORE.json',
        'results/tietrim_1311_20261111/SAFE_TIES.json','results/copyend_1312_20261111/FROZEN.json',
        'results/copyend_1312_20261111/STAGE3_INCOMPLETE.json','data/derived/messages.json'):
        inputs.append(pin(ROOT/p))
    inputs += [b['body'] for b in read(ROOT/'results/eyegeom_1279_20261110/SOURCES.json')['books']]
    assert all(pin(ROOT/p['path'])==p for p in inputs)
    dump('INPUT_PINS',dict(inputs=inputs))
    for suffix,dest in [('oracle.cpp','oracle.dylib'),('detect.cpp','detect.dylib')]:
        clock('stage0_compile_before',source=suffix)
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/('cv1314_'+suffix)),'-o',str(G/dest)],check=True)
    geo=geometry()['S3'];ct=eye();ws=geo['windows'];found=discover(ct)
    tup=lambda w:(w['i'],w['s'],w['j'],w['t'],w['n'])
    assert sorted(map(tup,found))==sorted(map(tup,ws)) and len(found)==18
    inst=Instance(ct,ws,geo['fixed_background']);core=None
    sets=read(ROOT/'results/editcells_1267_20261110/EYE_S3.json')['optimal_sets']
    for edits in sets:
        assert inst.fastclose(edits)
        v=labels(build(ws,geo['fixed_background'],edits));core=v if core is None else meet(core,v)
    groups=from_labels(core)
    assert len(sets)==940 and groups==read(ROOT/'results/tiecore_1310_20261111/TIE_CORE.json')['classes']
    assert len(groups)==724 and summary(groups)['tied_pairs']==641
    corpus=corpora();rows=loadlines(DEV);oldend=loadlines(ROOT/'generated/ce1312/dev_rules.jsonl');oldtrim=loadlines(ROOT/'generated/tt1311/trim_dev.jsonl')
    endrule=dict(name=rule_name(True,4),endpoint_trim=True,min_tests=4,redundant_alignment=True)
    trimrule=dict(name='trim4_redundant',trim=4,redundant_alignment=True);sc=collections.defaultdict(list);roundtrips=[]
    for i,row in enumerate(rows):
        solver,answer=packet(row['law'],row['language'],row['source'],row['seed'],corpus,row['index']%2,q=.5)
        if i in (0,30):roundtrips.append(dict(case=row['case'],**roundtrip(solver,answer)))
        ww=row.get('windows') or [dict(w,id=k) for k,w in enumerate(discover(solver['ciphertext']))]
        fs=features(solver['ciphertext'],ww,i,controls=False)
        for f in fs:
            w=f['window'];xx=solver['ciphertext'][w['i']][w['s']:w['s']+w['n']]
            assert f['forward_passed_tests']==w['n']-len(set(xx))
            if 'rich' in w:assert w['rich']==f['forward_passed_tests']
        append(G/'dev_features.jsonl',dict(case=row['case'],features=fs))
        outputs={'rule4':apply(row,fs,endrule),'trim4':trim(row,trimrule)}
        append(G/'stage0_seals.jsonl',dict(case=row['case'],outputs_sha256=sha(outputs)))
        for name,pp in outputs.items():
            s=score(pp,answer['plaintext'],[])
            original=next(r for r in (oldend if name=='rule4' else oldtrim) if r['case']==row['case'] and r['rule']==('tested_ends_tests4_redundant' if name=='rule4' else 'trim4_redundant'))
            assert all(original[k]==v for k,v in s.items()),(row['case'],name)
            sc[name].append(dict(case=row['case'],countable=not row.get('historical_unresolved',False),**s))
    ef=features(ct,ws,0,controls=False);write(G/'eye_features.json',ef)
    ep=apply(eye_row(),ef,endrule);tp=trim(eye_row(),trimrule)
    assert incidence(sc['rule4'])['zero_wrong']==52 and abs(incidence(sc['rule4'])['mean_wrong_pairs']-27/59)<1e-12
    assert summary(ep)['independent_ties']==186 and len(ep)==841
    assert incidence(sc['trim4'])['zero_wrong']==46 and summary(tp)['independent_ties']==177
    assert tp==read(ROOT/'results/tietrim_1311_20261111/SAFE_TIES.json')['classes']
    dump('STAGE0',dict(passed=True,dev_plants=60,rule4=incidence(sc['rule4']),trim4=incidence(sc['trim4']),
        rule4_eye=summary(ep),trim4_eye=summary(tp),eye_repairs=940,eye_core=summary(groups),
        eye_core_check=check_core(ct,groups),supplied_key_roundtrips=roundtrips,score_replays=120))
    clock('stage0_checkpoint',passed=True,dev_rule4=52,dev_trim4=46,eye_repairs=940)

def stage1():
    clock('stage1_before');assert read(R/'STAGE0.json')['passed']
    assert not (R/'FROZEN.json').exists(),'PRESERVE_FREEZE'
    rules=[dict(name=rule_name(on,k),endpoint_trim=on,min_tests=k,redundant_alignment=True) for on in (False,True) for k in (3,4,5)]
    rows=loadlines(DEV);fb={r['case']:r['features'] for r in loadlines(G/'dev_features.jsonl')};ef=read(G/'eye_features.json');corpus=corpora();by=collections.defaultdict(list);checks=0
    for row in rows:
        outputs={r['name']:apply(row,fb[row['case']],r) for r in rules}
        append(G/'dev_seals.jsonl',dict(case=row['case'],outputs_sha256=sha(outputs)))
        _,body=corpus[row['language']][row['index']%2];text,_=source(body,row['seed'],row['source'],q=.5)
        for rule in rules:
            pp=outputs[rule['name']];assert pp==reference(row,fb[row['case']],rule)
            aa=atom_features(row,fb[row['case']],rule,pp)
            assert reachable(geometry()['S3']['fixed_background']+[[a['a'],a['b']] for a in aa])==pp
            s=score(pp,text,[]);rr=dict(case=row['case'],rule=rule['name'],countable=not row.get('historical_unresolved',False),**s)
            by[rule['name']].append(rr);append(G/'dev_grid.jsonl',rr);checks+=1
    curve=[]
    for rule in rules:
        pp=apply(eye_row(),ef,rule);assert pp==reference(eye_row(),ef,rule);checks+=1
        s=summary(pp);curve.append(dict(rule=rule,dev=incidence(by[rule['name']]),eye=dict(s,independent_copy_ties=s['independent_ties']-126)))
    paired=[]
    for k in (3,4,5):
        off=next(c for c in curve if not c['rule']['endpoint_trim'] and c['rule']['min_tests']==k)
        on=next(c for c in curve if c['rule']['endpoint_trim'] and c['rule']['min_tests']==k)
        delta=on['dev']['zero_wrong']-off['dev']['zero_wrong'];td=on['eye']['independent_copy_ties']-off['eye']['independent_copy_ties']
        add=(delta>=4 and on['eye']['independent_copy_ties']>=.9*off['eye']['independent_copy_ties']) or (td>=10 and delta>=0)
        paired.append(dict(richness=k,zero_wrong_gain=delta,eye_tie_gain=td,eye_tie_retained_fraction=on['eye']['independent_copy_ties']/off['eye']['independent_copy_ties'] if off['eye']['independent_copy_ties'] else None,adds_value=add))
    oncells=[c for c in curve if c['rule']['endpoint_trim']];eligible=[c for c in oncells if c['eye']['independent_copy_ties']>=30]
    best=max(eligible or oncells,key=lambda c:(c['dev']['zero_wrong'],c['eye']['independent_copy_ties'],-c['rule']['min_tests']))
    partner=next(c for c in curve if not c['rule']['endpoint_trim'] and c['rule']['min_tests']==best['rule']['min_tests'])
    dump('STAGE1',dict(passed=True,curve=curve,paired_comparison=paired,endpoint_adds_value=any(p['adds_value'] for p in paired),independent_graph_checks=checks))
    with (R/'DEV_GRID.csv').open('w') as f:
        wr=csv.writer(f);wr.writerow(['endpoint_trim','richness','zero_wrong_of60','mean_wrong_pairs_resolved59','eye_copy_ties','free_classes'])
        for c in curve:wr.writerow([c['rule']['endpoint_trim'],c['rule']['min_tests'],c['dev']['zero_wrong'],c['dev']['mean_wrong_pairs'],c['eye']['independent_copy_ties'],c['eye']['free_classes']])
    dump('FROZEN',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),rules=[best['rule'],partner['rule']],dev_selected=best,
        selection='Best trim-on cell among >=30 Eye copy ties: dev zero-wrong, Eye ties, lower threshold. If none reaches30 use all. Partner has identical richness and support.',
        endpoint_adds_value=any(p['adds_value'] for p in paired),adds_value_rule='At equal threshold: >=4 more zero-wrong dev and >=90% Eye ties, OR >=10 more Eye ties and no fewer zero-wrong dev.',
        fresh=dict(plants=120,arms='10 each L1249/W8/C0nd x en/fi x P/T(q=.5)',
            seed='1314310000000+100*plant_id+31; id=index*12+arm; index0..9; arm product(en,fi;P,T;L1249,W8,C0nd)',
            book='(index+1)%2 among exact four1279 works; no1298 works',repair_seconds=20,enumeration_cap=5000,
            unresolved='Background-only output; count as failure; mean errors reported for resolved outputs and separately all emitted outputs.',
            enumeration='Capped alternative lists remain listed-only as1312; disclosed separately, not exhaustive cores.',
            independent='Unique source/key seed per plant; no resampling; source/key-prior calibration, not Eye authentication.',
            seal='Both partitions, window features and direct atoms sealed before any answer scoring; answer packet not persisted.'),
        bins=dict(maximum=6,tests='3-4 versus5+',quality='strong: tested_span>=24 and tails<=8 and redundant_min>=3; medium: span>=16 and tails<=16 and redundant_min>=2; weak otherwise',
            support='Minimum, over kept nonbackground direct ties, of distinct body-pair/offset groups that alone establish that tie with background.',
            smoothing='Jeffreys: wrong-pair rate=(wrong+.5)/(kept_ties+1); any-wrong-window probability=(wrong_windows+.5)/(windows+1). Empty bins .5; no outcome-dependent backoff.',
            cost='Whole-window retraction cost=-log(smoothed any-wrong-window probability). Ties/windows are dependent; do not multiply probabilities.'),
        hard_bar='>=116/120 zero-wrong with>=30 Eye independent copy ties beyond126 background',
        handoff_selection='Among frozen rules with>=30 Eye ties, maximize fresh zero-wrong, then Eye ties, then lower mean wrong pairs; prefer trim-off on a final tie. If no rule has30, apply same ranking to both.',
        code_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('cv1314_*'))],input_pins=read(R/'INPUT_PINS.json')['inputs'],
        stopped1312_prefix=read(HIST/'STAGE3_INCOMPLETE.json'),no_eye_key_fit=True,recovery_gate_credit=0))
    clock('stage1_checkpoint',endpoint_adds_value=any(p['adds_value'] for p in paired),frozen=[best['rule']['name'],partner['rule']['name']],curve=[(c['rule']['name'],c['dev']['zero_wrong'],c['eye']['independent_copy_ties']) for c in curve])

def stage2():
    clock('stage2_before');fr=read(R/'FROZEN.json')
    assert all(pin(ROOT/p['path'])==p for p in fr['code_pins']+fr['input_pins'])
    assert not (G/'fresh.jsonl').exists(),'PRESERVE_FRESH'
    corpus=corpora();rules=fr['rules'];arms=list(itertools.product(('en','fi'),('P','T'),LAWS_USED));oldseeds={r['seed'] for r in loadlines(DEV)}|{r['seed'] for r in loadlines(ROOT/'generated/ce1312/fresh.jsonl')}
    for index in range(10):
        for ai,(lang,model,law) in enumerate(arms):
            plant_id=index*12+ai;seed=1314310000000+100*plant_id+31;assert seed not in oldseeds
            case=f'{law}_{lang}_{model}_{index}';clock('stage2_plant_before',completed=plant_id,case=case)
            solver,answer=packet(law,lang,model,seed,corpus,(index+1)%2,q=.5)
            result,parts,ws=blind(solver['ciphertext'],4000000+plant_id,cap=20,enumerate_cap=5000)
            row=dict(unresolved=True) if parts is None else dict(windows=ws,selected_edits=result['selected_edits'],core_labels=labels(parts['b_intersection']))
            fs=features(solver['ciphertext'],ws,plant_id,controls=False)
            outputs={r['name']:apply(row,fs,r) for r in rules};units={}
            for r in rules:
                name=r['name'];aa=atom_features(row,fs,r,outputs[name]);units[name]=window_units(fs,aa)
                assert partition(L,geometry()['S3']['fixed_background']+[e for w in units[name] for e in w['ties']])==outputs[name]
            append(G/'fresh_outputs.jsonl',dict(case=case,seed=seed,outputs=outputs,window_units=units,features=fs,row=row))
            seal=dict(case=case,seed=seed,ciphertext_sha256=sha(solver['ciphertext']),features_sha256=sha(fs),outputs_sha256=sha(outputs),windows_sha256=sha(units),pipeline=result)
            append(G/'fresh_seals.jsonl',seal)
            # Evaluator begins only after both outputs have been sealed.
            rt=roundtrip(solver,answer);rrs=[]
            for r in rules:
                name=r['name'];s=score(outputs[name],answer['plaintext'],[]);diagnostics=[]
                for w in units[name]:
                    wrong=sum(answer['plaintext'][a[0]][a[1]]!=answer['plaintext'][b[0]][b[1]] for a,b in w['ties'])
                    diagnostics.append(dict({k:v for k,v in w.items() if k!='ties'},wrong_pairs=wrong,any_wrong=wrong>0))
                rr=dict(case=case,rule=name,law=law,language=lang,source=model,index=index,seed=seed,book_index=(index+1)%2,book=answer['book'],
                    countable=parts is not None,**s,independent_copy_ties=s['independent_ties']-126,windows=diagnostics,seal=seal,roundtrip=rt)
                append(G/'fresh.jsonl',rr);rrs.append(rr)
            clock('stage2_plant_checkpoint',completed=plant_id+1,wrong={r['rule']:r['wrong_pairs'] for r in rrs},unresolved=parts is None)
    summarize_fresh()

def summarize_fresh():
    fr=read(R/'FROZEN.json');rows=loadlines(G/'fresh.jsonl');by={r['name']:[x for x in rows if x['rule']==r['name']] for r in fr['rules']}
    assert all(len(rr)==120 for rr in by.values())
    rates={k:incidence(v) for k,v in by.items()};on=next(r['name'] for r in fr['rules'] if r['endpoint_trim']);off=next(r['name'] for r in fr['rules'] if not r['endpoint_trim'])
    pairs={};table=collections.Counter()
    for a,b in zip(by[on],by[off]):
        assert a['case']==b['case'];x=a['countable'] and a['zero_wrong'];y=b['countable'] and b['zero_wrong'];table[int(x),int(y)]+=1
    b=table[1,0];c=table[0,1];discord=b+c
    paired=dict(trim_on_only=b,trim_off_only=c,both_success=table[1,1],both_fail=table[0,0],
        zero_wrong_count_difference=b-c,percentage_point_difference=100*(b-c)/120,
        mcnemar_exact_two_sided_p=float(binomtest(b,discord,.5).pvalue) if discord else 1.,discordant=discord)
    bins={}
    for name,rr in by.items():
        accum={t+'|'+q:dict(windows=0,wrong_windows=0,kept_ties=0,wrong_pairs=0) for t in ('3-4','5+') for q in ('weak','medium','strong')}
        for row in rr:
            for w in row['windows']:
                a=accum[w['bin']];a['windows']+=1;a['wrong_windows']+=w['any_wrong'];a['kept_ties']+=w['kept_ties'];a['wrong_pairs']+=w['wrong_pairs']
        for a in accum.values():
            a['smoothed_wrong_pairs_per_kept_tie']=(a['wrong_pairs']+.5)/(a['kept_ties']+1)
            p=(a['wrong_windows']+.5)/(a['windows']+1);a['smoothed_any_wrong_window']=p;a['retraction_cost']=-math.log(p)
        bins[name]=accum
    eyecurve=read(R/'STAGE1.json')['curve'];eye={c['rule']['name']:c['eye'] for c in eyecurve}
    eligible=[n for n in by if eye[n]['independent_copy_ties']>=30]
    chosen=max(eligible or list(by),key=lambda n:(rates[n]['zero_wrong'],eye[n]['independent_copy_ties'],-rates[n]['mean_wrong_pairs'],n==off))
    hard={n:rates[n]['zero_wrong']>=116 and eye[n]['independent_copy_ties']>=30 for n in by}
    dump('STAGE2',dict(passed=True,plants=120,rates=rates,paired=paired,bins=bins,chosen=chosen,hard_bar_by_rule=hard,
        hard_bar_passed=hard[chosen],enumeration_caps=sum(r['seal']['pipeline'].get('enumeration_capped',False) for r in by[on]),
        seal=pin(G/'fresh_seals.jsonl'),fresh_rows=pin(G/'fresh.jsonl'),
        stopped1312_prefix_excluded=True,uncertainty='Wilson95 requested pooled incidence summary. Arms use fresh distinct seeds; estimates remain conditional on four fixed books/source/key priors. Window/tie rates are pooled dependent observations, not independent trials or authenticated Eye probabilities.',
        all_outputs_sealed_before_answer_scoring=True))
    clock('stage2_checkpoint',rates={n:v['zero_wrong'] for n,v in rates.items()},paired=paired,hard=hard)

def stage3():
    clock('stage3_before');fr=read(R/'FROZEN.json');s2=read(R/'STAGE2.json');name=s2['chosen'];rule=next(r for r in fr['rules'] if r['name']==name)
    fs=read(G/'eye_features.json');row=eye_row();groups=apply(row,fs,rule);atoms=atom_features(row,fs,rule,groups);units=window_units(fs,atoms);s=summary(groups)
    for w in units:
        b=s2['bins'][name][w['bin']];w.update(error_weight=b['smoothed_any_wrong_window'],wrong_pairs_per_kept_tie=b['smoothed_wrong_pairs_per_kept_tie'],
            retraction_cost=b['retraction_cost'],retraction_unit='window_'+str(w['window_id']),fresh_bin_counts=b,
            deletion='Remove this window entire direct tie list; rebuild background plus all other remaining windows. Overlapping support may retain some relations.')
    direct=[e for w in units for e in w['ties']];base=geometry()['S3']['fixed_background']
    assert partition(L,base+direct)==groups
    deletion=[]
    for w in units:
        kept=[e for v in units if v['window_id']!=w['window_id'] for e in v['ties']]
        pp=partition(L,base+kept);assert pp==reachable(base+kept)
        deletion.append(dict(window_id=w['window_id'],copy_ties_after_retraction=summary(pp)['independent_ties']-126))
    h=dict(version='copyval1314-v1',status='CONDITIONAL_HARD_BAR_PASS' if s2['hard_bar_passed'] else 'RETRACTABLE_BY_WINDOW_ONLY',
        coordinates='zero-based body clock after published c0 removal',lengths=L,body_order=NAMES,rule=rule,
        background=base,background_rank=126,opening_rank=109,windows=units,classes=groups,spanning_ties=edges_of(groups),**s,
        independent_copy_ties=s['independent_ties']-126,direct_nonbackground_tie_occurrences=len(direct),
        unique_nonbackground_direct_ties=len({tuple(sorted((tuple(a),tuple(b)))) for a,b in direct}),
        fresh=s2['rates'][name],paired=s2['paired'],hard_bar_passed=s2['hard_bar_passed'],endpoint_adds_value=fr['endpoint_adds_value'],
        weight_definition=fr['bins'],frozen=pin(R/'FROZEN.json'),calibration=pin(R/'STAGE2.json'),
        instruction='Load background once and each windows[].ties as a retractable whole-window group. Recompute closure after any retraction. Spanning ties describe the full union only; never retain them after dropping a window. Replace prior1310/1311 copy preferences, do not union them. These conditional synthetic weights authenticate no Eye text, supply no named letters and grant no Eye fitted-recovery permission.',
        no_eye_key_fit=True,no_readable_eye_text=True,recovery_gate_credit=0,eye_check=check_core(eye(),groups))
    dump('COPY_TIES_WEIGHTED',h)
    if s2['hard_bar_passed']:dump('HARD_TIES',h)
    assert all(pin(ROOT/p['path'])==p for p in fr['input_pins']+fr['code_pins'])
    dump('STAGE3',dict(passed=True,chosen=name,eye=summary(groups),eye_copy_ties=s['independent_ties']-126,
        windows=len(units),handoff=pin(R/'COPY_TIES_WEIGHTED.json'),hard_file_written=s2['hard_bar_passed'],
        independent_window_retraction_checks=deletion,historical_pins_unchanged=True,eye_check=h['eye_check']))
    clock('stage3_checkpoint',eye_copy_ties=s['independent_ties']-126,free_classes=len(groups),windows=len(units),hard=s2['hard_bar_passed'])
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='.gitignore'],
        regenerate=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/cv1314_run.py '+stage for stage in ('stage0','stage1','stage2','stage3')],
        preservation='Regenerate in an isolated repository copy/new generated directory; do not overwrite existing cohorts. Four1279 source bodies required, already pinned.',
        dependencies='Python3.12/scipy/python-sat/Apple clang++; one serial worker; numerical thread caps1; no packages installed.'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['stage0','stage1','stage2','stage3']);args=p.parse_args()
    try:globals()[args.stage]()
    except Exception as e:
        dump('FAILURE',dict(stage=args.stage,error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));raise
