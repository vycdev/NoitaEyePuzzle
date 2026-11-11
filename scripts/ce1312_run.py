"""COPYEND1312: evidence-ended puzzle copy preferences; one worker."""
from ce1312_evidence import *
from ce1312_legacy_run import loadlines, append, identifier, pid, rates, cp
from ce1312_trim import trim, eye_row
import argparse, csv, statistics

OLD=ROOT/'results/tietrim_1311_20261111'
DEV=ROOT/'generated/tt1311/dev.jsonl'
LAWS_USED=('L1249','W8','C0nd')

def checkpoint0():
    clock('stage0_additional_before')
    assert read(R/'STAGE0.json')['passed']
    corpus=corpora();rows=loadlines(DEV);old=loadlines(ROOT/'generated/tt1311/trim_dev.jsonl')
    rules=read(OLD/'MENU.json')['rules'];comparisons=[]
    cases={r['case'] for r in read(R/'STAGE0.json')['pilot_replays']}
    for row in rows:
        if row['case'] not in cases:continue
        solver,answer=packet(row['law'],row['language'],row['source'],row['seed'],corpus,row['index']%2,q=.5)
        outputs={r['name']:trim(row,r) for r in rules}
        append(G/'stage0_seals.jsonl',dict(case=row['case'],sha256=sha(outputs)))
        for rule in rules:
            actual=score(outputs[rule['name']],answer['plaintext'],[])
            expected=next(r for r in old if r['case']==row['case'] and r['rule']==rule['name'])
            assert all(expected[k]==v for k,v in actual.items()),(row['case'],rule['name'])
            comparisons.append([row['case'],rule['name']])
    safe=read(OLD/'SAFE_TIES.json');groups=trim(eye_row(),safe['rule']);s=summary(groups)
    assert groups==safe['classes'] and s['independent_ties']==177 and s['free_classes']==850
    rt=[]
    for i,law in enumerate(LAWS):
        solver,answer=packet(law,'en','P',1312000000+i,corpus,0,q=.5)
        rt.append(dict(law=law,**roundtrip(solver,answer)))
    pins=[pin(ROOT/p) for p in ('generated/tk1310/pilot.jsonl','generated/tt1311/dev.jsonl',
        'generated/tt1311/trim_dev.jsonl','generated/tt1311/attributed_wrong_pairs.jsonl',
        'results/tietrim_1311_20261111/SAFE_TIES.json','results/tietrim_1311_20261111/CAUSES.json')]
    dump('PRECHECK',dict(passed=True,rule_score_matches=len(comparisons),comparisons=comparisons,
        safe_ties=s,copy_ties=51,all_law_roundtrips=rt,input_pins=pins,
        duplicate_check='Exact searches in IDEAS, research-map, EYEGEOM, OVERLAP, TIECORE and TIETRIM find no measured tested-cell end rule or passed-test window score. 1311 diagnoses new/new arrows but tests only fixed trims.',
        initial_disk_bytes=10840000*1024,start_utc=START.isoformat(),workers=1,
        owned=['scripts/ce1312_*','generated/ce1312','results/copyend_1312_20261111','notes/COPYEND_20261111.md','notes/pending/step1312_IDEAS_ROWS.md','notes/EYE_FACTS.md fact59 and solver line']))
    clock('stage0_complete_checkpoint',passed=True,score_matches=len(comparisons))

def category(w,k):
    br=geometry()['S3'];a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
    full=FULL_LABELS
    if full[OFF[a[0]]+a[1]]==full[OFF[b[0]]+b[1]]:return 'true_copy_cells'
    same=[v for v in br['windows'] if (v['i'],v['j'],v['t']-v['s'])==(w['i'],w['j'],w['t']-w['s'])]
    parents=[v for v in same if min(v['s']+v['n'],w['s']+w['n'])-max(v['s'],w['s'])>=24]
    if parents and not any(v['s']<=a[1]<v['s']+v['n'] for v in same):return 'overextension_cells'
    return 'spurious_or_misaligned_cells'

br=geometry()['S3'];FULL_LABELS=labels(build(br['windows'],br['fixed_background'],()))

def compact_feature(f):
    return {k:v for k,v in f.items() if k not in ('forward_tested','reverse_tested','tested_either','distance_to_test')}

