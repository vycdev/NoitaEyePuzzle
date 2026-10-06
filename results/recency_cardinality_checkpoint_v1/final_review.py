"""Check saved replay completeness, marker chains and synthetic next-gate pins."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path): return json.loads(path.read_bytes())


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')


def main():
    save('FINAL_REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__)), 'scope': 'Saved artifacts only; no public corpus or Eye input.'})
    producer = ROOT/'results/observable_reset_replay_v1'
    audit = ROOT/'results/observable_reset_replay_review_v1'
    end = read(producer/'COMPLETION.json')
    assert end['status'] == 'COMPLETED'
    for key,name in [('driver_sha256','run.py'), ('started_sha256','STARTED.json'),
                     ('execution_started_sha256','EXECUTION_STARTED.json')]:
        assert end[key] == sha(producer/name)
    start = read(producer/'STARTED.json')
    execution = read(producer/'EXECUTION_STARTED.json')
    assert execution['started_sha256'] == end['started_sha256']
    assert execution['driver_sha256'] == start['driver_sha256'] == end['driver_sha256']
    for name, expected in start['pinned_sources'].items(): assert sha(ROOT/name) == expected
    aend = read(audit/'COMPLETION.json')
    assert aend['status'] == 'PASS_INDEPENDENT_LITERAL_REPLAY'
    for key,name in [('audit_source_sha256','audit.py'), ('started_sha256','STARTED.json'),
                     ('execution_started_sha256','EXECUTION_STARTED.json'),
                     ('audit_result_sha256','AUDIT_RESULT.json')]:
        assert aend[key] == sha(audit/name)
    for record in read(audit/'STARTED.json')['pins'].values():
        path = Path(record['path']).resolve()
        assert path.is_relative_to(ROOT) and 'scratch' not in path.relative_to(ROOT).parts
        assert sha(path) == record['sha256']
    ar = read(audit/'AUDIT_RESULT.json')
    lengths = [98,102,117,101,136,123,118,119]
    phases = [0,1,2,0,1,2,0,1]
    languages = {}
    for language,coverage in [('English',22),('Finnish',19)]:
        name = language.lower()+'_result.json'
        assert sha(producer/name) == end['result_hashes'][name]
        p = read(producer/name)
        a = ar['languages'][language]
        assert p['status'] == 'PASS_EXACT_REPLAY'
        assert len(p['values_by_body']) == len(p['body_results']) == len(a['bodies']) == 8
        assert p['body_lengths'] == lengths and p['phases'] == phases
        assert p['key_characters'] == list(reversed(start['public_targets'][language]['alphabet']))
        assert p['elapsed_seconds'] < start['time_cap_seconds_per_language'] == 55
        assert a['full_exact_match'] and a['target_events'] == p['target_events'] == 914
        assert a['coverage'] == p['observed_identity_count'] == coverage
        assert p['unused_identities'] == 25-coverage and not p['full_25_coverage_required']
        for i,(values,pr,au) in enumerate(zip(p['values_by_body'],p['body_results'],a['bodies'])):
            assert values == pr['values'] and len(values) == lengths[i]
            assert pr['body_index'] == au['body_index'] == i
            assert pr['phase'] == au['phase'] == phases[i]
            assert au['exact_match'] and au['length'] == lengths[i]
            assert au['identity_count'] == pr['observed_identities']
            assert au['target_sha256'] == au['decoded_sha256'] == pr['target_sha256'] == pr['decoded_sha256']
        languages[language] = {'events':914, 'bodies':8, 'observed_identities':coverage,
                               'elapsed_seconds':p['elapsed_seconds'], 'exact_replay':True}
    packing = read(ROOT/'results/recency_packing_design_v1/receipt.json')
    assert sha(ROOT/packing['source']) == packing['source_sha256']
    assert sha(ROOT/packing['result']) == packing['result_sha256']
    assert read(ROOT/packing['result'])['solver_vs_bruteforce_cases'] == 9210
    assert read(ROOT/'results/recency_packing_design_v1/SCOPE_ADDENDUM.json')['actual_eye_bound_computed'] is False
    save('FINAL_REVIEW_RESULT.json', {'status':'PASS_SAVED_ARTIFACT_COMPLETENESS_AND_PIN_AUDIT',
        'languages': languages, 'packing': 'SYNTHETIC_ONLY; complete candidate family required',
        'independence_limit': 'Peer replay reconstructed public normalization but reused the previously independently validated scalar interpreter; this root review verifies completeness and pins without re-encoding or opening corpora.',
        'unknown_key_recovery':False, 'Eye_plaintext':False})
    print(json.dumps({'status':'PASS', 'languages':languages}))


if __name__ == '__main__': main()
