"""Check independent review pins and compare every post-selection metric."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PEER = ROOT / 'results/context_trial_audit_v1'
TRIAL = ROOT / 'results/context_search_trial_v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def main():
    pairs = [('audit_attempt02.py', 'FROZEN_PINS_attempt02.json'),
             ('soft_audit_attempt03.py', 'FROZEN_SOFT_PINS_attempt03.json'),
             ('soft_score_supplement.py', 'FROZEN_SOFT_SCORE_PINS.json'),
             ('combined_audit_attempt03.py', 'FROZEN_COMBINED_PINS_attempt03.json')]
    pins_checked = 0
    for source, marker in pairs:
        pins = read(PEER / marker)
        assert sha((PEER / source).read_bytes()) == pins['source_sha256'], source
        pins_checked += 1
        for name, expected in pins.get('inputs', {}).items():
            assert sha((ROOT / name).read_bytes()) == expected, name
            pins_checked += 1
        for language, expected in pins.get('models', {}).items():
            assert sha((TRIAL / (language + '.ngram.json.gz')).read_bytes()) == expected
            pins_checked += 1
        for case, expected in pins.get('candidates', {}).items():
            filename = TRIAL / ('context_candidate_' + case + '.json') if source.startswith('audit_') else TRIAL / 'combined' / ('candidate_' + case + '.json')
            assert sha(filename.read_bytes()) == expected
            pins_checked += 1
    combined_pins = read(PEER / 'FROZEN_COMBINED_PINS_attempt03.json')
    for name, field in [('SOLVER_INPUT.json', 'fixture_sha256'), ('CONSTRUCTED_TRUTH.json', 'truth_sha256'),
                        ('SELECTION.json', 'selection_sha256'), ('EVALUATION_RESULT.json', 'evaluation_sha256')]:
        assert sha((TRIAL / name).read_bytes()) == combined_pins[field]
        pins_checked += 1
    combined = read(PEER / 'COMBINED_TRUTH_AUDIT_attempt03.json')
    assert combined['pinned_inputs_verified'] and combined['row_count'] == 28
    evaluation = read(TRIAL / 'EVALUATION_RESULT.json')
    root_rows = {(r['case_id'], r['method']): r for r in evaluation['rows']}
    rows_checked, finalists = 0, 0
    for case in combined['cases']:
        assert case['max_finalist_score_abs_diff'] < 1e-8
        assert not case['finalist_physics_mismatches']
        assert case['true_map_physical_violations'] == 0
        assert case['best_saved_finalist_reproduced'] and case['best_legal_saved_finalist_reproduced']
        finalists += case['finalist_count']
        for row in case['selected_rows']:
            original = root_rows[(case['case_id'], row['method'])]
            rows_checked += 1
            if original['status'] == 'NO_LEGAL_CANDIDATE':
                assert row['status'] == 'NO_LEGAL_CANDIDATE'
                continue
            for a, b in [('characters_correct', 'characters_correct_of_914'),
                         ('key_entries_correct', 'key_entries_correct_of_83'),
                         ('exact_bodies', 'body_exact_count_of_8'), ('violations', 'physical_violation_count')]:
                assert original[a] == row[b], (case['case_id'], row['method'], a)
            assert original['decoded_bodies'] == row['decoded_bodies']
            if original['objective'] == 'context':
                assert abs(original['selected_score'] - row['context_score']) < 1e-8
                assert abs(original['true_key_score'] - row['true_map_context_score']) < 1e-8
    assert rows_checked == 28 and finalists == 59
    soft = read(PEER / 'SOFT_AUDIT_RESULT_attempt03.json')
    supplement = read(PEER / 'SOFT_SCORE_SUPPLEMENT.json')
    maps_checked = 0
    for case, score in zip(soft['cases'], supplement['cases']):
        assert case['case_id'] == score['case_id']
        assert case['max_quad_abs_diff'] < 1e-8 and not case['physical_count_mismatches']
        assert case['reported_best_unrestricted_matches_restart_extremum'] and case['reported_best_legal_matches_restart_extremum']
        assert score['max_score_abs_diff'] < 1e-8 and score['max_entropy_abs_diff'] < 1e-12
        assert not score['count_vector_mismatches']
        maps_checked += len(score['records'])
    result = {
        'status': 'PASS', 'verified_source_and_input_pins': pins_checked,
        'independent_selected_recovery_rows': rows_checked, 'combined_finalists_scored': finalists,
        'soft_records_with_independent_full_objective': maps_checked,
        'combined_truth_review_sha256': sha((PEER / 'COMBINED_TRUTH_AUDIT_attempt03.json').read_bytes()),
        'source_preservation_erratum': read(PEER / 'ERRATA.json'),
        'correction_to_root_review_wording': 'The original failed independent audit source was changed after pinning and its exact executed version was not preserved. Later authoritative audit sources match their own pins. Original failed soft-native sources and binaries do match their pins.',
        'scope': 'Independent post-selection audit, not a blind experimental replication. Full objective checks supplement the earlier quad-only soft audit. No Eye input or ninth access.',
    }
    with (OUT / 'PEER_CONFIRMATION.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ['source_preservation_erratum', 'correction_to_root_review_wording', 'scope']}))


if __name__ == '__main__':
    main()
