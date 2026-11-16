"""Staged LAWPLACE2 return-count audit; no puzzle key search or text decoding."""
from lp1331_common import *
import argparse

def stage0():
    clock('stage0_before')
    assert not (R/'STAGE0.json').exists(), 'NO_RETRY'
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),awake_limit_seconds=7200,
        workers=1,python=sys.executable,charged_awake='UTC elapsed; nonsleeping Mac',
        owned=['scripts/lp1331_*','generated/lp1331','results/lawplace2_1331_20261116',
               'notes/LAWPLACE2_20261116.md','notes/pending/step1331_IDEAS_ROWS.md',
               'notes/EYE_FACTS.md fact65 and solver constraint'],
        inputs='Exact1329 protocol/code/seals/packets/source paths, eight1264/1279 books; fresh public books reserved before plants; Eye ciphertext only after Stage2 pass',
        excluded='Private fixture, historical Eye answers, other jobs/clones/processes; tctime_1298_resume; cr1327; em1330; shared ledger/map',
        thread_limits={k:v for k,v in os.environ.items() if k in OLD['THREAD_VARS']}))
    protocol = OLD['verify']()
    assert pin(OLD_R/'PROTOCOL.json')['sha256']=='01b47a98db34c26590a86eebb8739aa2f326523ed4f3232d739fee248dd48860'
    # Reuse the unchanged complete audit, redirecting only its output and clocks.
    ns = OLD.copy()
    ns.update(dump=lambda name,obj:dump('REPLAY1329_'+name,obj),clock=clock)
    OLD['defs'](ROOT/'scripts/lp1329_audit.py',{'run'},ns)
    ns['run']()
    controls = []
    for lang in LANGS:
        for i in range(2):
            seed = seed_for(0,lang,'L1249',i)
            _,body = OLD['corpora']('dev')[lang][i]
            pt,_ = OLD['source'](body,seed,'T')
            q = random.Random(seed).sample(range(83),83)
            U = [[(x+1)%83 for x in range(83)] for _ in range(27)]
            rs = [3*j for j in range(27)]
            ct = OLD['encode'](pt,q,U,rs)
            assert OLD['physical'](pt,q,U,rs)==ct
            assert OLD['roundtrip'](ct,q,U,rs)==pt
            v = statistic(ct)
            assert v['F']==0
            labels = random.Random(seed+1).sample(range(83),83)
            assert statistic([[labels[x] for x in row] for row in ct])==v
            controls.append(dict(language=lang,index=i,seed=seed,**{s:v[s] for s in STATS}))
    dump('STAGE0',dict(status='PASS',protocol=pin(OLD_R/'PROTOCOL.json'),
        unchanged_code=[pin(ROOT/'scripts'/f'lp1329_{s}.py') for s in ('common','run','audit')],
        calibration_vectors_replayed=3600,pilot_grades_replayed=120,
        pure_plus1_3j=controls,glyph_invariance_all_four_counts=True,
        raw_eye_reads=0,old_bulk_read_only=True))
    clock('stage0_checkpoint',status='PASS')

