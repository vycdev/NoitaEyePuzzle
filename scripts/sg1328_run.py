"""Synthetic short-gap power gate, followed only on success by one Eye count."""
from sg1328_common import *

def save_packet(tag,p):
    write(G/'packets'/(tag+'.json'),p)
    return dict(language=p['language'],law=p['law'],seed=p['seed'],book=p['book'],
        spacing=p['spacing'],**vector(p['ciphertext']))

def source_check():
    files=['results/retwidth_1264_20261110/SOURCES1264.json',
           'results/eyegeom_1279_20261110/SOURCES.json']
    a,b=[read(ROOT/p)['books'] for p in files]
    def norm(s):
        return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if c.isalnum())
    aliases=[]
    for group in (a,b):
        alias=set()
        for x in group:
            assert pin(ROOT/x['body']['path'])==x['body']
            alias.update([norm(x['title']),norm(x['id']),x['body']['sha256']])
            alias.update('pg'+str(v) for v in x.get('PG_aliases',[]))
        aliases.append(alias)
    assert not aliases[0]&aliases[1]
    for lang in ('en','fi'):
        for _,x in corpora('dev')[lang]:
            sx=''.join(map(chr,x))
            for _,y in corpora('fresh')[lang]:
                sy=''.join(map(chr,y))
                # Distributed 128-character samples detect repackaged full texts.
                assert all(sx[i:i+128] not in sy for i in range(0,len(sx)-128,4096))
    return dict(passed=True,dev_books=a,fresh_books=b,
        scope='Exact title/provider/linked PG aliases, normalized bodies, SHA256, and distributed128-character sample overlap; book independence only, not author independence.')

def unchecked(p):
    """Paired diagnostic without key-row no-double rejection; never a null calibration."""
    rng=random.Random(p['key_seed']);rs=p['readers']
    if p['law']=='C0nd':
        U=[]
        for a in range(A):
            u=list(range(N));rng.shuffle(u);U.append(u)
        q=list(range(N));rng.shuffle(q)
    else:
        ns=keyspace(rs)
        # Exact same Stirling endpoint law, now with only row rejection disabled.
        ns['banks']=lambda n=83,a=27:[]
        ns['READERS']=[]
        q,U,_=ns['key']('L1249',p['key_seed'])
    ct=encode(p['plaintext'],q,U,rs)
    return ct

