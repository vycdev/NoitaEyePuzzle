"""Frozen correctness, power, one ciphertext scan, and replay for READERSTEP."""
from rs1323_common import *

def stage0():
    clock('stage0_before',launch=True)
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),initial_free_bytes=127200000*1024,
        initial_free_GiB=127200000/1024**2,task_limit_seconds=LIMIT,workers=1,
        launch_floor_GiB=6,awake='UTC elapsed charged conservatively on nonsleeping Mac',
        owned=['scripts/rs1323_*','generated/rs1323/','results/readerstep_1323_20261111/',
               'notes/READERSTEP_20261111.md','notes/EYE_FACTS.md fact62 and solver line',
               'notes/pending/step1323_IDEAS_ROWS.md'],
        inputs=['scripts/ip1319_power.py pure statistic and four explicitly named synthetic packets',
                'results/idprior_1319_20261111/POWER.json archived known138 arithmetic only',
                'scripts/eg1279_{common,priors,generator}.py pure definitions',
                'scripts/ws1262_common.py and wd1259_model.py sampler comparison',
                'results/eyegeom_1279_20261110/{SOURCES,EYE_GEOMETRY}.json and four pinned book bodies',
                'notes/EYE_FACTS.md and cited committed reports/contracts; IDEAS/map duplicate check',
                'data/derived/messages.json ONLY after frozen Stage1 passes'],
        preservation='No private fixture, broad scratch/raw/truth search, historical Eye answers, key fitting, decoding, other processes, clone writes or shared ledgers/maps.'))
    old=dict(lcp=lcp,GAPS=list(range(4,41,3)))
    defs(ROOT/'scripts/ip1319_power.py',{'statistic'},old)
    historical=read(ROOT/'results/idprior_1319_20261111/POWER.json')
    archived=historical['eye']
    # Stages0-1 are synthetic-only. Reproduce the ALREADY PUBLISHED Eye138 by
    # summing its committed per-gap receipt, never opening Eye ciphertext here.
    assert sum(archived['by_gap'].values())==archived['forbidden_returns']==138
    restored=[]
    for lang,i,k in [('en',0,1),('fi',0,1),('en',1,9),('fi',1,9)]:
        p=G.parent/'ip1319/outputs'/f'power_{lang}_{i}_{k}.json'
        obj=read(p);ct=obj['ciphertext'];a=old['statistic'](ct);b=statistic(ct)
        expected=next(r for r in historical['records']
                      if r['language']==lang and r['pair']==i and r['identities']==k)
        assert a['forbidden_returns']==expected['forbidden_returns']
        assert sum(b['counts'][d-2] for d in old['GAPS'])==a['forbidden_returns']
        restored.append(dict(packet=pin(p),forbidden_returns=a['forbidden_returns']))
    checks=[];independent_checks=[];pure_chars=0
    for li,lang in enumerate(('en','fi')):
        for s in (3,2):
            for i in range(2):
                seed=1323000000000+li*1000000+s*10000+i
                book,corpus=corpora()[lang][i];pt,prov=source(corpus,seed,'T')
                rs,sign=layout(s);q=random.Random(seed).sample(range(N),N)
                U=[[(r+1)%N for r in range(N)] for _ in range(A)]
                ct=encode(pt,q,U,rs)
                assert physical(pt,q,U,rs)==ct and roundtrip(ct,q,U,rs)==pt
                v=statistic(ct);assert v['forbidden_returns'][s-1]==0
                labels=random.Random(seed+1).sample(range(N),N)
                relabelled=[[labels[g] for g in row] for row in ct]
                assert statistic(relabelled)==v
                path=G/'packets'/f'pure_{lang}_{s}_{i}.json'
                write(path,dict(ciphertext=ct,plaintext=pt,q=q,U=U,readers=rs,
                               seed=seed,spacing=s,book=book,source=prov))
                checks.append(dict(language=lang,spacing=s,index=i,forbidden_returns=0,
                                   glyph_relabelling_invariant=True,packet=pin(path)))
                pure_chars+=sum(L)
                if i==0:
                    v2=independent(ct)
                    for key in ('counts','opportunities','forbidden_returns','expected','sd','z'):
                        assert v[key]==v2[key],key
                    independent_checks.append(dict(language=lang,spacing=s,exact=True))
    # Check exact unchanged samplers at spacing3 against the historical functions.
    legacy=dict(random=random,collections=collections,N=N,A=A,READERS=[3*a for a in range(A)])
    defs(ROOT/'scripts/eg1279_priors.py',
         {'readers','banks','defect','endpoint','legal','pulls','uniform_key',
          'wide_local','wide_legal','wide_key','key','encode','physical'},legacy)
    legacy['inverse']=inverse
    exact=[];physical_chars=0
    for i,law in enumerate(('L1249','W4','W8','C0nd')):
        p=plant('en',law,1323010000000+i,i,s=3)
        q,U,meta=legacy['key'](law,p['key_seed'])
        assert (q,U,meta)==(p['q'],p['U'],p['key_metadata'])
        assert legacy['encode'](p['plaintext'],q,U)==p['ciphertext']
        assert legacy['physical'](p['plaintext'],q,U)==p['ciphertext']
        assert physical(p['plaintext'],q,U,p['readers'])==p['ciphertext']
        write(G/'packets'/f'sampler_{law}.json',p)
        exact.append(dict(law=law,exact_sampler_and_encoder=True));physical_chars+=sum(L)
    # Exhaustive elementary bank-difference/advance equivalence, all82 advances.
    for s in range(1,42):
        rs,sign=layout(s);diff={(a-b)%N for a in rs for b in rs}
        assert diff=={s*d%N for d in range(-26,27)}
        assert len(diff)==53 and len(set(range(1,N))-diff)==30
    for c in range(1,N):
        inv=pow(c,-1,N)
        for s in range(1,42):
            effective=s*inv%N;rep=min(effective,N-effective)
            assert {(s*d*inv)%N for d in range(-26,27)}=={rep*d%N for d in range(-26,27)}
    dump('STAGE0',dict(status='PASS',archived_eye138_arithmetic=138,
        historical_eye_replay_scope='Committed by-gap receipt arithmetic; no raw Eye read in Stages0-1. Fresh raw138 replay is deferred to authorized Stage2.',
        restored_counter_packets=restored,pure_controls=checks,pure_characters=pure_chars,
        independent_packets=independent_checks,exact_legacy_samplers=exact,
        sampler_physical_characters=physical_chars,all41_difference_sets=True,
        all82_constant_advances=True,all_glyph_relabellings=True,no_raw_eye_read=True))
    clock('stage0_checkpoint',status='PASS')