def stage1():
    clock('stage1_before');assert read(R/'PRECHECK.json')['passed']
    assert not (G/'dev_features.jsonl').exists(),'PRESERVE_DEV'
    corpus=corpora();cats=collections.defaultdict(collections.Counter);windowrows=[];fsby={};tested=collections.Counter();randomtot=collections.Counter()
    for i,row in enumerate(loadlines(DEV)):
        clock('stage1_plant_before',case=row['case'],completed=i)
        solver,answer=packet(row['law'],row['language'],row['source'],row['seed'],corpus,row['index']%2,q=.5)
        ws=row.get('windows') or [dict(w,id=k) for k,w in enumerate(discover(solver['ciphertext']))]
        assert ws==[dict(w,id=k) for k,w in enumerate(discover(solver['ciphertext']))]
        fs=features(solver['ciphertext'],ws,i);fsby[row['case']]=fs
        append(G/'dev_feature_seals.jsonl',dict(case=row['case'],ciphertext_sha256=sha(solver['ciphertext']),features_sha256=sha(fs)))
        append(G/'dev_features.jsonl',dict(case=row['case'],features=fs))
        # Category and answer labels begin only after features are sealed.
        for f in fs:
            w=f['window'];cc=collections.Counter()
            for k in range(w['n']):
                cat=category(w,k);x=cats[cat];x['cells']+=1
                x['forward_tested']+=f['forward_tested'][k];x['reverse_tested']+=f['reverse_tested'][k]
                x['tested_either']+=f['tested_either'][k]
                x['in_untested_end_tail']+=int(k<f['keep_start'] or k>=f['keep_stop'])
                a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
                wrong=answer['plaintext'][a[0]][a[1]]!=answer['plaintext'][b[0]][b[1]]
                x['wrong_cells']+=wrong;x['wrong_in_untested_end_tail']+=wrong and (k<f['keep_start'] or k>=f['keep_stop'])
                cc[cat]+=1
            typ='spurious_window' if cc['spurious_or_misaligned_cells']==w['n'] else 'matched_or_induced_window'
            windowrows.append(dict(case=row['case'],type=typ,cell_categories=dict(cc),**compact_feature(f)))
            randomtot.update(f['control']['counts'])
            tested.update(cells=w['n'],forward_tested=sum(f['forward_tested']),reverse_tested=sum(f['reverse_tested']),
                tested_either=sum(f['tested_either']),forward_passed=f['forward_passed_tests'])
    coverage=collections.defaultdict(collections.Counter);rem=[]
    for x in loadlines(ROOT/'generated/tt1311/attributed_wrong_pairs.jsonl'):
        root=x['root']
        if root['cause']!='ii_overextension':continue
        f=fsby[x['case']][root['window']];k=root['offset'];covered=k<f['keep_start'] or k>=f['keep_stop']
        coverage[x['rule']]['pairs']+=1;coverage[x['rule']]['tail_covered']+=covered
        coverage[x['rule']]['forward_untested']+=not f['forward_tested'][k]
        coverage[x['rule']]['untested_either_direction']+=not f['tested_either'][k]
        if not covered:
            c=coverage[x['rule']];c['remaining_tested_either']+=f['tested_either'][k];c['remaining_forward_tested']+=f['forward_tested'][k]
            if len(rem)<15:rem.append(dict(case=x['case'],rule=x['rule'],window=root['window'],offset=k,
                left_tail=f['left_untested_tail'],right_tail=f['right_untested_tail'],forward_tested=f['forward_tested'][k],
                reverse_tested=f['reverse_tested'][k],distance=f['distance_to_test'][k],root=root))
    for v in coverage.values():v['share']=v['tail_covered']/v['pairs']
    for v in cats.values():
        for key in ('forward_tested','reverse_tested','tested_either','in_untested_end_tail'):v[key+'_share']=v[key]/v['cells']
    def distribution(vals):return dict(min=min(vals),median=statistics.median(vals),mean=statistics.mean(vals),max=max(vals))
    distributions={typ:{key:distribution([r[key] for r in windowrows if r['type']==typ]) for key in
        ('forward_passed_tests','reverse_passed_tests','left_untested_tail','right_untested_tail')} for typ in sorted({r['type'] for r in windowrows})}
    append(G/'stage1_windows.jsonl',dict(windows=windowrows))
    dump('STAGE1',dict(passed=True,plants=60,windows=len(windowrows),categories={k:dict(v) for k,v in cats.items()},
        overextension_pair_coverage={k:dict(v) for k,v in coverage.items()},success80=all(v['share']>=.8 for v in coverage.values()),
        uncovered_examples=rem,window_distributions=distributions,observed=dict(tested),random_alignments=dict(randomtot),
        control_replicates_per_window=CONTROL_REPS,
        control_scope='Uniform starts in the same two bodies, same length; original start pair excluded. Includes other genuine alignments. Whole-bijection survival and at-least-observed passed-test count give smoothed descriptive chance-pass likelihood; not a detector-selection-adjusted p-value.',
        labels='A forward/reverse test sees a previously seen glyph on either side in that direction. Both glyphs new gives no test. All detected tests pass. True-copy label uses full projected pre-edit components; overextension requires the1311 >=24 parent match; others spurious/misaligned.',
        sealing='Ciphertext-only feature hashes written before category/answer scoring. Historical development answers were previously exposed, so this is deterministic hash-before-score practice, not independent fresh blinding.'))
    clock('stage1_checkpoint',windows=len(windowrows),coverage={k:v['share'] for k,v in coverage.items()})


