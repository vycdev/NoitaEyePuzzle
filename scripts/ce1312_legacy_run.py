"""TIETRIM1311: trace and trim synthetic puzzle copy hypotheses, one worker."""
from ce1312_pipeline import *
from ce1312_trim import trim, eye_row
import argparse
import csv
import statistics
from scipy.stats import beta

OLD = ROOT/'results/tiecore_1310_20261111'
PILOT = ROOT/'generated/tk1310/pilot.jsonl'
LAWS_USED = ('L1249','W8','C0nd')

def loadlines(p):
    return [json.loads(s) for s in Path(p).read_text().splitlines()]

def append(p,x):
    with Path(p).open('a') as f:
        f.write(json.dumps(x,sort_keys=True,allow_nan=False)+'\n')

def identifier(row):
    return f"{row['law']}_{row['language']}_{row['source']}_{row['index']}"

def pid(row):
    return row['index']*12+list(itertools.product(('en','fi'),('P','T'),LAWS_USED)).index((row['language'],row['source'],row['law']))

def stage0():
    clock('stage0_before')
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=9000,workers=1,
        initial_free_bytes=10920000*1024,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        duplicate_check='No prior attribution of wrong hidden-letter ties in the 1251/1267/1279/1310 pipeline or validated trimmed rule. Earlier maximal-extension map failures and1057 visibility tests concern different laws/measurements.',
        owned=['scripts/ce1312_*','generated/ce1312','results/copyend_1312_20261111','notes/TIETRIM_20261111.md','notes/pending/step1311_IDEAS_ROWS.md','notes/EYE_FACTS.md fact58 and solver line'],
        historical_generated_read_only=True))
    p=read(OLD/'PROTOCOL.json')
    pins=p['code_pins']+[p['source_books'],pin(PILOT)]
    ep=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')
    pins+=ep['code_pins']+[ep['geometry'],ep['sources']]
    for v in pins:
        assert pin(ROOT/v['path'])==v,('PIN_MISMATCH',v['path'])
    dump('PINS',dict(inputs=pins,contracts=[pin(ROOT/x) for x in (
        'results/overlap_1251_20261110/REBUILT_CONTRACT.json',
        'results/editcells_1267_20261110/REPAIRED_CONTRACT.json',
        'results/tiecore_1310_20261111/TIE_CORE.json',
        'results/tiecore_1310_20261111/STAGE1.json','data/derived/messages.json')]))
    for src,dest in [('ce1312_oracle.cpp','oracle.dylib'),('ce1312_detect.cpp','detect.dylib')]:
        clock('stage0_compile_before',source=src)
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dest)],check=True)
    geo=geometry()['S3'];ct=eye();found=discover(ct)
    tup=lambda w:(w['i'],w['s'],w['j'],w['t'],w['n'])
    assert sorted(map(tup,found))==sorted(map(tup,geo['windows'])) and len(found)==18
    sets=read(ROOT/'results/editcells_1267_20261110/EYE_S3.json')['optimal_sets']
    core=None
    inst=Instance(ct,geo['windows'],geo['fixed_background'])
    for edits in sets:
        assert inst.fastclose(edits)
        v=labels(build(geo['windows'],geo['fixed_background'],edits))
        core=v if core is None else meet(core,v)
    groups=from_labels(core)
    assert groups==read(OLD/'TIE_CORE.json')['classes']
    assert len(sets)==940 and len(groups)==724 and summary(groups)['tied_pairs']==641
    corpus=corpora();rows=loadlines(PILOT);replays=[]
    for law in LAWS_USED:
        for lang in ('en','fi'):
            row=next(r for r in rows if r['law']==law and r['language']==lang and r['pipeline'].get('enumeration')=='COMPLETE')
            clock('stage0_replay_before',case=identifier(row))
            solver,answer=packet(law,lang,row['source'],row['seed'],corpus,row['index']%2,q=.5)
            rt=roundtrip(solver,answer)
            out,parts,ws,fit=blind(solver['ciphertext'],pid(row),enumerate_cap=row['pipeline']['alternatives'],return_fit=True)
            assert out['blind_sha256']==row['pipeline']['blind_sha256']
            assert out['alternatives_sha256']==row['pipeline']['alternatives_sha256']
            for name in ('selected_edits','random_edits','minimum','windows'):
                assert json.loads(json.dumps(out[name]))==row['pipeline'][name],(name,out[name],row['pipeline'][name])
            scores={k:score(v,answer['plaintext'],ws) for k,v in parts.items()}
            assert scores==row['rules']
            replays.append(dict(case=identifier(row),seed=row['seed'],blind_sha256=out['blind_sha256'],
                edits_match=True,all_rule_scores_match=True,**rt))
            clock('stage0_replay_checkpoint',completed=len(replays))
    dump('STAGE0',dict(passed=True,pilot_replays=replays,eye_windows=18,eye_repairs=940,
        eye_core=summary(groups),eye_core_check=check_core(ct,groups),frozen_pins_match=True))
    clock('stage0_checkpoint',passed=True)