def freeze():
    clock('stage1_freeze_before',launch=True);assert read(R/'STAGE0.json')['status']=='PASS'
    assert not (R/'PROTOCOL.json').exists(),'ALREADY_FROZEN'
    paths=['scripts/rs1323_common.py','scripts/rs1323_run.py','scripts/rs1323_child.py',
           'scripts/ip1319_power.py','scripts/eg1279_generator.py','scripts/eg1279_common.py',
           'scripts/eg1279_priors.py','scripts/ws1262_common.py','scripts/wd1259_model.py',
           'results/eyegeom_1279_20261110/EYE_GEOMETRY.json',
           'results/eyegeom_1279_20261110/SOURCES.json']
    bodies=[b['body'] for b in read(ROOT/paths[-1])['books']]
    dump('PROTOCOL',dict(frozen_utc=utc(),before_generation_and_any_new_eye_statistic=True,
        statistic='For each gap2..82 count all within-body equal-glyph pairs, counting a shared reset history through the later endpoint once using1319 LCP cuts. For each s=1..41, F_s is the complement of +/-s*d,d=0..26, mod83; exactly30 nonzero forbidden residues, restricted to measured gaps.',
        formula='M=sum opportunities, R=sum returns, m_s=forbidden opportunities. Expected=R*m_s/M; sd=sqrt(R*(m_s/M)*(1-m_s/M)*(M-R)/(M-1)); z=(expected-observed)/sd. Zero sd -> z0. Empirical maxT handles dependent pairs; no normal tails.',
        source='Unchanged1279 tree_source/source T,q=.75; Eye lengths/openings, full-copy projection then the selected two S3 edits; two exact pinned books/language, alternating by packet index.',
        arms=['L1249','W4','W8','C0nd','GENERIC'],packets_per_arm_language=10,
        spacing='Independent uniform integer s1..41 per evenly spaced packet. Reader sites sign*s*j mod83. Choose sign+ unless it would put82 in the bank, then sign-. Reflection plus translation preserves the unlabeled layout and F_s; this allows mandatory row0 identity under the universal no-double prior. No spacing is rejected.',
        generic='27 random distinct ordered readers, rejection only if r0-1 belongs to the bank, as required by the mandatory identity row0 and no-double prior. Same exact L1249 endpoint sampler.',
        moves='Exact unchanged1279/1262 Stirling-uniform L1249 defect0/2 even endpoints (one identity in every realized packet), exact W4/W8 support samplers with row0 identity, C0nd free independent legal moves including row0. Only reader-bank argument changes; universal no-double row rejection retained.',
        calibration=dict(C0nd=500,GENERIC=500,per_language=True,
                         maxT='Maximum of41 z_s; upper plus-one tail(1+#calmax>=query)/(501), ties extreme. Separate EN/FI banks; Eye conservative p=max(language p). Generic calibration reported separately.'),
        power='L1249 unique argmax equals true s AND maxT-C0nd corrected p<.01 in>=8/10 EACH language. Both C0nd and GENERIC pilot nulls must flag<=1/10 EACH language against C0nd. Generic-calibrated rates also reported, not used to rescue a failed gate.',
        W4_W8='Report both any-spacing detection and correct-spacing detection; descriptive power curve, not extra gates.',
        after_power='If gate fails, Stage2 forbidden; write fact62 unpowered. If gate passes, BEFORE Eye scan generate100 independent L1249 references at EACH s per language; use central90% linear-quantile ranges for F_s counts and C0nd500 at that s.',
        eye='One read of data/derived/messages.json, header-removed existing order; one41-spacing primary scan. A if conservative C0nd-corrected p<.01; else B. Report generic-calibrated p, top3s, central90% count placements; no key fitting or decoding.',
        sensitivity='Descriptive only: gaps2..40 with same formula; S3-dedup via1263 whole-interval maps on actual-return vertices (all18 candidate windows plus openings); no inferential p. Do not authenticate S3 copies.',
        seeds='1323000000000+phase*10^9+language_index*10^8+law_index*10^6+index. phase1cal,2pilot,3fixed-spacing-reference. Reference index=s*1000+i. Reader rng adds17e12; key seed adds19e12. Stage0 uses separate1323000/1323010 ranges.',
        seeds_note='Calibration GENERIC and C0nd use law indices4 and3; no overlap with pilots. References law index0. Supplied-key synthetic checks are not owner recovery-gate credit.',
        source_pins=bodies,code_pins=[pin(ROOT/p) for p in paths],
        prior_eye_knowledge='Published count138 at gaps4,7,...,40; fact51 fixed3j/+1 weakness with omnibus mod7 driver; all previous Eye selections are exposed. This is a new max41 gap contrast, not a held-out message test.',
        constraints='No hard family exclusion, reader names, plaintext or owner-gate permission from a source/key-prior mismatch; no Tier2 promotion. All writes task-local; one worker; all numerical threads1.'))
    clock('stage1_frozen_checkpoint')