def stage0():
    clock('stage0_before',launch=True)
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),initial_free_bytes=45200000*1024,
        initial_free_GiB=45200000/1024**2,limit_awake_seconds=LIMIT,workers=1,
        charged_awake='UTC elapsed conservatively charged; Mac never sleeps',launch_floor_GiB=6,
        python=sys.executable,thread_limits={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},
        owned=['scripts/sg1328_*','generated/sg1328/','results/shortgap_1328_20261116/',
               'notes/SHORTGAP_20261116.md','notes/EYE_FACTS.md fact63 and solver line',
               'notes/pending/step1328_IDEAS_ROWS.md'],
        inputs=['scripts/rs1323_{common,run}.py and synthetic2_en_L1249_0 packet/vector',
            'scripts/eg1279_{common,priors,generator}.py pure definitions',
            'scripts/ws1262_common.py','results/eyegeom_1279_20261110/{SOURCES,EYE_GEOMETRY}.json',
            'results/retwidth_1264_20261110/SOURCES1264.json and their eight named body files',
            'notes/READERSTEP_20261111.md,notes/EYE_FACTS.md,AGENTS.md',
            'data/derived/messages.json ONLY if Stage1 power passes'],
        no_private_or_historical_answer_access=True,no_other_clone_or_process_access=True))
    aliases=source_check();dump('SOURCES',aliases)
    # Freeze the option menu, selection, calibration and sample sizes before dev.
    dump('PREPLAN',dict(utc=utc(),options=OPTIONS,survival_p=SURVIVAL_P,
        diagnostic='50 packets/language each C0nd and GENERIC, plus paired unrestricted rows; use C0nd raw-z mean as fixed per-spacing no-double center for all options.',
        statistic='Shared reset histories counted once through later endpoint; within-packet gap opportunities. Unit contrast exactly1323. Weighted contrast E=Rw*mw/Mw, O=sumF w*c; Var=R(M-R)/(M(M-1))*sum_g m_g*w_g^2*(F-alpha)^2, alpha=mw/Mw. Unit arithmetic retained exactly. Subtract Stage0 C0nd raw-z mean; empirical maxT only.',
        dev='10 L1249/language using disjoint1264 books; same ten packets reused across all eight options, spacing uniform among G24 testable spacings. A true s untestable under a shorter option cannot count as correctly detected. 500 development C0nd/language for option-specific maxT.',
        selection='Maximize pooled correct-unique-spacing plus C0nd corrected p<.01 count; tie: larger minimum language count, then pooled unique-correct count, then larger G, then unit weighting. No fresh draw until PROTOCOL hash exists.',
        fresh='500 C0nd and500 GENERIC calibration/language,10 each L1249,W4,W8,C0nd,GENERIC/language, original1279 books; spacings uniform among selected testable set.',
        p='Upper plus-one (1+#maxT>=score)/(501), ties extreme; maxT over testable spacings only. Each calibration uses the SAME Stage0 C0nd centering.',
        power='L1249 unique argmax equals true s AND C0nd-corrected p<.01 >=8/10 EACH language; C0nd and GENERIC flags<=1/10 EACH language. W4/W8 descriptive.',
        eye='Only if powered: freeze first, then generate100 L1249 references/spacing/language before one raw Eye read. One primary scan; conservative p=max(EN,FI), A iff C0nd p<.01 else B. Report generic p, top3, s3, central90 count placement, S3-dd descriptive only.',
        seeds='1328000000000+phase*1e9+language_index*1e8+law_index*1e6+index; phases0diagnostic,1devcal,2devplants,3freshcal,4freshpilot,5references,6correctness. Reader rng+17e12,key+19e12. All dev options use identical ten packets/language. No retries of failed plants.'))
    path=ROOT/'generated/rs1323/packets/2_en_L1249_0.json'
    oldp=read(path);oldv=read(ROOT/'generated/rs1323/metrics/2_en_L1249.json')[0]
    v=statistic(oldp['ciphertext']);q=short_contrast(v['counts'],v['opportunities'],82)
    for k in ('counts','opportunities','forbidden_returns','expected','sd'):
        assert q[k]==oldv[k],k
    assert q['raw_z']==oldv['z']
    controls=[];chars=0
    for li,lang in enumerate(('en','fi')):
        for s in (3,2):
            for i in range(2):
                seed=seed_for(6,li,'L1249',s*100+i)
                book,body=corpora('dev')[lang][i];pt,prov=source(body,seed,'T')
                rs,sign=layout(s);q0=random.Random(seed).sample(range(N),N)
                U=[[(x+1)%N for x in range(N)] for _ in range(A)]
                ct=encode(pt,q0,U,rs);assert physical(pt,q0,U,rs)==ct
                assert roundtrip(ct,q0,U,rs)==pt
                vv=statistic(ct);assert vv['forbidden_returns'][s-1]==0
                ii=independent(ct,24)
                assert ii['counts']==vv['counts'][:23] and ii['opportunities']==vv['opportunities'][:23]
                relabel=random.Random(seed+1).sample(range(N),N)
                cc=[[relabel[g] for g in row] for row in ct]
                assert statistic(cc)==vv
                for hi,w in OPTIONS:
                    assert short_contrast(vv['counts'],vv['opportunities'],hi,w)==short_contrast(ii['counts'],ii['opportunities'],hi,w)
                    assert short_contrast(vv['counts'],vv['opportunities'],hi,w)['forbidden_returns'][s-1]==0
                controls.append(dict(language=lang,spacing=s,index=i,forbidden_returns=0));chars+=sum(L)
    # Check adapter against the unchanged legacy sampler with fixed spacing3.
    legacy=dict(random=random,collections=collections,N=N,A=A,READERS=[3*a for a in range(A)])
    defs(ROOT/'scripts/eg1279_priors.py',{'readers','banks','defect','endpoint','legal','pulls','uniform_key','wide_local','wide_legal','wide_key','key'},legacy)
    for k,law in enumerate(LAWS[:4]):
        p=plant('en',law,seed_for(6,0,law,900+k),k,s=3,phase='dev')
        assert json.loads(json.dumps(legacy['key'](law,p['key_seed'])))==[p['q'],json.loads(json.dumps(p['U'])),p['key_metadata']]
        assert physical(p['plaintext'],p['q'],p['U'],p['readers'])==p['ciphertext']
    centers={};diagnostics=[]
    for li,lang in enumerate(('en','fi')):
        bank={}
        for law in ('C0nd','GENERIC'):
            rows=[];raw=[]
            for i in range(50):
                p=plant(lang,law,seed_for(0,li,law,i),i,phase='dev')
                rows.append(save_packet(f'diag_{lang}_{law}_{i}',p))
                raw.append(vector(unchecked(p)))
            write(G/'metrics'/f'diag_{lang}_{law}.json',dict(conditioned=rows,unconditioned=raw))
            bank[law]=rows
            for hi,w in OPTIONS:
                aa=np.array([short_contrast(x['counts'],x['opportunities'],hi,w)['raw_z'] for x in rows])
                bb=np.array([short_contrast(x['counts'],x['opportunities'],hi,w)['raw_z'] for x in raw])
                delta=aa-bb;mean=delta.mean(0);se=delta.std(0,ddof=1)/math.sqrt(50)
                diagnostics.append(dict(language=lang,law=law,option=option_name(hi,w),
                    conditioned_mean_z=aa.mean(0).tolist(),unconditioned_mean_z=bb.mean(0).tolist(),
                    conditioning_shift=mean.tolist(),conditioning_shift_se=se.tolist(),
                    descriptive_positive_two_SE=[s for s in testable(hi) if mean[s-1]>2*se[s-1]],
                    not_independent_or_inferential=True))
            clock('stage0_diagnostic_checkpoint',language=lang,law=law,packets=50)
        centers[lang]={option_name(hi,w):np.mean([short_contrast(x['counts'],x['opportunities'],hi,w)['raw_z'] for x in bank['C0nd']],axis=0).tolist() for hi,w in OPTIONS}
    dump('CENTERS',centers)
    dump('STAGE0',dict(status='PASS',old_G82_unit_vector_exact=True,old_vector=pin(path),
        pure_controls=controls,pure_characters=chars,independent_counter_packets=8,
        glyph_relabel_invariant=True,legacy_samplers_exact=['L1249','W4','W8','C0nd'],
        testable={str(hi):testable(hi) for hi in (8,12,16,24)},
        untestable={str(hi):[s for s in range(1,42) if s not in testable(hi)] for hi in (8,12,16,24)},
        conditioning_diagnostics=diagnostics,
        calibration_correction='Always subtract Stage0 no-double-conditioned C0nd mean depletion by spacing/option/language; calibrate fresh maxT on no-double-conditioned packets. Diagnostics descriptive, not a tuning choice.',
        no_raw_eye_read=True))
    clock('stage0_checkpoint',status='PASS')