def atom_edges(ws,edits):
    holes=set(map(tuple,edits));out=[]
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:
                u,v=sorted((OFF[a[0]]+a[1],OFF[b[0]]+b[1]))
                out.append((u,v,w['id'],k))
    return out

def graph_of(ws,edits):
    graph=[[] for _ in CELLS]
    for a,b in geometry()['S3']['fixed_background']:
        u,v=OFF[a[0]]+a[1],OFF[b[0]]+b[1]
        graph[u].append((v,-1,-1));graph[v].append((u,-1,-1))
    for u,v,wi,k in atom_edges(ws,edits):
        graph[u].append((v,wi,k));graph[v].append((u,wi,k))
    return [sorted(set(v)) for v in graph]

def rooted_paths(graph,root):
    parent={root:None};queue=collections.deque([root])
    while queue:
        u=queue.popleft()
        for v,wi,k in graph[u]:
            if v not in parent:
                parent[v]=(u,wi,k);queue.append(v)
    return parent

def getpath(parent,a,b):
    path=[]
    while b!=a:
        u,wi,k=parent[b];path.append((u,b,wi,k));b=u
    return path[::-1]

def cause_of(w,k,text,ct):
    nominal=geometry()['S3']['windows'];holes=set(map(tuple,geometry()['S3']['edit_cells']))
    same=[v for v in nominal if (v['i'],v['j'],v['t']-v['s'])==(w['i'],w['j'],w['t']-w['s'])]
    parents=[v for v in same if min(v['s']+v['n'],w['s']+w['n'])-max(v['s'],w['s'])>=24]
    a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
    result=dict(window=w['id'],offset=k,left=list(a),right=list(b),nominal_parents=[v['id'] for v in parents],
        touching_true_edit=a in holes or b in holes)
    if not parents:
        return dict(result,cause='i_spurious_or_alignment',edge_distance=None,post_divergence_agreement=None)
    covering=[v for v in same if v['s']<=a[1]<v['s']+v['n']]
    if covering:
        return dict(result,cause='iii_unpunctured_edit' if result['touching_true_edit'] else 'iv_other_inside_nominal',
            edge_distance=0,post_divergence_agreement=None)
    closest=min(parents,key=lambda v:min(abs(a[1]-v['s']),abs(a[1]-(v['s']+v['n']-1))))
    distance=min(abs(a[1]-closest['s']),abs(a[1]-(closest['s']+closest['n']-1)))
    arrows=collections.defaultdict(set);inv=collections.defaultdict(set)
    for q in range(closest['n']):
        x=(closest['i'],closest['s']+q);y=(closest['j'],closest['t']+q)
        if x not in holes and y not in holes:
            xx,yy=ct[x[0]][x[1]],ct[y[0]][y[1]];arrows[xx].add(yy);inv[yy].add(xx)
    x,y=ct[a[0]][a[1]],ct[b[0]][b[1]]
    explanation='existing_copy_arrow' if arrows[x]=={y} else 'novel_bijective_arrow' if not arrows[x] and not inv[y] else 'different_segment_or_map'
    return dict(result,cause='ii_overextension',edge_distance=distance,
        extension_side='left' if a[1]<closest['s'] else 'right',post_divergence_agreement=explanation,
        equal_glyphs=x==y)