def verify_freeze():
    p=read(R/'PROTOCOL.json')
    for row in p['code_pins']+p['source_pins']:assert pin(ROOT/row['path'])==row
    return p

def seed_for(phase,li,law,index):
    return 1323000000000+phase*10**9+li*10**8+['L1249','W4','W8','C0nd','GENERIC'].index(law)*10**6+index

def batch(phase,lang,li,law,n,s=None,reference=False):
    rows=[]
    tag=f'{phase}_{lang}_{law}'+(f'_s{s}' if s else '')
    for i in range(n):
        index=s*1000+i if reference else i
        seed=seed_for(phase,li,law,index);p=plant(lang,law,seed,i,s=s)
        v=statistic(p['ciphertext'])
        row=dict(index=i,language=lang,law=law,seed=seed,spacing=p['spacing'],
                 orientation=p['orientation'],book=p['book'],reader_attempts=p['reader_attempts'],**v)
        rows.append(row);write(G/'packets'/f'{tag}_{i}.json',p)
        if i%50==49:clock('batch_progress',phase=phase,language=lang,law=law,spacing=s,completed=i+1)
    write(G/'metrics'/f'{tag}.json',rows)
    return rows

def classify(rows,cal):
    out=[]
    for r in rows:
        z=np.array(r['z']);top=r['top_spacing'];true=r['spacing']
        ps={law:pvalue([x['max_z'] for x in bank],r['max_z']) for law,bank in cal.items()}
        detected=ps['C0nd']<.01
        unique=int(np.count_nonzero(z==r['max_z']))==1
        out.append(dict(index=r['index'],spacing=true,top_spacing=top,max_z=r['max_z'],
                        corrected_p=ps,detected=detected,
                        correct_spacing=bool(unique and top==true),
                        identified=bool(detected and unique and top==true)))
    return dict(total=len(rows),detected=sum(x['detected'] for x in out),
                correct_spacing=sum(x['correct_spacing'] for x in out),
                identified=sum(x['identified'] for x in out),
                generic_cal_detected=sum(x['corrected_p']['GENERIC']<.01 for x in out),rows=out)