def batch(phase,lang,li,law,n,hi=None,source_phase='fresh'):
    rows=[]
    for i in range(n):
        seed=seed_for(phase,li,law,i)
        s=random.Random(seed+17*10**12).choice(testable(hi)) if hi and law!='GENERIC' else None
        p=plant(lang,law,seed,i,s=s,phase=source_phase)
        rows.append(save_packet(f'{phase}_{lang}_{law}'+(f'_G{hi}' if hi else '')+f'_{i}',p))
        if i%50==49:clock('batch_checkpoint',phase=phase,language=lang,law=law,G=hi,packets=i+1)
    write(G/'metrics'/(f'{phase}_{lang}_{law}'+(f'_G{hi}' if hi else '')+'.json'),rows)
    return rows

def classify(rows,banks,hi,w,centers,lang):
    cal={law:[scored(v,hi,w,lang,centers)['max_z'] for v in bank] for law,bank in banks.items()}
    out=[]
    for v in rows:
        q=scored(v,hi,w,lang,centers);ps={law:pvalue(bb,q['max_z']) for law,bb in cal.items()}
        correct=q['unique_top'] and q['top_spacing']==v['spacing']
        detected=ps['C0nd']<.01
        out.append(dict(seed=v['seed'],spacing=v['spacing'],top_spacing=q['top_spacing'],
            unique_top=q['unique_top'],max_z=q['max_z'],correct_spacing=correct,
            corrected_p=ps,detected=detected,identified=bool(detected and correct)))
    return dict(total=len(out),detected=sum(x['detected'] for x in out),
        identified=sum(x['identified'] for x in out),correct_spacing=sum(x['correct_spacing'] for x in out),
        generic_cal_detected=sum(x['corrected_p'].get('GENERIC',1)<.01 for x in out),rows=out)

