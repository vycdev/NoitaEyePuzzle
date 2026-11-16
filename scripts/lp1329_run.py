"""Correctness, frozen calibration, fresh law-placement pilot, conditional Eye count."""
from lp1329_common import *
import argparse

def stage0():
    clock('stage0_before')
    assert not (R/'STAGE0.json').exists(), 'NO_SILENT_STAGE0_RETRY'
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),limit_awake_seconds=LIMIT,
        workers=1,thread_limits={k:os.environ[k] for k in THREAD_VARS},python=sys.executable,
        awake='UTC elapsed charged conservatively; nonsleeping Mac',
        owned=['scripts/lp1329_*','generated/lp1329/','results/lawplace_1329_20261116/',
            'notes/LAWPLACE_20261116.md','notes/EYE_FACTS.md fact64 and solver bullet',
            'notes/pending/step1329_IDEAS_ROWS.md'],
        input_allowlist=PIN_PATHS+['results/idprior_1319_20261111/POWER.json',
            'generated/ip1319/outputs/power_en_0_1.json',
            'eight named source bodies from1264/1279 receipts',
            'data/derived/messages.json ONLY after successful Stage1'],
        untouched='tctime_1298_resume directory and job clone; shared ledger/map; other clones/processes; private fixture; historical Eye answers'))
    dump('PREPLAN',dict(utc=utc(),statistics=dict(F='unchanged1319 forbidden-gap counter, gaps4,7,...,40',
        G2='same-glyph returns at gap2',G3='same-glyph returns at gap3',
        R='all same-glyph returns at gaps2..40'),
        reset_dedup='1319 ciphertext LCP cuts, start=max(0,cut-gap); includes returns spanning the first divergent endpoint',
        laws=list(LAWS),readers='3j/+1 for L1249,W4,W8; fresh1328 random ordered27-subset conditioned (r0-1) absent for GEN-N/GEN-W4; C0nd3j unrestricted full moves conditioned no-double',
        source='unchanged1279 repaired-S3/T(q=.75), original1027 lengths/openings, two books/language, alternating',
        calibration='300 packets per law/language,1264 development books; each statistic two-sided central99% np.quantile([.005,.995],method=linear), endpoints inclusive',
        compatibility='All four statistics inside the SAME language law rectangle; accept union EN/FI. No mixing languages by statistic.',
        coverage='Own-law union compatibility >=9/10 for EVERY law/language; otherwise mandatory stop before Eye access.',
        separation='C0nd compatible with L1249 <=1/10 per language; L1249 compatible with GEN-N <=3/10 per language. A failed pair is dropped from discriminative interpretation, not used to retune intervals or labels. Pair drops recorded before Stage2.',
        pilot='10 packets/law/language,1279 books disjoint from calibration and checked by1328 alias/body audit; fresh within this run, previously used in other research.',
        seeds='1329000000000+phase*1e9+language_index*1e8+law_index*1e6+index; phases0correctness,1calibration,2pilot; reader+17e12,key+19e12',
        eye='Only after own-law coverage pass and separation/drop checkpoint, one raw read of9bodies. Known fact61 F=138 is already exposed; all-nine geometry/openings informed the source. No held-out Eye claim, spacing identification, key/text fit or recovery credit.',
        percentile='100*(count<value + .5*count==value)/300; empirical midrank, report counts/tails; extrema are finite-sample placements.',
        verdict='A if any of L1249/W4/W8 compatible; B if none3j and at least one GEN-N/GEN-W4/C0nd compatible; C if none. Pair drops forbid unsupported discrimination between those named priors. Source/key-prior placement only.'))
    dump('SOURCES',source_check())
    archive = read(ROOT/'results/idprior_1319_20261111/POWER.json')
    packet_path = ROOT/'generated/ip1319/outputs/power_en_0_1.json'
    archived = read(packet_path)
    assert pin(packet_path) in archive['bulk']
    old = next(x for x in archive['records'] if x['language']=='en' and x['pair']==0 and x['identities']==1)
    measured = forbidden_statistic(archived['ciphertext'])
    for key in measured:
        assert json.loads(json.dumps(measured[key]))==old[key]
    v = statistic(archived['ciphertext'])
    assert v['F']==old['forbidden_returns']
    assert sum(archive['eye']['by_gap'].values())==archive['eye']['forbidden_returns']==138
    controls = []
    legacy = globals().copy()
    defs(ROOT/'scripts/sg1328_common.py',{'plant'},legacy)
    for lang in LANGS:
        for i,law in enumerate(LAWS):
            seed = seed_for(0,lang,law,i)
            p = plant(lang,law,seed,i,'dev')
            assert physical(p['plaintext'],p['q'],p['U'],p['readers'])==p['ciphertext']
            decoded = roundtrip(p['ciphertext'],p['q'],p['U'],p['readers'])
            assert decoded==p['plaintext']
            assert encode(decoded,p['q'],p['U'],p['readers'])==p['ciphertext']
            stat = statistic(p['ciphertext'])
            ind = independent(p['ciphertext'])
            for k,value in ind.items():
                assert stat[k]==value
            labels = random.Random(seed+1).sample(range(N),N)
            assert statistic([[labels[g] for g in row] for row in p['ciphertext']])==stat
            if law!='GEN-W4':
                pp = legacy['plant'](lang,'GENERIC' if law=='GEN-N' else law,seed,i,s=3,phase='dev')
                for k in ('q','U','readers','plaintext','ciphertext','key_metadata','source'):
                    assert json.loads(json.dumps(p[k]))==json.loads(json.dumps(pp[k]))
            write(G/'packets'/f'control_{lang}_{law}.json',p)
            controls.append(dict(language=lang,law=law,physical_roundtrip_reencrypt=True,
                glyph_invariant=True,independent_history_counter=True,legacy_adapter=law!='GEN-W4'))
    rotation = []
    for lang in LANGS:
        for i in range(2):
            seed = seed_for(0,lang,'L1249',100+i)
            _,body = corpora('dev')[lang][i]
            pt,_ = source(body,seed,'T')
            q = random.Random(seed).sample(range(N),N)
            U = [[(x+1)%N for x in range(N)] for _ in range(A)]
            rs = [3*j for j in range(A)]
            ct = encode(pt,q,U,rs)
            assert physical(pt,q,U,rs)==ct and roundtrip(ct,q,U,rs)==pt
            stat = statistic(ct)
            assert stat['F']==0
            labels = random.Random(seed+1).sample(range(N),N)
            assert statistic([[labels[g] for g in row] for row in ct])==stat
            rotation.append(dict(language=lang,index=i,F=0))
    dump('STAGE0',dict(status='PASS',archived_packet=pin(packet_path),archived_F=v['F'],
        all_archived_per_gap_counts_exact=True,committed_eye_F=138,raw_eye_reads=0,
        known_key_controls=controls,pure_rotation_controls=rotation,
        independent_history_packets=len(controls),characters=(len(controls)+len(rotation))*sum(L)))
    clock('stage0_checkpoint',status='PASS')