def stage1():
    clock('stage1_before',launch=True);verify_freeze();summary=[];banks={}
    for li,lang in enumerate(('en','fi')):
        banks[lang]={}
        for law in ('C0nd','GENERIC'):
            banks[lang][law]=batch(1,lang,li,law,500)
            clock('calibration_checkpoint',language=lang,law=law,packets=500)
        for law in ('L1249','W4','W8','C0nd','GENERIC'):
            rows=batch(2,lang,li,law,10);graded=classify(rows,banks[lang])
            summary.append(dict(language=lang,law=law,**graded))
            dump('PILOT_PROGRESS',dict(arms=summary))
            clock('pilot_arm_checkpoint',language=lang,law=law,
                  detected=graded['detected'],identified=graded['identified'])
    powered=all(x['identified']>=8 for x in summary if x['law']=='L1249') and all(
        x['detected']<=1 for x in summary if x['law'] in ('C0nd','GENERIC'))
    refs=[]
    if powered:
        for li,lang in enumerate(('en','fi')):
            for s in range(1,42):
                rr=batch(3,lang,li,'L1249',100,s=s,reference=True)
                vals=[r['forbidden_returns'][s-1] for r in rr]
                refs.append(dict(language=lang,spacing=s,total=100,
                                 central90=np.quantile(vals,[.05,.95]).tolist(),
                                 median=float(np.median(vals)),minimum=min(vals),maximum=max(vals)))
                if s%5==0:clock('reference_checkpoint',language=lang,through_spacing=s)
    cal_summary=[]
    for lang,bb in banks.items():
        for law,rows in bb.items():
            vals=[r['max_z'] for r in rows]
            cal_summary.append(dict(language=lang,law=law,total=len(vals),
                                    maxT_quantiles=np.quantile(vals,[.5,.9,.95,.99,1]).tolist()))
    dump('STAGE1',dict(powered=powered,status='POWERED' if powered else 'UNPOWERED',
         arms=summary,calibration=cal_summary,references=refs,
         total_pilot_packets=100,total_calibration_packets=2000,
         total_fixed_spacing_references=8200 if powered else 0,
         no_raw_eye_read=True,no_key_fit=True,no_unknown_decode=True))
    clock('stage1_checkpoint',powered=powered)