def dev():
    clock('dev_before',launch=True);assert read(R/'STAGE0.json')['status']=='PASS'
    centers=read(R/'CENTERS.json');banks={};plants={}
    for li,lang in enumerate(('en','fi')):
        calpath=G/'metrics'/f'1_{lang}_C0nd.json'
        plantpath=G/'metrics'/f'2_{lang}_L1249_G24.json'
        banks[lang]=dict(C0nd=read(calpath) if calpath.exists() else batch(1,lang,li,'C0nd',500,source_phase='dev'))
        plants[lang]=read(plantpath) if plantpath.exists() else batch(2,lang,li,'L1249',10,24,source_phase='dev')
    options=[]
    for hi,w in OPTIONS:
        rates={lang:classify(plants[lang],banks[lang],hi,w,centers,lang) for lang in ('en','fi')}
        options.append(dict(G=hi,weighted=w,option=option_name(hi,w),rates=rates,
            selection_rank=[sum(r['identified'] for r in rates.values()),min(r['identified'] for r in rates.values()),sum(r['correct_spacing'] for r in rates.values()),hi,int(not w)]))
    best=max(options,key=lambda x:x['selection_rank']);dump('DEV',dict(options=options,selected=best))
    assert not (R/'PROTOCOL.json').exists()
    paths=['scripts/sg1328_common.py','scripts/sg1328_run.py','scripts/sg1328_child.py',
        'scripts/eg1279_generator.py','scripts/eg1279_common.py','scripts/eg1279_priors.py',
        'scripts/ws1262_common.py','results/shortgap_1328_20261116/PREPLAN.json',
        'results/shortgap_1328_20261116/CENTERS.json','results/shortgap_1328_20261116/SOURCES.json',
        'results/eyegeom_1279_20261110/EYE_GEOMETRY.json']
    dump('PROTOCOL',dict(frozen_utc=utc(),G=best['G'],weighted=best['weighted'],
        selection=best,preplan=read(R/'PREPLAN.json'),code_pins=[pin(ROOT/p) for p in paths],
        source_pins=[b['body'] for k in ('dev_books','fresh_books') for b in read(R/'SOURCES.json')[k]],
        before_any_fresh_generation=True,before_any_eye_read=True,
        prior_knowledge='Facts51 mod7 driver,61 spacing3 return138,62 unpowered all-gap scan exposed; no held-out message or independent discovery claim.'))
    dump('FREEZE',dict(protocol=pin(R/'PROTOCOL.json'),utc=utc()))
    clock('dev_frozen_checkpoint',G=best['G'],weighted=best['weighted'],rates={k:v['identified'] for k,v in best['rates'].items()})

def verify():
    assert pin(R/'PROTOCOL.json')==read(R/'FREEZE.json')['protocol']
    p=read(R/'PROTOCOL.json')
    for x in p['code_pins']+p['source_pins']:assert pin(ROOT/x['path'])==x,x['path']
    return p

def stage1():
    clock('stage1_before',launch=True);p=verify();hi=p['G'];w=p['weighted'];centers=read(R/'CENTERS.json')
    arms=[];cal=[]
    for li,lang in enumerate(('en','fi')):
        banks={law:batch(3,lang,li,law,500,hi) for law in ('C0nd','GENERIC')}
        for law,bb in banks.items():
            zz=[scored(v,hi,w,lang,centers)['max_z'] for v in bb]
            cal.append(dict(language=lang,law=law,total=500,maxT_quantiles=np.quantile(zz,[.5,.9,.95,.99,1]).tolist()))
        for law in LAWS:
            rows=batch(4,lang,li,law,10,hi)
            a=dict(language=lang,law=law,**classify(rows,banks,hi,w,centers,lang));arms.append(a)
            dump('PILOT_PROGRESS',dict(arms=arms))
            clock('pilot_arm_checkpoint',language=lang,law=law,detected=a['detected'],identified=a['identified'])
    powered=all(x['identified']>=8 for x in arms if x['law']=='L1249') and all(x['detected']<=1 for x in arms if x['law'] in ('C0nd','GENERIC'))
    dump('STAGE1',dict(status='POWERED' if powered else 'UNPOWERED',powered=powered,
        G=hi,weighted=w,arms=arms,calibration=cal,calibration_packets=2000,pilot_packets=100,
        dev_to_fresh={lang:dict(dev=p['selection']['rates'][lang]['identified'],fresh=next(x['identified'] for x in arms if x['language']==lang and x['law']=='L1249')) for lang in ('en','fi')},
        no_raw_eye_read=True,no_key_fit=True,no_unknown_decode=True))
    clock('stage1_checkpoint',powered=powered)