def stage2():
    clock('stage2_before');assert read(R/'STAGE1.json')['passed']
    rules=[dict(name='tested_ends',keep_untested=0),dict(name='tested_ends_keep2',keep_untested=2),
        dict(name='tested_ends_redundant',redundant_alignment=True),
        dict(name='tested_ends_tests4_redundant',min_tests=4,redundant_alignment=True),
        dict(name='tested_ends_tests8',min_tests=8),
        dict(name='tested_ends_tests4_chance02_redundant',min_tests=4,max_chance=.02,redundant_alignment=True)]
    dump('MENU',dict(rules=rules,max_rules=6,definition='Trim left through its reverse-untested prefix and right through its forward-untested suffix; retain only1310 listed intersection atoms, then close. Redundant alignment has the1311 deletion-of-every-support-group meaning. Tests are counted on the original detected window; no rule sees source labels.',
        selection='Among >=58/60 dev zero-wrong with>=30 Eye copy ties, maximize Eye copy ties, then dev successes, then name. If none, rank preference rules with>=30 copy ties by dev successes then Eye copy ties; test best two once.',
        caps='Historical unresolved dev minimum counts as failure. Capped intersections remain listed-only, as in1310/1311. Fresh repair cap20s/5000 sets; unresolved minimum emits background and counts as failure.'))
    dev=loadlines(DEV);fb={r['case']:r['features'] for r in loadlines(G/'dev_features.jsonl')};corpus=corpora();by=collections.defaultdict(list)
    ef=features(eye(),eye_row()['windows'],999999);write(G/'eye_features.json',ef)
    for row in dev:
        fs=fb[row['case']];outs={rule['name']:apply(row,fs,rule) for rule in rules}
        append(G/'dev_rule_seals.jsonl',dict(case=row['case'],blind_sha256=sha(outs)))
        _,body=corpus[row['language']][row['index']%2];text,_=source(body,row['seed'],row['source'],q=.5)
        for rule in rules:
            groups=outs[rule['name']];s=score(groups,text,[])
            rr=dict(case=row['case'],law=row['law'],language=row['language'],source=row['source'],
                countable=not row.get('historical_unresolved',False),independent_copy_ties=s['independent_ties']-126,**s)
            by[rule['name']].append(rr);append(G/'dev_rules.jsonl',dict(rule=rule['name'],**rr))
    curve=[]
    for rule in rules:
        s=summary(apply(eye_row(),ef,rule));stats=rates(by[rule['name']])
        curve.append(dict(rule=rule,eye=dict(s,independent_copy_ties=s['independent_ties']-126),dev=stats,
            eligible=stats['zero_wrong']>=58 and s['independent_ties']-126>=30))
    eligible=[r for r in curve if r['eligible']]
    chosen=max(eligible,key=lambda r:(r['eye']['independent_copy_ties'],r['dev']['zero_wrong'],r['rule']['name'])) if eligible else None
    preference=sorted(curve,key=lambda r:(r['eye']['independent_copy_ties']>=30,r['dev']['zero_wrong'],r['eye']['independent_copy_ties'],r['rule']['name']),reverse=True)[:2]
    tested=[chosen] if chosen else preference
    dump('STAGE2',dict(passed=bool(chosen),curve=curve,selected=chosen,preferences=preference,tested=tested))
    freeze=dict(rules=[r['rule'] for r in tested],eligible_hard_rule=chosen is not None,plants=120,
        arms='L1249/W8/C0nd x en/fi x P/T(q1/2), 10 per full arm',
        seed='1312310000000 + 100*plant_id + 17; plant_id=index*12+arm_index, arm order product(en,fi;P,T;L1249,W8,C0nd)',
        book_index='(index+1)%2; alternate1279 work at same index; none of1298 reserved works',
        budget='20s repair/5000 alternatives; same solver as1310. Listed-only intersections explicitly flagged; unresolved minima fail.',
        success='Frozen eligible rule only: >=114/120 zero-wrong and >=18/20 for each law x language arm, plus>=9/10 in each full law/language/source arm. Marginal exact Clopper-Pearson95 and conservative Bonferroni pooled bounds reported.',
        blind='Outputs and feature hashes sealed before answer scoring; no tuning or replacement after fresh generation.',
        fresh_independence='New unique source/key seeds per plant; unchanged finite four-book corpus and projection law. Conditional synthetic rates, not authentication of Eye plaintext.',
        source_pin=pin(ROOT/'results/eyegeom_1279_20261110/SOURCES.json'),
        code_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ce1312_*'))],
        utc=dt.datetime.now(dt.timezone.utc).isoformat())
    dump('FROZEN',freeze)
    with (R/'TRADEOFF.csv').open('w') as f:
        wr=csv.writer(f);wr.writerow(['rule','dev_zero_wrong','dev_n','mean_wrong_pairs','eye_copy_ties','eye_free_classes'])
        for c in curve:wr.writerow([c['rule']['name'],c['dev']['zero_wrong'],60,c['dev']['mean_wrong_pairs'],c['eye']['independent_copy_ties'],c['eye']['free_classes']])
    clock('stage2_checkpoint',selected=chosen['rule']['name'] if chosen else None,
        curve=[(r['rule']['name'],r['dev']['zero_wrong'],r['eye']['independent_copy_ties']) for r in curve])