def placement(values,observed):
    return dict(observed=observed,total=len(values),central90=np.quantile(values,[.05,.95]).tolist(),
                minimum=min(values),maximum=max(values),
                midrank=(sum(v<observed for v in values)+.5*sum(v==observed for v in values))/len(values),
                inside_central90=bool(np.quantile(values,.05)<=observed<=np.quantile(values,.95)))

def stage2():
    clock('stage2_before',launch=True);verify_freeze();pilot=read(R/'STAGE1.json')
    if not pilot['powered']:
        dump('STAGE2_SKIP',dict(status='UNPOWERED_STOP',utc=utc(),raw_eye_read=False,
                               corrected_p=None,top_spacings=None,
                               reason='Frozen L1249 identification/null power rule failed; no Eye gap scan, outcomeA/B or compatibility claim is permitted.'))
        clock('stage2_skip_checkpoint');return
    assert not (R/'EYE.json').exists(),'ONE_EYE_SCAN_ONLY'
    # The only raw public Eye read. No other function in this task opens it.
    x=read(ROOT/'data/derived/messages.json')['messages']
    ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==L
    v=statistic(ct);assert sum(v['counts'][k-2] for k in range(4,41,3))==138
    check=independent(ct)
    for k in ('counts','opportunities','z'):assert v[k]==check[k]
    top=sorted(range(1,42),key=lambda s:(-v['z'][s-1],s))[:3]
    p={};counts=[]
    for lang in ('en','fi'):
        p[lang]={}
        for law in ('C0nd','GENERIC'):
            rows=read(G/'metrics'/f'1_{lang}_{law}.json')
            p[lang][law]=pvalue([r['max_z'] for r in rows],v['max_z'])
        s=top[0];ref=read(G/'metrics'/f'3_{lang}_L1249_s{s}.json')
        c0=read(G/'metrics'/f'1_{lang}_C0nd.json')
        observed=v['forbidden_returns'][s-1]
        counts.append(dict(language=lang,spacing=s,
             L1249=placement([r['forbidden_returns'][s-1] for r in ref],observed),
             C0nd=placement([r['forbidden_returns'][s-1] for r in c0],observed)))
    conservative={law:max(p[lang][law] for lang in ('en','fi')) for law in ('C0nd','GENERIC')}
    outcome='A' if conservative['C0nd']<.01 else 'B'
    write(G/'eye_ciphertext_once.json',ct)
    dump('EYE',dict(outcome=outcome,**v,top_three=[dict(spacing=s,z=v['z'][s-1],
              forbidden_returns=v['forbidden_returns'][s-1]) for s in top],
              corrected_p_by_language=p,corrected_p_conservative=conservative,
              count_placements=counts,historical_counter_raw_replay=138,
              sensitivities=dict(gaps2_40=statistic(ct,40),S3_deduplicated=s3_statistic(ct)),
              fact51='Prior omnibus mod7 driver is a separate exposed observation. This scan measures gap depletion, not positions mod7; matching7 is concordance only, not independent evidence.',
              raw_eye_reads=1,no_key_fitted=True,no_decode=True,readable_text=None))
    clock('stage2_checkpoint',outcome=outcome,top=top,corrected_p=conservative)