def diagnose():
    clock('stage1_before')
    assert read(R/'STAGE0.json')['status']=='PASS'
    assert not (R/'DIAGNOSIS.json').exists(), 'NO_RETRY'
    old = OLD['verify']()
    pilot = read(OLD_R/'STAGE1.json')['rows']
    misses = []
    for r in pilot:
        if not r['accepted'][r['law']]['compatible']:
            misses.append(dict(law=r['law'],language=r['language'],index=r['index'],book=r['book'],
                counts={s:r[s] for s in STATS},
                outside={lang:outside(r,old['intervals'][r['law']][lang]) for lang in LANGS}))
    assert len(misses)==9
    rows = calibration_rows()
    books = sorted({r['book'] for r in rows})
    assert len(books)==4
    folds = []
    for book in books:
        train = [r for r in rows if r['book']!=book]
        iv = intervals(train)
        for law in LAWS:
            test = [r for r in rows if r['book']==book and r['law']==law]
            lang = test[0]['language']
            own = sum(accept(r,iv,law)['by_language'][lang] for r in test)
            union = sum(accept(r,iv,law)['compatible'] for r in test)
            marginal = {s:sum(iv[law][lang][s][0]<=r[s]<=iv[law][lang][s][1] for r in test) for s in STATS}
            folds.append(dict(book=book,law=law,language=lang,total=len(test),
                own_language_accepted=own,union_accepted=union,marginal_accepted=marginal,
                intervals=iv[law][lang]))
    spreads = []
    for law in LAWS:
        for lang in LANGS:
            group = [r for r in rows if r['law']==law and r['language']==lang]
            bs = sorted({r['book'] for r in group})
            for s in STATS:
                medians = {b:float(np.median([r[s] for r in group if r['book']==b])) for b in bs}
                iqrs = {b:float(np.diff(np.quantile([r[s] for r in group if r['book']==b],[.25,.75]))[0]) for b in bs}
                delta = max(medians.values())-min(medians.values())
                den = float(np.mean(list(iqrs.values())))
                spreads.append(dict(law=law,language=lang,statistic=s,medians=medians,
                    within_book_IQR=iqrs,median_range=delta,mean_within_IQR=den,
                    median_range_over_mean_IQR=delta/den if den else None))
    pilot_margins = {s:sum(bool(outside(r,old['intervals'][r['law']][r['language']]).get(s)) for r in pilot) for s in STATS}
    dump('DIAGNOSIS',dict(utc=utc(),packets=3600,misses=misses,leave_one_book_out=folds,
        lobo_definition='Four development books total, two/language. Hold one out; fit the three remaining books as separate EN/FI rectangles; evaluate held-out book by own-language and EN/FI union. Two folds/language/law,150 test packets each. No nonexistent three-same-language-book claim.',
        spreads=spreads,pilot_own_language_marginal_misses=pilot_margins,
        no_new_packets=True,raw_eye_reads=0))
    clock('stage1_checkpoint',misses=len(misses),lobo_folds=len(folds))

def plan():
    clock('stage2_rule_freeze_before')
    assert not (R/'RULE.json').exists(), 'NO_REFREEZE'
    assert read(R/'SOURCES.json')['alias_pass']
    diagnosis = read(R/'DIAGNOSIS.json')
    dump('RULE',dict(frozen_utc=utc(),diagnosis=pin(R/'DIAGNOSIS.json'),
        diagnosis_two_lines=[
            'Book medians are usually stable (median shift/within-book IQR0.0923; maximum1.0, discrete G2). The nine misses are fiveG2, twoF, twoR; they do not establish a systematic book shift.',
            'Four central99% marginals do not promise99% joint coverage; finite300-packet tail estimates and a three-miss cluster on one new English book remain plausible. Use a single balanced eight-book central99.5% calibration fix.'],
        fix='Balanced eight-book calibration with central99.5% marginal intervals; no extra padding or post-pilot changes.',
        calibration='150 new packets/book/law/language; four spent books per language (1264 plus1279),600/law/language,7200 total. Fixed linear quantiles .0025/.9975; inclusive endpoints.',
        rule='All four counts inside one language rectangle; EN/FI union for law compatibility. Do not mix languages across statistics.',
        source='Unchanged1329/1279 repaired-S3/T(q=.75), original1027 lengths/openings; only book routing changes.',
        laws=list(LAWS),statistics=list(STATS),fresh_books=pin(R/'SOURCES.json'),
        pilot='10/law/language, alternating the two unused alias-checked books/language;120 total; no redraw or retuning.',
        coverage='Own-law EN/FI-union acceptance >=9/10 in every law/language.',
        separation='C0nd accepted by L1249 <=1/10 per language AND L1249 accepted by GEN-N <=3/10 per language. Every gate mandatory; no dropped comparisons.',
        seeds='1331000000000+phase*1e9+language_index*1e8+law_index*1e6+index; phase1calibration,2pilot; reader+17e12,key+19e12. Calibration book=index%4; pilot book=index%2.',
        eye='Only after ALL Stage2 gates pass: one raw nine-message read, count F/G2/G3/R once, fit nothing. F138 and all-nine geometry already exposed; no held-out Eye claim.',
        percentile='Empirical midrank100*(#less+.5*#equal)/600 per law/language; sample extrema do not establish zero population probability.',
        verdict='A: any L1249/W4/W8 accepts; B: only GEN-N/GEN-W4/C0nd accept; C: none accepts. A through W8 alone is weak because W8 overlaps random-reader laws (1329 GEN-N accepted5/10 each language).',
        stop='If the fresh gate fails, zero Eye reads, fact65 closes the return-count line.',
        preplan_pins=[pin(ROOT/'scripts'/p) for p in ('lp1331_common.py','lp1331_run.py','lp1331_sources.py')],
        no_new_packets_before_rule=True))
    dump('RULE_SEAL',dict(utc=utc(),rule=pin(R/'RULE.json')))
    clock('stage2_rule_freeze_checkpoint',rule_sha256=pin(R/'RULE.json')['sha256'])