def score_atoms(atoms,text):
    bins=collections.defaultdict(lambda:[0,0]);windows=collections.defaultdict(lambda:[0,0]);unique={}
    for a in atoms:
        u,v=a['a'],a['b'];wrong=text[u[0]][u[1]]!=text[v[0]][v[1]]
        # One occurrence per window is a retraction unit, not an independent
        # statistical sample. Duplicates across windows are disclosed.
        if not a['is_background']:
            for feat,val in feature_keys(a).items():
                bins[feat+'|'+val][0]+=1;bins[feat+'|'+val][1]+=wrong
        windows[str(a['window'])][0]+=1;windows[str(a['window'])][1]+=wrong
        unique[tuple(sorted((tuple(u),tuple(v))))]=wrong
    return dict(bins=dict(bins),windows=dict(windows),direct_atom_occurrences=len(atoms),
        unique_direct_pairs=len(unique),unique_direct_wrong=sum(unique.values()))


def stage3():
    clock('stage3_before');frozen=read(R/'FROZEN.json')
    for p in frozen['code_pins']+[frozen['source_pin']]:assert pin(ROOT/p['path'])==p,('FROZEN_CHANGED',p)
    assert not (G/'fresh.jsonl').exists(),'PRESERVE_FRESH'
    corpus=corpora();rules=frozen['rules'];allrows=collections.defaultdict(list);allbins=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]));oldseeds={r['seed'] for r in loadlines(DEV)}
    arms=list(itertools.product(('en','fi'),('P','T'),LAWS_USED))
    for index in range(10):
        for ai,(lang,model,law) in enumerate(arms):
            plant_id=index*12+ai;seed=1312310000000+100*plant_id+17;assert seed not in oldseeds
            case=f'{law}_{lang}_{model}_{index}';clock('stage3_plant_before',completed=plant_id,case=case)
            solver,answer=packet(law,lang,model,seed,corpus,(index+1)%2,q=.5)
            result,parts,ws=blind(solver['ciphertext'],2000000+plant_id,cap=20,enumerate_cap=5000)
            unresolved=parts is None
            row=dict(unresolved=True) if unresolved else dict(windows=ws,selected_edits=result['selected_edits'],core_labels=labels(parts['b_intersection']))
            # Controls are computed for all windows under every rule; never
            # condition the fresh feature extraction on its planted answer.
            fs=features(solver['ciphertext'],ws,100000+plant_id)
            outputs={r['name']:apply(row,fs,r) for r in rules}
            atoms={r['name']:atom_features(row,fs,r,outputs[r['name']]) for r in rules}
            seal=dict(case=case,seed=seed,ciphertext_sha256=sha(solver['ciphertext']),features_sha256=sha(fs),
                output_sha256=sha(outputs),atoms_sha256=sha(atoms),pipeline=result)
            append(G/'fresh_seals.jsonl',seal)
            # Answer evaluation begins here, after all outputs for this plant
            # are immutable. No full packet or answer is retained on disk.
            rt=roundtrip(solver,answer)
            for rule in rules:
                name=rule['name'];s=score(outputs[name],answer['plaintext'],[]);diagnostic=score_atoms(atoms[name],answer['plaintext'])
                for k,v in diagnostic['bins'].items():
                    allbins[name][k][0]+=v[0];allbins[name][k][1]+=v[1]
                rr=dict(case=case,rule=name,law=law,language=lang,source=model,index=index,seed=seed,
                    book_index=(index+1)%2,book=answer['book'],countable=not unresolved,
                    independent_copy_ties=s['independent_ties']-126,**s,
                    diagnostics=diagnostic,seal=seal,roundtrip=rt,windows=len(ws),
                    window_features=[compact_feature(f) for f in fs])
                allrows[name].append(rr);append(G/'fresh.jsonl',rr)
            clock('stage3_plant_checkpoint',completed=plant_id+1,wrong={n:allrows[n][-1]['wrong_pairs'] for n in allrows},unresolved=unresolved)
    summaries={name:rates(rows) for name,rows in allrows.items()};precisions={}
    for name,bins in allbins.items():
        precisions[name]={k:dict(n=v[0],correct=v[0]-v[1],wrong=v[1],precision=(v[0]-v[1])/v[0],
            descriptive_pair_CP95=cp(v[0]-v[1],v[0])) for k,v in bins.items()}
    passed=False
    if frozen['eligible_hard_rule']:
        rr=next(iter(summaries.values()));raw=next(iter(allrows.values()))
        cross=[sum(r['countable'] and r['zero_wrong'] for r in raw if r['law']==law and r['language']==lang)>=18 for law,lang in itertools.product(LAWS_USED,('en','fi'))]
        passed=rr['zero_wrong']>=114 and all(cross) and all(a['zero_wrong']>=9 for a in rr['arms'])
    dump('STAGE3',dict(passed=passed,eligible_hard_rule=frozen['eligible_hard_rule'],plants=120,rates=summaries,
        precision=precisions,unresolved={n:120-r['countable'] for n,r in summaries.items()},
        enumeration_caps={name:sum(r['seal']['pipeline'].get('enumeration_capped',False) for r in rows) for name,rows in allrows.items()},
        precision_scope='Held-out descriptive nonbackground direct-atom occurrence precision; windows and ties are dependent, so pair CP intervals are descriptive only, not exact joint tie-set guarantees. Plant/arm incidence uses exact marginal CP95; pooled CP working only; conservative arm bounds supplied.',
        no_eye_fit=True,no_readable_eye_text=True))
    clock('stage3_checkpoint',passed=passed,zero_wrong={n:r['zero_wrong'] for n,r in summaries.items()})