def audit():
    clock('audit_before',launch=True);verify_freeze();s1=read(R/'STAGE1.json')
    independent_packets=0;physical_chars=0;counter_packets=0
    for lang in ('en','fi'):
        cal={law:read(G/'metrics'/f'1_{lang}_{law}.json') for law in ('C0nd','GENERIC')}
        for phase,laws in ((1,('C0nd','GENERIC')),(2,('L1249','W4','W8','C0nd','GENERIC'))):
            for law in laws:
                rows=read(G/'metrics'/f'{phase}_{lang}_{law}.json')
                for r in rows:
                    p=read(G/'packets'/f'{phase}_{lang}_{law}_{r["index"]}.json')
                    assert r['seed']==p['seed'];assert r['spacing']==p['spacing']
                    v=statistic(p['ciphertext']);counter_packets+=1
                    for k,value in v.items():assert r[k]==value,k
                    if r['index']<2:
                        assert physical(p['plaintext'],p['q'],p['U'],p['readers'])==p['ciphertext']
                        physical_chars+=sum(L);independent_packets+=1
                        iv=independent(p['ciphertext'])
                        for k in ('counts','opportunities','z'):assert v[k]==iv[k]
                        labels=random.Random(p['seed']+23).sample(range(N),N)
                        assert statistic([[labels[g] for g in row] for row in p['ciphertext']])==v
                        # Exact source and key replay, including random spacing.
                        regen=plant(lang,law,p['seed'],r['index'])
                        assert regen==p
                if phase==2:
                    ref=next(x for x in s1['arms'] if x['law']==law and x['language']==lang)
                    for k,value in classify(rows,cal).items():assert ref[k]==value,k
    if s1['powered']:
        eye=read(R/'EYE.json');ct=read(G/'eye_ciphertext_once.json')
        assert statistic(ct)['z']==eye['z']
        for ref in s1['references']:
            s=ref['spacing'];lang=ref['language']
            rows=read(G/'metrics'/f'3_{lang}_L1249_s{s}.json')
            assert np.quantile([r['forbidden_returns'][s-1] for r in rows],[.05,.95]).tolist()==ref['central90']
    else:assert not (R/'EYE.json').exists() and not (G/'eye_ciphertext_once.json').exists()
    children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active=set();peak=0
    for e in children:
        if e['event']=='launch':active.add(e['pid']);peak=max(peak,len(active))
        else:
            assert e['pid'] in active;active.remove(e['pid']);assert e['returncode']==0
    assert peak==1 and len(active)==1 # This audit's own child is still running.
    files=sorted(p for p in G.rglob('*') if p.is_file() and not any(x in p.parts for x in ('cache','tmp')))
    for p in files:
        assert subprocess.run(['git','check-ignore','--quiet',str(p.relative_to(ROOT))],
                              cwd=ROOT,timeout=5).returncode==0
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in files],
         regenerate=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1323_child.py '+s
                     for s in ('stage0','freeze','stage1','stage2','audit')],
         regeneration_note='START is a recorded run clock; to replay later use a new task-local clock origin, preserve frozen algorithm and seed rules. Frozen file pins refer to this run.',
         dependencies='Python3.12,numpy; exact four1279 local book bodies, no installation or download.',
         seeds=read(R/'PROTOCOL.json')['seeds']))
    dump('AUDIT',dict(status='PASS',counter_packets_replayed=counter_packets,
        independent_signature_and_physical_packets=independent_packets,
        independently_reencrypted_characters=physical_chars,
        deterministic_packet_seed_replays=independent_packets,
        global_glyph_invariance=True,exact_pilot_rank_replay=True,
        frozen_sources_and_code_unchanged=True,one_worker=True,
        prior_children_reaped=True,current_audit_reaped_by_controller=True,
        no_new_raw_eye_read=True,owner_gate_credit=0))
    clock('audit_checkpoint',status='PASS')

if __name__=='__main__':
    {'stage0':stage0,'freeze':freeze,'stage1':stage1,'stage2':stage2,'audit':audit}[sys.argv[1]]()