def trace_plant(row,solver,answer,parts,ws):
    text=answer['plaintext'];ct=solver['ciphertext'];edits=row['pipeline']['selected_edits']
    graph=graph_of(ws,edits);direct=collections.defaultdict(list)
    for u,v,wi,k in atom_edges(ws,edits):direct[u,v].append((wi,k))
    supports=collections.Counter()
    base=geometry()['S3']['fixed_background']
    # Independent support means a distinct detected maximal window can
    # establish the pair by itself, together with the frozen background.
    for w in ws:
        supports.update(allpairs(build([w],base,edits)))
    causes=collections.defaultdict(collections.Counter);root_causes=collections.defaultdict(set);features=[];wrongrows=[]
    for rule in ('a_selected','b_intersection'):
        groups=parts[rule]
        sizes={OFF[b]+t:len(g) for g in groups for b,t in g}
        by_a=collections.defaultdict(list)
        for a,b in sorted(allpairs(groups)):by_a[a].append(b)
        for a,bs in by_a.items():
            parent=rooted_paths(graph,a)
            for b in bs:
                path=getpath(parent,a,b);wrong=text[CELLS[a][0]][CELLS[a][1]]!=text[CELLS[b][0]][CELLS[b][1]]
                links=direct.get((a,b),[])
                pathlinks=[(wi,k) for _,_,wi,k in path if wi>=0]
                visible=links or pathlinks
                puncture_distances=[abs(CELLS[p][1]-t) for p in (a,b) for body,t in edits if body==CELLS[p][0]]
                f=dict(case=identifier(row),rule=rule,a=a,b=b,body_a=CELLS[a][0],body_b=CELLS[b][0],
                    wrong=int(wrong),window_length=max([ws[wi]['n'] for wi,k in visible] or [0]),
                    nearest_window_end=min([min(k,ws[wi]['n']-1-k) for wi,k in visible] or [-1]),
                    nearest_puncture=min(puncture_distances or [-1]),independent_window_support=supports[a,b],
                    class_size=sizes[a],transitive_only=not links,path_length=len(path))
                features.append(f)
                if wrong:
                    root=next((e for e in path if text[CELLS[e[0]][0]][CELLS[e[0]][1]]!=text[CELLS[e[1]][0]][CELLS[e[1]][1]]),None)
                    assert root is not None and root[2]>=0,'WRONG_FIXED_BACKGROUND'
                    u,v,wi,k=root;cause=cause_of(ws[wi],k,text,ct)
                    wrongrows.append(dict(f,root=cause));causes[rule][cause['cause']]+=1
                    root_causes[rule].add((min(u,v),max(u,v),cause['cause']))
    for rule in causes:
        assert sum(causes[rule].values())==row['rules'][rule]['wrong_pairs']
    return dict(causes={k:dict(v) for k,v in causes.items()},
                distinct_wrong_links={k:dict(collections.Counter(c for a,b,c in v)) for k,v in root_causes.items()}),features,wrongrows