def calibration():
    clock('stage1_calibration_before')
    assert read(R/'STAGE0.json')['status']=='PASS'
    assert not (R/'PROTOCOL.json').exists(), 'NO_REFREEZE'
    intervals = {}
    summaries = []
    seals = []
    for law in LAWS:
        intervals[law] = {}
        for lang in LANGS:
            rows = []
            for i in range(300):
                p = plant(lang,law,seed_for(1,lang,law,i),i,'dev')
                path = G/'packets'/f'cal_{lang}_{law}_{i}.json'
                write(path,p)
                seals.append(pin(path))
                rows.append(dict(index=i,seed=p['seed'],book=p['book'],**statistic(p['ciphertext'])))
                if (i+1)%100==0:
                    clock('calibration_progress',law=law,language=lang,packets=i+1)
            mp = G/'metrics'/f'cal_{lang}_{law}.json'
            write(mp,rows)
            seals.append(pin(mp))
            intervals[law][lang] = {s:np.quantile([r[s] for r in rows],[.005,.995],method='linear').tolist() for s in STATS}
            summaries.append(dict(law=law,language=lang,packets=300,
                intervals=intervals[law][lang],ranges={s:[min(r[s] for r in rows),max(r[s] for r in rows)] for s in STATS}))
    dump('CALIBRATION',dict(utc=utc(),packets=3600,intervals=intervals,summaries=summaries))
    dump('CALIBRATION_SEALS',dict(files=seals))
    sources = read(R/'SOURCES.json')
    code_pins = [pin(ROOT/p) for p in PIN_PATHS]
    code_pins += [pin(ROOT/b['body']['path']) for phase in ('dev_books','fresh_books') for b in sources[phase]]
    dump('PROTOCOL',dict(frozen_utc=utc(),preplan=pin(R/'PREPLAN.json'),
        sources=pin(R/'SOURCES.json'),calibration=pin(R/'CALIBRATION.json'),
        calibration_seals=pin(R/'CALIBRATION_SEALS.json'),code_and_input_pins=code_pins,
        intervals=intervals,rule=read(R/'PREPLAN.json')))
    dump('PROTOCOL_SEAL',dict(utc=utc(),protocol=pin(R/'PROTOCOL.json')))
    clock('stage1_calibration_checkpoint',packets=3600,protocol_sha256=pin(R/'PROTOCOL.json')['sha256'])