def calibration():
    clock('stage2_calibration_before')
    assert pin(R/'RULE.json')==read(R/'RULE_SEAL.json')['rule']
    rule = read(R/'RULE.json')
    for q in rule['preplan_pins']:
        assert pin(ROOT/q['path'])==q
    assert not (R/'CALIBRATION.json').exists(), 'NO_CALIBRATION_RETRY'
    books = read(R/'SOURCES.json')['spent_books']
    assert all(sum(b['language']==lang for b in books)==4 for lang in LANGS)
    rows = []
    for law in LAWS:
        for lang in LANGS:
            batch = []
            for i in range(600):
                p = plant(lang,law,seed_for(1,lang,law,i),i,books)
                path = G/'packets'/f'cal_{lang}_{law}_{i}.json'
                assert not path.exists(), 'NO_PACKET_OVERWRITE'
                write(path,p)
                batch.append(dict(index=i,language=lang,law=law,seed=p['seed'],book=p['book'],**statistic(p['ciphertext'])))
                if i%150==149:
                    clock('calibration_progress',law=law,language=lang,packets=i+1)
            write(G/'metrics'/f'cal_{lang}_{law}.json',batch)
            assert sorted(__import__('collections').Counter(r['book'] for r in batch).values())==[150]*4
            rows.extend(batch)
    iv = intervals(rows,(.0025,.9975))
    dump('CALIBRATION',dict(utc=utc(),packets=7200,intervals=iv,
        per_law_language=600,per_book_law_language=150,
        metrics=[pin(G/'metrics'/f'cal_{lang}_{law}.json') for law in LAWS for lang in LANGS]))
    pins = [pin(ROOT/p) for p in OLD['PIN_PATHS']]
    pins.extend(pin(ROOT/'scripts'/p) for p in ('lp1329_audit.py','lp1331_common.py','lp1331_run.py','lp1331_sources.py'))
    pins.extend(pin(ROOT/b['body']['path']) for b in books+read(R/'SOURCES.json')['books'])
    pins.extend(pin(R/(p+'.json')) for p in ('RULE','RULE_SEAL','SOURCES','CALIBRATION'))
    pins.extend(read(R/'CALIBRATION.json')['metrics'])
    dump('PROTOCOL',dict(frozen_utc=utc(),rule=rule,intervals=iv,pins=pins,
        pilot_packets_generated=0,raw_eye_reads=0))
    dump('PROTOCOL_SEAL',dict(utc=utc(),protocol=pin(R/'PROTOCOL.json')))
    clock('stage2_calibration_checkpoint',packets=7200,protocol_sha256=pin(R/'PROTOCOL.json')['sha256'])

def pilot():
    clock('stage2_pilot_before')
    p = verify()
    assert not (R/'STAGE2.json').exists(), 'NO_PILOT_RETRY'
    rows = []
    books = read(R/'SOURCES.json')['books']
    for law in LAWS:
        for lang in LANGS:
            for i in range(10):
                packet = plant(lang,law,seed_for(2,lang,law,i),i,books)
                path = G/'packets'/f'pilot_{lang}_{law}_{i}.json'
                assert not path.exists(), 'NO_PACKET_OVERWRITE'
                write(path,packet)
                v = statistic(packet['ciphertext'])
                rows.append(dict(language=lang,law=law,index=i,seed=packet['seed'],book=packet['book'],
                    **v,accepted={law2:accept(v,p['intervals'],law2) for law2 in LAWS}))
            clock('pilot_progress',law=law,language=lang,packets=10)
    write(G/'metrics/pilot.json',rows)
    confusion = {lang:{law:{target:sum(r['accepted'][target]['compatible'] for r in rows
        if r['language']==lang and r['law']==law) for target in LAWS} for law in LAWS} for lang in LANGS}
    coverage = [dict(law=law,language=lang,accepted=confusion[lang][law][law],total=10)
                for law in LAWS for lang in LANGS]
    separation = [dict(generated=g,accepted_by=t,limit=limit,
        counts={lang:confusion[lang][g][t] for lang in LANGS},
        passed=all(confusion[lang][g][t]<=limit for lang in LANGS))
        for g,t,limit in (('C0nd','L1249',1),('L1249','GEN-N',3))]
    passed = all(r['accepted']>=9 for r in coverage) and all(r['passed'] for r in separation)
    dump('STAGE2',dict(utc=utc(),status='PASS' if passed else 'FAIL_CLOSE_RETURN_COUNT_LINE',
        gate_pass=passed,coverage=coverage,separation=separation,confusion=confusion,
        rows=rows,metrics=pin(G/'metrics/pilot.json'),raw_eye_reads=0,
        rule_unchanged=True,confusion_definition='Rows generated, columns accepted; EN/FI union; each language cell out of10; multi-label.'))
    if not passed:
        dump('STAGE3_SKIP',dict(utc=utc(),reason='Fresh mandatory coverage/separation gate failed. Return-count line closed.',raw_eye_reads=0,verdict=None))
    clock('stage2_pilot_checkpoint',gate_pass=passed,coverage=[r['accepted'] for r in coverage],separation=separation)