def stage4():
    clock('stage4_before');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json');chosen=s2['selected'] or s2['preferences'][0];rule=chosen['rule']
    ef=read(G/'eye_features.json');row=eye_row();groups=apply(row,ef,rule);s=summary(groups)
    atoms=atom_features(row,ef,rule,groups);prec=s3['precision'][rule['name']]
    # Weight is empirical precision in held-out joint feature bin. Sparse
    # bins back off to tested/not-tested, then all held-out direct atoms.
    total=sum(v['n'] for k,v in prec.items() if k.startswith('tested|'));correct=sum(v['correct'] for k,v in prec.items() if k.startswith('tested|'))
    windows=collections.defaultdict(list)
    for a in atoms:
        keys=feature_keys(a);key='joint|'+keys['joint'];used=key
        if key not in prec or prec[key]['n']<30:used='tested|'+keys['tested']
        p=prec.get(used);weight=1. if a['is_background'] else p['precision'] if p else correct/total if total else 0.
        windows[a['window']].append(dict(a,weight=weight,weight_bin=used,weight_n=p['n'] if p else total,
            weight_scope='Existing conditional background premise' if a['is_background'] else 'Held-out nonbackground empirical marginal precision; do not multiply dependent weights.'))
    retraction=[]
    for wi,aa in sorted(windows.items()):
        f=ef[wi];retraction.append(dict(window_id=wi,window=f['window'],evidence=compact_feature(f),ties=aa,
            tie_occurrences=len(aa),retraction_unit=f'window_{wi}',
            deletion='Remove these direct atoms then rebuild the partition from background plus all remaining windows. Never keep transitive spanning ties from a deleted window.'))
    # Direct window atoms must generate precisely the released classes.
    direct=[[a['a'],a['b']] for a in atoms]
    assert partition(L,geometry()['S3']['fixed_background']+direct)==groups,'RETRACTION_GRAPH_MISMATCH'
    h=dict(version='copyend1312-v1',status='FRESH_PASS_CONDITIONAL_HARD_TIES' if s3['passed'] else 'RETRACTABLE_BY_WINDOW_ONLY',
        coordinates='zero-based body clocks; published c0 removed',lengths=L,body_order=NAMES,rule=rule,
        background=geometry()['S3']['fixed_background'],background_rank=126,opening_rank=109,
        classes=groups,spanning_ties=edges_of(groups),windows=retraction,**s,
        independent_copy_ties=s['independent_ties']-126,direct_atom_occurrences=len(atoms),
        unique_direct_atoms=len({tuple(sorted((tuple(a['a']),tuple(a['b'])))) for a in atoms}),
        dev=chosen['dev'],fresh=s3['rates'][rule['name']],fresh_pass=s3['passed'],
        all_window_evidence=[compact_feature(f) for f in ef],
        instruction='Use conditional hard copy ties only after a fresh pass; otherwise use these weighted direct atoms as retractable window groups. Rebuild transitive closure after each retraction. Keep openings/background under their existing source premise. Do not union with the1310/1311 copy sets. No Eye recovery-run permission follows.',
        weights='Held-out joint-bin direct-atom precision if n>=30; otherwise tested/not-tested bin, otherwise overall. These are dependent source/key-prior estimates, not authenticated probabilities for Eye letters.',
        recovery_gate_credit=0,no_eye_key_fit=True,no_readable_eye_text=True,eye_check=check_core(eye(),groups))
    dump('EVIDENCE_TIES',h)
    eyecontrol=collections.Counter();obs=collections.Counter()
    for f in ef:
        eyecontrol.update(f['control']['counts']);obs.update(windows=1,cells=f['window']['n'],
            forward_passed_tests=f['forward_passed_tests'],reverse_passed_tests=f['reverse_passed_tests'],
            tested_either=sum(f['tested_either']),left_tail=f['left_untested_tail'],right_tail=f['right_untested_tail'])
    dump('EYE_EVIDENCE',dict(observed=dict(obs),random_counts=dict(eyecontrol),windows=[compact_feature(f) for f in ef],
        control_reps=CONTROL_REPS,chance_scope=read(R/'STAGE1.json')['control_scope']))
    clock('stage4_checkpoint',status=h['status'],eye_copy_ties=h['independent_copy_ties'],free_classes=len(groups))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['precheck','stage1','stage2','stage3','stage4']);a=p.parse_args()
    try:(checkpoint0 if a.stage=='precheck' else globals()[a.stage])()
    except Exception as e:
        dump('FAILURE',dict(stage=a.stage,error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));raise