def stage1():
    clock('stage1_before');assert read(R/'STAGE0.json')['passed']
    rows=loadlines(PILOT);corpus=corpora();done=[]
    target=G/'dev.jsonl';assert not target.exists(),'DO_NOT_OVERWRITE_DEV'
    details=G/'wrong_pairs.jsonl';featurepath=G/'pair_features.csv'
    total=collections.defaultdict(collections.Counter);extras=[]
    with featurepath.open('w') as fout:
        writer=None
        for row in rows:
            clock('stage1_plant_before',case=identifier(row),completed=len(done))
            solver,answer=packet(row['law'],row['language'],row['source'],row['seed'],corpus,row['index']%2,q=.5)
            rt=roundtrip(solver,answer)
            if row['pipeline']['status']!='EXACT_MINIMUM':
                out=dict(case=identifier(row),historical_unresolved=True,seed=row['seed'],law=row['law'],
                    language=row['language'],source=row['source'],index=row['index'],roundtrip=rt)
                append(target,out);done.append(out);continue
            result,parts,ws,fit=blind(solver['ciphertext'],pid(row),cap=180,
                enumerate_cap=row['pipeline']['alternatives'],return_fit=True)
            assert result['blind_sha256']==row['pipeline']['blind_sha256'],('BLIND_REPLAY_CHANGED',identifier(row))
            assert result['alternatives_sha256']==row['pipeline']['alternatives_sha256']
            append(G/'dev_seals.jsonl',dict(case=identifier(row),blind_sha256=result['blind_sha256'],alternatives_sha256=result['alternatives_sha256']))
            for rule,groups in parts.items():assert score(groups,answer['plaintext'],ws)==row['rules'][rule]
            trace,features,wrongs=trace_plant(row,solver,answer,parts,ws)
            if writer is None:
                writer=csv.DictWriter(fout,fieldnames=list(features[0]));writer.writeheader()
            writer.writerows(features);fout.flush()
            for wrong in wrongs:append(details,wrong)
            for rule,v in trace['causes'].items():total[rule].update(v)
            trueholes=geometry()['S3']['edit_cells'];inst=Instance(solver['ciphertext'],ws,geometry()['S3']['fixed_background'])
            nominal=Instance(solver['ciphertext'],geometry()['S3']['windows'],inst.base)
            assert nominal.fastclose(trueholes),'TRUE_REPAIRED_COPIES_REJECTED'
            true_holes_close=inst.fastclose(trueholes)
            wrong_atoms={k for k,v in enumerate(inst.atoms) if answer['plaintext'][v['left'][0]][v['left'][1]]!=answer['plaintext'][v['right'][0]][v['right'][1]]}
            assert inst.oracle(only=set(range(len(inst.atoms)))-wrong_atoms)['close']
            repair_diagnostic=dict(minimum=result['minimum'],planted_edits=2,detected_at_planted_holes_close=true_holes_close,
                nominal_at_planted_holes_close=True,detected_wrong_atoms=len(wrong_atoms),all_true_detected_atoms_close=True)
            extras.append(repair_diagnostic)
            out=dict(case=identifier(row),seed=row['seed'],law=row['law'],language=row['language'],source=row['source'],index=row['index'],
                pipeline=row['pipeline'],roundtrip=rt,causes=trace,repair_diagnostic=repair_diagnostic,
                windows=ws,selected_edits=row['pipeline']['selected_edits'],core_labels=labels(parts['b_intersection']),
                possible_punctures=sorted({tuple(c) for edits in fit['optimal_sets'] for c in edits}),
                baseline_rules=row['rules'])
            append(target,out);done.append(out)
            clock('stage1_plant_checkpoint',completed=len(done),causes=trace['causes'])
    counts={k:dict(v) for k,v in total.items()}
    shares={k:sum(n for c,n in v.items() if c.startswith(('i_','ii_','iii_')))/sum(v.values()) for k,v in total.items()}
    dump('CAUSES',dict(pair_weighted=counts,attributed_share=shares,success=all(v>=.95 for v in shares.values()),
        path='Lexicographically ordered shortest path in the selected repaired window/background graph, from the earlier flat endpoint; first link whose planted letters differ. Intersection pairs use the same selected-branch witness because every core pair belongs to that branch.',
        parent='Same body pair and offset with at least24 nominal overlapping cells; otherwise spurious/alignment. Exterior of every nominal same-alignment interval is overextension; interior edited endpoints are unpunctured edits.',
        features='All tied pairs in pair_features.csv; direct-window features when direct, otherwise extrema over the witness path. Support is number of distinct detected maximal windows each establishing the pair alone with fixed background. Distances use blind selected punctures; -1 means none.',
        post_divergence='Overextension records distinguish an already anchored copy-map arrow, a new bijective arrow, and a different segment/map; equal-glyph status separately retained.',
        per_pair_receipt=pin(details),features_receipt=pin(featurepath)))
    dump('STAGE1',dict(passed=True,plants=len(done),exact_historical=len(extras),historical_unresolved=len(done)-len(extras),
        above_two=sum(v['minimum']>2 for v in extras),minimum_histogram=dict(sorted(collections.Counter(v['minimum'] for v in extras).items())),
        planted_holes_reject=sum(not v['detected_at_planted_holes_close'] for v in extras),nominal_planted_holes_pass=len(extras),
        causes=counts,attributed_share=shares,bulk=pin(target)))
    clock('stage1_checkpoint',plants=len(done),causes=counts)