def eye():
    clock('stage3_before')
    p = verify()
    s2 = read(R/'STAGE2.json')
    if not s2['gate_pass']:
        assert read(R/'STAGE3_SKIP.json')['raw_eye_reads']==0
        clock('stage3_skip_checkpoint',raw_eye_reads=0)
        return
    assert not (R/'EYE_ACCESS.json').exists(), 'ONE_EYE_COMPUTATION'
    dump('EYE_ACCESS',dict(utc=utc(),protocol=pin(R/'PROTOCOL.json'),
        scope='One raw nine-body ciphertext read, four counts once; no key or text fitting.',
        prior_exposure='F138, all-nine lengths/openings/repeat geometry; no held-out claim.'))
    x = read(ROOT/'data/derived/messages.json')['messages']
    ct = [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==OLD['L']
    v = statistic(ct)
    assert v['F']==138
    placements = []
    for law in LAWS:
        grade = accept(v,p['intervals'],law)
        langrows = {}
        for lang in LANGS:
            cal = read(G/'metrics'/f'cal_{lang}_{law}.json')
            langrows[lang] = {}
            for s in STATS:
                less = sum(r[s]<v[s] for r in cal)
                equal = sum(r[s]==v[s] for r in cal)
                lo,hi = p['intervals'][law][lang][s]
                langrows[lang][s] = dict(value=v[s],less=less,equal=equal,total=600,
                    percentile=100*(less+.5*equal)/600,interval=[lo,hi],inside=lo<=v[s]<=hi)
        placements.append(dict(law=law,**grade,placements=langrows))
    accepted = [r['law'] for r in placements if r['compatible']]
    verdict = 'A' if any(law in accepted for law in LAWS[:3]) else 'B' if accepted else 'C'
    dump('EYE',dict(utc=utc(),values=v,placements=placements,accepted_laws=accepted,
        verdict=verdict,raw_eye_reads=1,count_computations=1,no_fit=True,no_decode=True,
        scope='Conditional finite source/key-prior compatibility only. W8-only A is weak due to random-reader overlap; no hard family cut or recovery permission.'))
    clock('stage3_checkpoint',verdict=verdict,counts={s:v[s] for s in STATS},accepted=accepted,raw_eye_reads=1)

def audit():
    clock('audit1331_before')
    p = verify()
    s2 = read(R/'STAGE2.json')
    allrows,manifest = [],[]
    independent = 0
    for law in LAWS:
        for lang in LANGS:
            rows = read(G/'metrics'/f'cal_{lang}_{law}.json')
            assert len(rows)==600
            allrows.extend(rows)
            for tag,rr in (('cal',rows),('pilot',[r for r in s2['rows'] if r['law']==law and r['language']==lang])):
                for r in rr:
                    path = G/'packets'/f'{tag}_{lang}_{law}_{r["index"]}.json'
                    packet = read(path)
                    v = statistic(packet['ciphertext'])
                    assert all(r[k]==val for k,val in v.items())
                    assert packet['seed']==r['seed'] and packet['book']==r['book']
                    manifest.append(pin(path))
                    if tag=='pilot':
                        assert r['accepted']=={target:accept(v,p['intervals'],target) for target in LAWS}
                    if r['index']==0:
                        iv = OLD['independent'](packet['ciphertext'])
                        assert all(v[k]==val for k,val in iv.items())
                        assert OLD['physical'](packet['plaintext'],packet['q'],packet['U'],packet['readers'])==packet['ciphertext']
                        assert OLD['roundtrip'](packet['ciphertext'],packet['q'],packet['U'],packet['readers'])==packet['plaintext']
                        labels = random.Random(packet['seed']+1).sample(range(83),83)
                        assert statistic([[labels[x] for x in row] for row in packet['ciphertext']])==v
                        books = read(R/'SOURCES.json')['spent_books' if tag=='cal' else 'books']
                        regenerated = plant(lang,law,packet['seed'],r['index'],books)
                        assert regenerated==packet
                        independent += 1
            clock('audit1331_progress',law=law,language=lang,replayed=len(manifest))
    assert intervals(allrows,(.0025,.9975))==p['intervals']
    assert read(G/'metrics/pilot.json')==s2['rows']
    confusion = {lang:{law:{target:sum(r['accepted'][target]['compatible'] for r in s2['rows']
        if r['language']==lang and r['law']==law) for target in LAWS} for law in LAWS} for lang in LANGS}
    assert confusion==s2['confusion']
    assert all(r['accepted']==confusion[r['language']][r['law']][r['law']] for r in s2['coverage'])
    for sep in s2['separation']:
        counts = {lang:confusion[lang][sep['generated']][sep['accepted_by']] for lang in LANGS}
        assert counts==sep['counts']
        assert all(v<=sep['limit'] for v in counts.values())==sep['passed']
    assert s2['gate_pass']==(all(r['accepted']>=9 for r in s2['coverage']) and all(r['passed'] for r in s2['separation']))
    if s2['gate_pass']:
        e = read(R/'EYE.json')
        assert e['raw_eye_reads']==e['count_computations']==1 and e['no_fit'] and e['no_decode']
        accepted = []
        for item in e['placements']:
            grade = accept(e['values'],p['intervals'],item['law'])
            assert all(item[k]==v for k,v in grade.items())
            if grade['compatible']:
                accepted.append(item['law'])
            for lang in LANGS:
                cal = read(G/'metrics'/f'cal_{lang}_{item["law"]}.json')
                for stat in STATS:
                    q = item['placements'][lang][stat]
                    v = e['values'][stat]
                    assert q['less']==sum(r[stat]<v for r in cal)
                    assert q['equal']==sum(r[stat]==v for r in cal)
                    assert q['percentile']==100*(q['less']+.5*q['equal'])/600
        assert accepted==e['accepted_laws']
        assert e['verdict']==('A' if any(law in accepted for law in LAWS[:3]) else 'B' if accepted else 'C')
    else:
        assert not (R/'EYE_ACCESS.json').exists() and not (R/'EYE.json').exists()
        assert read(R/'STAGE3_SKIP.json')['raw_eye_reads']==0
    # Full bulk manifest stays ignored; compact receipt seals it and all metric files.
    manifest.extend(pin(f) for f in sorted((G/'metrics').glob('*.json')))
    manifest.extend(pin(f) for f in sorted((G/'books').iterdir()) if f.is_file())
    write(G/'BULK_MANIFEST.json',dict(files=manifest))
    dump('MANIFEST',dict(bulk_manifest=pin(G/'BULK_MANIFEST.json'),files=len(manifest),
        total_bytes=sum(q['bytes'] for q in manifest),
        metrics=[pin(f) for f in sorted((G/'metrics').glob('*.json'))],
        regeneration='Use Python3.12+numpy; python -B scripts/lp1331_run.py stage0, diagnose; python -B scripts/lp1331_sources.py; python -B scripts/lp1331_run.py plan, calibration, pilot, eye, audit (one stage argument per invocation). New receipts and packets forbid overwrite; regenerate in a clean task output directory. Exact seeds/source URLs/body hashes in RULE/SOURCES. Archived1329 bulk required for replay.',
        dependencies=dict(python=sys.version,numpy=np.__version__)))
    dump('AUDIT',dict(status='PASS',synthetic_vectors_replayed=7320,independent_physical_history_glyph_seed_packets=independent,
        physical_characters=independent*sum(OLD['L']),all_intervals_and_grades_replayed=True,
        protocol_and_source_pins_unchanged=True,eye_reads_by_audit=0,
        owner_recovery_gate_credit=0,readable_eye_text=False))
    clock('audit1331_checkpoint',status='PASS',synthetic_vectors=7320)

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage',choices=('stage0','diagnose','plan','calibration','pilot','eye','audit'))
    args = p.parse_args()
    globals()[args.stage]()