def placement(a,x):
    lo,hi=np.quantile(a,[.05,.95]).tolist()
    return dict(observed=x,central90=[lo,hi],minimum=min(a),maximum=max(a),
        inside_central90=lo<=x<=hi,midrank=(sum(v<x for v in a)+.5*sum(v==x for v in a))/len(a))

def stage2():
    clock('stage2_before',launch=True);p=verify();s1=read(R/'STAGE1.json')
    if not s1['powered']:
        dump('STAGE2_SKIP',dict(status='UNPOWERED_STOP',utc=utc(),raw_eye_reads=0,
            reason='Mandatory fresh bilingual correct-spacing power rule fails. No Eye scan, A/B verdict, spacing or perturbation-width exclusion.',
            eye_top_s=None,corrected_p=None,C0nd_placement=None))
        clock('stage2_skip_checkpoint');return
    hi=p['G'];w=p['weighted'];centers=read(R/'CENTERS.json');ts=testable(hi)
    refs={};banks={}
    # Every possible spacing gets a pre-Eye reference; do not select plants after seeing Eye.
    for li,lang in enumerate(('en','fi')):
        refs[lang]={}
        for s in ts:
            values=[]
            for i in range(100):
                pp=plant(lang,'L1249',seed_for(5,li,'L1249',s*1000+i),i,s=s)
                vv=save_packet(f'ref_{lang}_{s}_{i}',pp)
                values.append(short_contrast(vv['counts'],vv['opportunities'],hi,w)['forbidden_returns'][s-1])
            refs[lang][str(s)]=values
        banks[lang]={law:read(G/'metrics'/f'3_{lang}_{law}_G{hi}.json') for law in ('C0nd','GENERIC')}
        clock('reference_checkpoint',language=lang,packets=100*len(ts))
    write(G/'metrics'/'references.json',refs)
    assert not (R/'EYE.json').exists()
    x=read(ROOT/'data/derived/messages.json')['messages']
    ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==L
    vv=vector(ct);qq={lang:scored(vv,hi,w,lang,centers) for lang in ('en','fi')}
    # Per-spacing conservative p compared with each language's maxT; rank by
    # worst-language centered z, a rule fixed in code before fresh generation.
    zs={s:min(qq[lang]['z'][s-1] for lang in qq) for s in ts}
    top=sorted(ts,key=lambda s:(-zs[s],s))[:3];ranked=[]
    for s in top:
        pp={lang:{law:pvalue([scored(v,hi,w,lang,centers)['max_z'] for v in bb],qq[lang]['z'][s-1]) for law,bb in banks[lang].items()} for lang in qq}
        ranked.append(dict(spacing=s,z_by_language={lang:qq[lang]['z'][s-1] for lang in qq},
            corrected_p_by_language=pp,corrected_p={law:max(pp[lang][law] for lang in qq) for law in ('C0nd','GENERIC')}))
    s=top[0];obs=qq['en']['forbidden_returns'][s-1];placements=[]
    for lang in qq:
        cc=[short_contrast(v['counts'],v['opportunities'],hi,w)['forbidden_returns'][s-1] for v in banks[lang]['C0nd']]
        placements.append(dict(language=lang,L1249=placement(refs[lang][str(s)],obs),C0nd=placement(cc,obs)))
    outcome='A' if ranked[0]['corrected_p']['C0nd']<.01 else 'B'
    sd=s3_statistic(ct);sensitivity=short_contrast(sd['counts'],sd['opportunities'],hi,w)
    dump('EYE',dict(outcome=outcome,G=hi,weighted=w,counts=vv,statistics=qq,
        top_three=ranked,s3_among_top_three=3 in top,s3_rank=sorted(ts,key=lambda s:(-zs[s],s)).index(3)+1 if 3 in ts else None,
        count_placements=placements,S3_deduplicated_descriptive=sensitivity,
        raw_eye_reads=1,no_key_fit=True,no_decode=True,readable_text=None,
        fact51='mod7 position driver is exposed and distinct from gap spacing; matching7 is concordance only.'))
    clock('stage2_checkpoint',outcome=outcome,top=top)

if __name__=='__main__':globals()[sys.argv[1]]()