def cp(k,n,alpha=.05):
    return [0. if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),
            1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))] if n else [0.,1.]

def rates(rows):
    def one(rr):
        good=[r for r in rr if r['countable']];k=sum(r['zero_wrong'] for r in good);n=len(rr)
        return dict(plants=n,countable=len(good),zero_wrong=k,share=k/n,
            working_CP95=cp(k,n),mean_wrong_pairs=statistics.mean(r['wrong_pairs'] for r in good) if good else None,
            mean_independent_copy_ties=statistics.mean(r['independent_copy_ties'] for r in good) if good else 0,
            failures=[dict(case=r['case'],wrong_pairs=r['wrong_pairs'],countable=r['countable']) for r in rr if not r['countable'] or not r['zero_wrong']])
    arms=[]
    for law,lang,model in itertools.product(LAWS_USED,('en','fi'),('P','T')):
        rr=[r for r in rows if (r['law'],r['language'],r['source'])==(law,lang,model)]
        if rr:arms.append(dict(law=law,language=lang,source=model,**one(rr)))
    result=one(rows);result['arms']=arms
    # Source streams are shared across laws in development. Use weighted
    # simultaneous arm intervals for a pooled bound without independence.
    bounds=[cp(a['zero_wrong'],a['plants'],.05/len(arms)) for a in arms]
    result['conservative_pooled95']=[sum(a['plants']/len(rows)*v[j] for a,v in zip(arms,bounds)) for j in (0,1)]
    result['interval_scope']='Marginal Clopper-Pearson95 per law/language/source arm; pooled CP is a working binomial summary only. Weighted Bonferroni arm bounds give conservative pooled95 without cross-law independence.'
    result['laws']={law:one([r for r in rows if r['law']==law]) for law in LAWS_USED}
    result['languages']={lang:one([r for r in rows if r['language']==lang]) for lang in ('en','fi')}
    return result

