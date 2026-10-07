"""Confirm the independent audit against every frozen producer candidate."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PEER = ROOT / 'results/eye_context_audit_v1'
TRIAL = ROOT / 'results/eye_context_exploration_v1'
PEER_PINS = {
    'FULL_AUDIT_REPLAY_V5.json': 'd3f56e9ab60ea70157a042390ce8607c06d8355de6e7fc778a3b0d096238392c',
    'REVIEW_RESULT.json': '1fbe2b4c0a46d850349bea4e3f532dd97f5249b8d3cfb3afa8bf632aa0c4e193',
    'audit_candidates.py': '5ab3bd993f99540d517beab461e857592c5add0b4b979f1f2e2c96ed0b31ca26',
    'verify_audit_v5.py': '087a9cf8d9b075cc30aa264fc72462587c7f156e8d25a547baa9114fcdd6d816',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def get(path):
    return json.loads(path.read_bytes())


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def violations(rows, mapping):
    count = 0
    for _, labels in rows:
        projections = defaultdict(list)
        for label in labels:
            projections[mapping[label]].append(label)
        count += sum(a == b for projected in projections.values() for a, b in zip(projected, projected[1:]))
    return count


def main():
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    digests = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, re.M)
    assert len(digests) == 1
    save('REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__)), 'expected_actual_sha256': digests[0],
        'peer_pins_from_completion_message': PEER_PINS,
        'menu': 'Check all source/output pins, all 180 maps, full independent scores, root projected recency, all complete body decodes and exact reported-score tie order. Confirm null legal winners, conditional shuffle checks and unchanged failed recovery gate. No optimization or new raw/ninth input.',
        'qualitative_scope': 'Root already inspected all sixteen selected actual bodies. Record no verified whole-message interpretation; never select by isolated words.'})
    save('REVIEW_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    for relative, expected in PEER_PINS.items():
        assert sha(PEER / relative) == expected, relative
    producer_pins = get(OUT / 'OUTPUT_PINS.json')
    for relative, expected in producer_pins.items():
        assert sha(ROOT / relative) == expected, relative
    started = get(TRIAL / 'STARTED.json')
    assert started['expected_actual_sha256'] == digests[0]
    for relative, expected in started['pins'].items():
        assert sha(ROOT / relative) == expected, relative
    peer = get(PEER / 'REVIEW_RESULT.json')
    details = get(PEER / 'VERIFICATION_V5.json')
    assert details['review_result'] == peer
    assert peer['status'] == 'PASS' and peer['candidate_record_count'] == 180
    assert peer['natural_text_exact_recovery_gate'] == 'FAILED_UNCHANGED'
    assert all(r['marginals_and_no_adjacent_pass'] and r['rng_replay_matches'] for r in peer['shuffle_checks'])
    datasets = get(TRIAL / 'DATASETS.json')['datasets']
    exported = get(OUT / 'CANDIDATES.json')['cases']
    audited = get(PEER / 'FULL_AUDIT_REPLAY_V5.json')['records']
    assert [r['case_id'] for r in exported] == [r['case_id'] for r in audited] == started['cases']
    records, checked, max_difference = [], 0, 0.0
    for case, independent in zip(exported, audited):
        saved = get(TRIAL / case['case_id'] / 'RESULT.json')
        rows = datasets[case['dataset']]['body_rows']
        assert [name for name, _ in rows] == started['body_names']
        assert [len(labels) for _, labels in rows] == started['body_lengths']
        lookup = {r['id']: r for r in independent['candidates']}
        assert len(lookup) == len(case['candidates']) == 30
        for row in case['candidates']:
            other = lookup[row['id']]
            assert row['map'] == other['map']
            difference = abs(row['score'] - other['full_body_reset_score_nats'])
            max_difference = max(difference, max_difference)
            assert difference <= 1e-8
            count = violations(rows, row['map'])
            assert count == other['recency_violation_count']
            assert row['legal'] == other['physical_recency_legal'] == (count == 0)
            decoded = [[name, ''.join(saved['alphabet'][row['map'][v]] for v in labels)] for name, labels in rows]
            assert decoded == [[b['name'], b['decoded']] for b in other['complete_bodies']]
            checked += 1
        key = lambda row: (-row['score'], tuple(row['map']), row['id'])
        winner = min(case['candidates'], key=key)
        assert saved['best_unconstrained'] == winner
        legal = [row for row in case['candidates'] if row['legal']]
        assert not legal and saved['best_legal'] is None
        full = lookup[winner['id']]
        assert saved['best_unconstrained_decoded_bodies'] == [[b['name'], b['decoded']] for b in full['complete_bodies']]
        assert violations(rows, [0] * 83) == 0
        records.append({'case_id': case['case_id'], 'candidate_count': len(case['candidates']),
            'winner_score': full['full_body_reset_score_nats'], 'winner_violations': full['recency_violation_count'],
            'legal_candidates': 0, 'constant_map_is_legal': True})
    save('REVIEW_RESULT.json', {
        'status': 'PASS_PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS',
        'goal_status': 'ACTIVE', 'eye_solution': False,
        'candidate_records_checked': checked, 'producer_output_pins_checked': len(producer_pins),
        'producer_dependency_pins_checked': len(started['pins']), 'peer_pins_checked': len(PEER_PINS),
        'maximum_score_difference': max_difference, 'cases': records,
        'exact_reported_score_map_id_selection_matches': True,
        'conditional_shuffle_invariants_and_rng_replay': 'PASS',
        'natural_text_exact_recovery_gate': 'FAILED_UNCHANGED',
        'complete_actual_output_inspection': 'All eight selected English outputs and all eight selected Finnish outputs were inspected, without dropping prefixes or selecting fragments. No coherent complete interpretation, fixed legal key, or Eye plaintext is verified. Wrong-language or non-text interpretations are not ruled out.',
        'interpretation': 'No legal finalist is a failure of the finite search to produce a useful key, not an execution error or UNSAT. The constant map is legal in every dataset; this was not a language solution and was not added post hoc to the frozen finalist pool.',
        'controls': 'Generated component-move controls pass, including an implemented local trap escape. They do not pass natural-text recovery. Two shuffled comparisons are descriptive only; differing repeated prefixes and other order structure can affect scores.',
        'scope': 'All first-eight bodies repeatedly reused; initial markers omitted. No raw/ninth input read. Public background is not claimed to leave the ninth statistically untouched. No language, script or cipher-family exclusion.',
        'attempt_history': 'Independent verifier v2-v4 failed on marker/self-path bookkeeping before candidate or dataset reads. Frozen sources and failure receipts are preserved. v5 is authoritative; a separate peer addendum clarifies wording and tie-check scope.',
        'next': 'Stop this exact search menu. Specify a materially different initialization or coordinated exploration that reaches useful legal maps, and independent evidence for ambiguous text selection, before a fresh fixed recovery test. Keep unrelated routes open.'
    })
    print(json.dumps({'status': 'PASS', 'candidates': checked, 'max_score_difference': max_difference,
                      'winner_violations': [r['winner_violations'] for r in records], 'goal_status': 'ACTIVE'}))


if __name__ == '__main__':
    main()