def pilot():
    clock('stage1_pilot_before')
    protocol = verify()
    assert not (R/'STAGE1.json').exists(), 'NO_PILOT_RETRY'
    intervals = protocol['intervals']
    rows = []
    seals = []
    for law in LAWS:
        for lang in LANGS:
            for i in range(10):
                p = plant(lang,law,seed_for(2,lang,law,i),i,'fresh')
                path = G/'packets'/f'pilot_{lang}_{law}_{i}.json'
                write(path,p)
                seals.append(pin(path))
                value = statistic(p['ciphertext'])
                rows.append(dict(law=law,language=lang,index=i,seed=p['seed'],book=p['book'],
                    **value,accepted={target:accept(value,intervals,target) for target in LAWS}))
            clock('pilot_progress',law=law,language=lang,packets=10)
    write(G/'metrics/pilot.json',rows)
    coverage = [dict(law=law,language=lang,accepted=sum(r['accepted'][law]['compatible'] for r in rows if r['law']==law and r['language']==lang),total=10)
        for law in LAWS for lang in LANGS]
    confusion = {lang:{law:{target:sum(r['accepted'][target]['compatible'] for r in rows if r['law']==law and r['language']==lang)
        for target in LAWS} for law in LAWS} for lang in LANGS}
    separation = []
    for generated,judge,limit in (('C0nd','L1249',1),('L1249','GEN-N',3)):
        counts = {lang:confusion[lang][generated][judge] for lang in LANGS}
        passed = all(v<=limit for v in counts.values())
        separation.append(dict(generated=generated,judge=judge,max_compatible=limit,
            counts=counts,passed=passed,comparison_dropped=not passed))
    covered = all(r['accepted']>=9 for r in coverage)
    dump('PILOT_SEALS',dict(files=seals,metrics=pin(G/'metrics/pilot.json')))
    dump('STAGE1',dict(utc=utc(),status='PASS' if covered else 'FAIL_OWN_LAW_COVERAGE',
        coverage_pass=covered,separation_all_pass=all(r['passed'] for r in separation),
        own_law_coverage=coverage,separation=separation,confusion=confusion,
        confusion_rule='Rows generated law; columns accepted law; each cell out of10, union EN/FI rectangle; multi-label counts need not sum10.',
        dropped_comparisons=[r for r in separation if r['comparison_dropped']],
        packets=120,rows=rows,raw_eye_reads=0))
    clock('stage1_pilot_checkpoint',coverage_pass=covered,separation=separation,
        own_law_coverage=[r['accepted'] for r in coverage])
    if not covered:
        dump('STAGE2_SKIP',dict(utc=utc(),reason='Required >=9/10 own-law coverage failed; mandatory user protocol stop.',
            failed=[r for r in coverage if r['accepted']<9],raw_eye_reads=0,verdict=None))

def eye():
    clock('stage2_before')
    protocol = verify()
    pilot_result = read(R/'STAGE1.json')
    if not pilot_result['coverage_pass']:
        assert read(R/'STAGE2_SKIP.json')['raw_eye_reads']==0
        clock('stage2_skip_checkpoint',reason='mandatory own-law coverage stop',raw_eye_reads=0)
        return
    assert not (R/'EYE_ACCESS.json').exists(), 'ONE_EYE_READ_ONLY'
    dump('EYE_ACCESS',dict(utc=utc(),scope='one ciphertext-only count; no fitting',
        known_prior='F138, all-nine lengths/openings/copy geometry already exposed',
        dropped_comparisons=pilot_result['dropped_comparisons'],protocol=pin(R/'PROTOCOL.json')))
    x = read(ROOT/'data/derived/messages.json')['messages']
    ct = [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==L
    values = statistic(ct)
    assert values['F']==138
    placements = []
    for law in LAWS:
        compatibility = accept(values,protocol['intervals'],law)
        languages = {}
        for lang in LANGS:
            cal = read(G/'metrics'/f'cal_{lang}_{law}.json')
            languages[lang] = {}
            for stat in STATS:
                less = sum(r[stat]<values[stat] for r in cal)
                equal = sum(r[stat]==values[stat] for r in cal)
                lo,hi = protocol['intervals'][law][lang][stat]
                languages[lang][stat] = dict(value=values[stat],less=less,equal=equal,total=300,
                    percentile=100*(less+.5*equal)/300,central99=[lo,hi],inside=lo<=values[stat]<=hi)
        placements.append(dict(law=law,**compatibility,placements=languages))
    accepted = [p['law'] for p in placements if p['compatible']]
    verdict = 'A' if any(law in accepted for law in LAWS[:3]) else 'B' if accepted else 'C'
    dump('EYE',dict(utc=utc(),values=values,placements=placements,compatible_laws=accepted,
        verdict=verdict,raw_eye_reads=1,no_fit=True,no_decode=True,
        dropped_comparisons=pilot_result['dropped_comparisons'],
        scope='Conditional source/key-prior placement. No spacing identification, family exclusion, or Eye-run authorization.'))
    clock('stage2_checkpoint',values={s:values[s] for s in STATS},compatible_laws=accepted,verdict=verdict,raw_eye_reads=1)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage',choices=('stage0','calibration','pilot','eye'))
    args = parser.parse_args()
    {'stage0':stage0,'calibration':calibration,'pilot':pilot,'eye':eye}[args.stage]()