def stage2():
    clock('stage2_before');assert read(R/'STAGE1.json')['passed']
    # Eight development-only choices, no added menu after their results.
    rules=[dict(name='trim4',trim=4),dict(name='trim8',trim=8),dict(name='trim12',trim=12),
        dict(name='trim4_redundant',trim=4,redundant_alignment=True),
        dict(name='trim8_redundant',trim=8,redundant_alignment=True),
        dict(name='trim12_redundant',trim=12,redundant_alignment=True),
        dict(name='trim8_drop_punctured',trim=8,drop_punctured_window=True),
        dict(name='trim8_small2',trim=8,max_copy_class=2)]
    dump('MENU',dict(rules=rules,chosen_on_development_only=True,max_rules=8,
        definition='Trim raw detected windows before transitive closure, retain only atoms whose endpoints are in the1310 intersection. All frozen background ties remain. Redundant means the relation survives deletion of every one body-pair/offset group, so nested hits are one support.',
        unresolved='Emit frozen background only, but count an unresolved historical minimum as a failed plant for selection.',
        floor='At least30 independent COPY ties beyond background rank126; opening/background equalities alone cannot qualify.',
        enumeration='Historical listed-only intersections are used exactly as replayed, with their original caps disclosed. No capped list is renamed an exhaustive all-repair core. This task measures empirical zero-error incidence, not1310 precision or the owner recovery gate.'))
    rows=loadlines(G/'dev.jsonl');corpus=corpora();byrule=collections.defaultdict(list);base_rank=126
    er=eye_row();eyes={r['name']:trim(er,r) for r in rules}
    for row in rows:
        outputs={r['name']:trim(row,r) for r in rules}
        append(G/'trim_dev_seals.jsonl',dict(case=row['case'],blind_sha256=sha(outputs)))
        book,body=corpus[row['language']][row['index']%2]
        text,provenance=source(body,row['seed'],row['source'],q=.5)
        for rule in rules:
            groups=outputs[rule['name']];v=score(groups,text,[])
            if not row.get('historical_unresolved'):
                original=row['core_labels'];assert all(len({original[OFF[b]+t] for b,t in g})==1 for g in groups)
            out=dict(case=row['case'],law=row['law'],language=row['language'],source=row['source'],
                countable=not row.get('historical_unresolved',False),independent_copy_ties=v['independent_ties']-base_rank,**v)
            byrule[rule['name']].append(out)
            append(G/'trim_dev.jsonl',dict(rule=rule['name'],**out))
    curve=[]
    for rule in rules:
        name=rule['name'];es=summary(eyes[name]);stats=rates(byrule[name])
        curve.append(dict(rule=rule,eye={**es,'independent_copy_ties':es['independent_ties']-base_rank},dev=stats,
            eligible=stats['zero_wrong']>=58 and es['independent_ties']-base_rank>=30))
    eligible=[c for c in curve if c['eligible']]
    selected=max(eligible,key=lambda c:(c['eye']['independent_ties'],c['dev']['zero_wrong'],c['rule']['name'])) if eligible else None
    diagnostic=max((c for c in curve if c['eye']['independent_copy_ties']>=30),
        key=lambda c:(c['dev']['zero_wrong'],c['eye']['independent_ties'],c['rule']['name']),default=None)
    if diagnostic is None:diagnostic=max(curve,key=lambda c:(c['dev']['zero_wrong'],c['eye']['independent_ties']))
    dump('STAGE2',dict(passed=selected is not None,curve=curve,selected=selected,diagnostic=diagnostic,
        stage3='REQUIRED' if selected else 'MANDATORY_STOP_NO_RULE_58_OF60_WITH30_COPY_TIES',
        failed_minimum_counts_as_failure=True,dev_plants=len(rows),source_books=pin(ROOT/'results/eyegeom_1279_20261110/SOURCES.json')))
    if selected:
        freeze=dict(rule=selected['rule'],dev=selected['dev'],eye=selected['eye'],
            code_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ce1312_*'))],
            fresh=dict(plants=120,per_full_arm=10,laws=LAWS_USED,languages=['en','fi'],sources=['P','T'],q=.5,
                seed='1311310000000+100*plant_id+7; plant_id=index*12+arm_index; index0..9',
                book_index='(index+1)%2, opposite to development at the same index',
                source_scope='Exact four1279 works, no1298 reserved works; new independent seed per plant, no resampling.',
                blind_repair='Unchanged1310 detector, cap20seconds/5000 alternatives; listed-only core if enumeration caps; unresolved minimum emits background and counts as failure.',
                success='At least114/120 zero-wrong and at least18/20 in each law-by-language arm (hence also90% in each marginal law and language); unresolved minima count as failures.',
                sealing='Seal blind partition hash before accessing planted plaintext for scoring; discard packet after each plant.'),
            source_pin=pin(ROOT/'results/eyegeom_1279_20261110/SOURCES.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat())
        dump('FROZEN_RULE',freeze)
    else:
        dump('STAGE3_SKIP',dict(status='MANDATORY_STOP',fresh_plants=0,qualifying_rule=None,
            reason='No rule has>=58/60 dev zero-wrong plants and>=30 Eye independent copy ties beyond the126 background ties.',
            diagnostic_rule=diagnostic['rule'],diagnostic_is_not_fresh_validated=True))
    clock('stage2_checkpoint',eligible=len(eligible),selected=selected['rule']['name'] if selected else None,
        curve=[(c['rule']['name'],c['dev']['zero_wrong'],c['eye']['independent_copy_ties']) for c in curve])

def stage3():
    clock('stage3_before');assert read(R/'STAGE2.json')['passed']
    frozen=read(R/'FROZEN_RULE.json')
    for p in frozen['code_pins']+[frozen['source_pin']]:assert pin(ROOT/p['path'])==p
    path=G/'fresh.jsonl';assert not path.exists(),'DO_NOT_OVERWRITE_FRESH'
    corpus=corpora();rows=[];arms=list(itertools.product(('en','fi'),('P','T'),LAWS_USED))
    oldseeds={r['seed'] for r in loadlines(PILOT)}
    for index in range(10):
        for ai,(lang,model,law) in enumerate(arms):
            plant_id=index*12+ai;seed=1311310000000+100*plant_id+7
            assert seed not in oldseeds
            case=f'{law}_{lang}_{model}_{index}'
            clock('stage3_plant_before',completed=len(rows),case=case)
            solver,answer=packet(law,lang,model,seed,corpus,(index+1)%2,q=.5)
            result,parts,ws=blind(solver['ciphertext'],1000000+plant_id,cap=20,enumerate_cap=5000)
            unresolved=parts is None
            row=dict(unresolved=unresolved) if unresolved else dict(windows=ws,core_labels=labels(parts['b_intersection']),selected_edits=result['selected_edits'])
            groups=trim(row,frozen['rule'])
            seal=dict(case=case,seed=seed,blind_sha256=sha(groups),ciphertext_sha256=sha(solver['ciphertext']),pipeline=result)
            append(G/'fresh_seals.jsonl',seal)
            # Evaluation begins only after the blind result is sealed.
            rt=roundtrip(solver,answer);scored=score(groups,answer['plaintext'],[])
            out=dict(case=case,law=law,language=lang,source=model,index=index,seed=seed,book_index=(index+1)%2,
                book=answer['book'],draw_offsets_sha256=sha(answer['source']['prose_draw_offsets']),
                countable=not unresolved,independent_copy_ties=scored['independent_ties']-126,
                **scored,roundtrip=rt,seal=seal)
            append(path,out);rows.append(out)
            clock('stage3_plant_checkpoint',completed=len(rows),wrong_pairs=out['wrong_pairs'],countable=out['countable'])
    result=rates(rows)
    ll=[]
    for law,lang in itertools.product(LAWS_USED,('en','fi')):
        rr=[r for r in rows if (r['law'],r['language'])==(law,lang)]
        k=sum(r['countable'] and r['zero_wrong'] for r in rr)
        ll.append(dict(law=law,language=lang,plants=len(rr),zero_wrong=k,share=k/len(rr),working_CP95=cp(k,len(rr))))
    passed=result['zero_wrong']>=114 and all(a['zero_wrong']>=18 for a in ll)
    dump('STAGE3',dict(passed=passed,rule=frozen['rule'],rates=result,law_language=ll,
        frozen_rule=pin(R/'FROZEN_RULE.json'),fresh_rows=pin(path),fresh_seals=pin(G/'fresh_seals.jsonl'),
        all_outputs_sealed_before_scoring=True,readable_eye_text=False,no_eye_key_fit=True,
        unresolved_count=120-result['countable'],enumeration_caps=sum(r['seal']['pipeline'].get('enumeration_capped',False) for r in rows)))
    clock('stage3_checkpoint',passed=passed,zero_wrong=result['zero_wrong'],plants=120)

def stage4():
    clock('stage4_before');stage2=read(R/'STAGE2.json');stage3=read(R/'STAGE3.json') if (R/'STAGE3.json').exists() else None
    assert not stage2['passed'] or stage3 is not None,'FRESH_TEST_REQUIRED'
    chosen=stage2['selected'] or stage2['diagnostic'];rule=chosen['rule'];groups=trim(eye_row(),rule)
    passed=stage3 is not None and stage3['passed'];s=summary(groups)
    handoff=dict(version='tietrim1311-v1',coordinates='zero-based body clocks, published marker removed',
        lengths=L,body_order=NAMES,classes=groups,tie_set=edges_of(groups),**s,
        independent_copy_ties=s['independent_ties']-126,background_rank=126,opening_rank=109,
        status='FRESH_PASS_CONDITIONAL_HARD_TIES' if passed else 'RETRACTABLE_PREFERENCES_ONLY',
        rule=rule,frozen_eligible_rule=stage2['selected'] is not None,
        selection='Maximum Eye independent ties among>=58/60 dev and>=30 independent copy ties.' if stage2['passed'] else
            'No qualifying rule. Diagnostic preference set maximizes dev zero-wrong count among rules with>=30 Eye copy ties, then Eye tie count; frozen after dev, never validated fresh.',
        dev_zero_wrong=chosen['dev'],fresh_zero_wrong=stage3['rates'] if stage3 else None,
        fresh_not_run_reason=None if stage3 else stage2['stage3'],causes_table=read(R/'CAUSES.json')['pair_weighted'],
        eye_check=check_core(eye(),groups),recovery_gate_credit=0,no_eye_key_fit=True,no_readable_eye_text=True,
        solver_instruction='Lanes1-2: use SAFE_TIES as conditional hard ties for the requested frozen comparison; an actual fitted Eye recovery run still requires the standing owner gate.' if passed else
            'Lanes1-2: use SAFE_TIES only as retractable preferences with measured dev/fresh incidence; do not impose copy ties as exact hard constraints. The1310 core is also contaminated. Retain the committed openings/background as their separate conditional source contract.',
        warning='SAFE_TIES is the requested artifact filename, not a mathematical authentication of Eye plaintext. Finite synthetic rates are conditional on the1279 books/source and these three puzzle laws. No key or named letter is supplied.',
        provenance=dict(stage0=pin(R/'STAGE0.json'),stage1=pin(R/'STAGE1.json'),stage2=pin(R/'STAGE2.json'),
            stage3=pin(R/'STAGE3.json') if stage3 else None))
    dump('SAFE_TIES',handoff)
    # Independent scoring/partition checks do not use the trim implementation.
    assert s['independent_ties']==sum(len(g)-1 for g in groups)
    assert all(len({eye_row()['core_labels'][OFF[b]+t] for b,t in g})==1 for g in groups)
    dev=loadlines(G/'trim_dev.jsonl');selected=[r for r in dev if r['rule']==rule['name']]
    assert rates(selected)==chosen['dev']
    checks=[]
    for r in loadlines(G/'dev.jsonl'):
        if r.get('historical_unresolved'):continue
        # Graph reachability rather than Union provides an independent
        # check of the background and selected witness used by attribution.
        graph=graph_of(r['windows'],r['selected_edits']);seen=set();comps=[]
        for a in range(sum(L)):
            if a in seen:continue
            reachable=set(rooted_paths(graph,a));seen|=reachable;comps.append(sorted(reachable))
        gp=[[list(CELLS[a]) for a in c] for c in comps]
        assert summary(gp)=={k:r['baseline_rules']['a_selected'][k] for k in summary(gp)}
        checks.append(r['case'])
    dump('VERIFICATION',dict(passed=True,source_replays=6,eye_repairs=940,eye_core_classes=724,
        dev_summary_replay=True,independent_selected_graph_checks=len(checks),eye_trim_subset_of1310_core=True,
        eye_chart_and_fork_checks=handoff['eye_check'],stage3_required_and_present=not stage2['passed'] or stage3 is not None,
        historic_pins_unchanged=all(pin(ROOT/p['path'])==p for p in read(R/'PINS.json')['inputs']),
        no_readable_eye_text=True,no_eye_key_fit=True))
    clock('stage4_checkpoint',status=handoff['status'],eye_classes=len(groups),eye_copy_ties=s['independent_ties']-126)
    bulk=[pin(p) for p in sorted(G.iterdir()) if p.is_file() and p.name!='.gitignore']
    dump('BULK_MANIFEST',dict(files=bulk,regenerate=[
        '/Users/vycdev/eyeloop/venv/bin/python scripts/ce1312_run.py stage0',
        '/Users/vycdev/eyeloop/venv/bin/python scripts/ce1312_run.py stage1',
        '/Users/vycdev/eyeloop/venv/bin/python scripts/ce1312_run.py stage2',
        'Run stage3 only if STAGE2.passed; then run stage4. Existing cohorts must be preserved; use a fresh task-local generated directory for regeneration.'],
        dependencies='Python3.12, scipy, python-sat, Apple clang++; one worker, all numerical thread limits1; no installation.'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['stage0','stage1','stage2','stage3','stage4'])
    args=parser.parse_args()
    try:
        globals()[args.stage]()
    except Exception as e:
        dump('FAILURE',dict(stage=args.stage,error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
        raise
