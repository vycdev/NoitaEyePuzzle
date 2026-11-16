"""Replay LAWPLACE saved plants and grades without rereading Eye ciphertext."""
from lp1329_common import *

def run():
    clock('audit_before')
    protocol = verify()
    stage1 = read(R/'STAGE1.json')
    source_check = read(R/'SOURCES.json')
    assert source_check['passed']
    assert pin(R/'PREPLAN.json')==protocol['preplan']
    assert pin(R/'SOURCES.json')==protocol['sources']
    assert pin(R/'CALIBRATION_SEALS.json')==protocol['calibration_seals']
    packet_count = explicit_count = physical_count = seed_count = 0
    intervals = {}
    for law in LAWS:
        intervals[law] = {}
        for lang in LANGS:
            rows = read(G/'metrics'/f'cal_{lang}_{law}.json')
            assert len(rows)==300
            for i,row in enumerate(rows):
                p = read(G/'packets'/f'cal_{lang}_{law}_{i}.json')
                value = statistic(p['ciphertext'])
                assert all(row[k]==v for k,v in value.items())
                assert row['seed']==p['seed']==seed_for(1,lang,law,i)
                assert row['book']==p['book']
                packet_count += 1
            intervals[law][lang] = {s:np.quantile([r[s] for r in rows],[.005,.995],method='linear').tolist() for s in STATS}
            clock('audit_calibration_progress',law=law,language=lang,packets=packet_count)
    assert intervals==protocol['intervals']==read(R/'CALIBRATION.json')['intervals']
    for row in stage1['rows']:
        lang,law,i = row['language'],row['law'],row['index']
        p = read(G/'packets'/f'pilot_{lang}_{law}_{i}.json')
        value = statistic(p['ciphertext'])
        assert all(row[k]==v for k,v in value.items())
        assert row['seed']==p['seed']==seed_for(2,lang,law,i)
        assert row['book']==p['book']
        assert row['accepted']=={target:accept(value,intervals,target) for target in LAWS}
        packet_count += 1
    assert read(G/'metrics/pilot.json')==stage1['rows']
    for lang in LANGS:
        for law in LAWS:
            for phase,tag in ((1,'cal'),(2,'pilot')):
                p = read(G/'packets'/f'{tag}_{lang}_{law}_0.json')
                value = statistic(p['ciphertext'])
                alternate = independent(p['ciphertext'])
                assert value['counts']==alternate['counts']
                assert value['opportunities']==alternate['opportunities']
                explicit_count += 1
                assert physical(p['plaintext'],p['q'],p['U'],p['readers'])==p['ciphertext']
                decoded = roundtrip(p['ciphertext'],p['q'],p['U'],p['readers'])
                assert decoded==p['plaintext'] and encode(decoded,p['q'],p['U'],p['readers'])==p['ciphertext']
                physical_count += 1
                labels = random.Random(p['seed']+31).sample(range(N),N)
                assert statistic([[labels[g] for g in rr] for rr in p['ciphertext']])==value
                regenerated = plant(lang,law,p['seed'],0,'dev' if phase==1 else 'fresh')
                assert json.loads(json.dumps(regenerated))==p
                seed_count += 1
    confusion = {lang:{law:{target:sum(r['accepted'][target]['compatible'] for r in stage1['rows'] if r['law']==law and r['language']==lang)
        for target in LAWS} for law in LAWS} for lang in LANGS}
    assert confusion==stage1['confusion']
    coverage = [dict(law=law,language=lang,accepted=confusion[lang][law][law],total=10)
        for law in LAWS for lang in LANGS]
    assert coverage==stage1['own_law_coverage']
    assert all(r['accepted']>=9 for r in coverage)==stage1['coverage_pass']
    for sep in stage1['separation']:
        counts = {lang:confusion[lang][sep['generated']][sep['judge']] for lang in LANGS}
        assert counts==sep['counts']
        assert all(v<=sep['max_compatible'] for v in counts.values())==sep['passed']
        assert sep['comparison_dropped']==(not sep['passed'])
    seals = read(R/'CALIBRATION_SEALS.json')['files']+read(R/'PILOT_SEALS.json')['files']
    for expected in seals:
        assert pin(ROOT/expected['path'])==expected
    if stage1['coverage_pass']:
        eye = read(R/'EYE.json')
        assert eye['raw_eye_reads']==1 and eye['no_fit'] and eye['no_decode']
        assert eye['values']['F']==read(ROOT/'results/idprior_1319_20261111/POWER.json')['eye']['forbidden_returns']==138
        accepted = []
        for item in eye['placements']:
            law = item['law']
            grade = accept(eye['values'],intervals,law)
            assert all(item[k]==v for k,v in grade.items())
            if grade['compatible']:
                accepted.append(law)
            for lang in LANGS:
                rows = read(G/'metrics'/f'cal_{lang}_{law}.json')
                for stat in STATS:
                    ref = item['placements'][lang][stat]
                    v = eye['values'][stat]
                    less = sum(r[stat]<v for r in rows)
                    equal = sum(r[stat]==v for r in rows)
                    assert (less,equal)==(ref['less'],ref['equal'])
                    assert 100*(less+.5*equal)/300==ref['percentile']
        assert accepted==eye['compatible_laws']
        assert eye['verdict']==('A' if any(law in accepted for law in LAWS[:3]) else 'B' if accepted else 'C')
    else:
        assert read(R/'STAGE2_SKIP.json')['raw_eye_reads']==0
        assert not (R/'EYE_ACCESS.json').exists() and not (R/'EYE.json').exists()
    dump('AUDIT',dict(status='PASS',synthetic_metric_packets_replayed=packet_count,
        independent_reset_history_packets=explicit_count,
        independent_physical_glyph_packets=physical_count,physical_characters=physical_count*sum(L),
        deterministic_seed_replays=seed_count,all_calibration_intervals_and_pilot_grades_replayed=True,
        frozen_source_and_code_pins_unchanged=True,bulk_seals_checked=len(seals),
        raw_eye_reads_by_audit=0,no_key_fit_or_decode=True,owner_recovery_gate_credit=0))
    clock('audit_checkpoint',status='PASS',packets=packet_count)

if __name__=='__main__':
    run()
