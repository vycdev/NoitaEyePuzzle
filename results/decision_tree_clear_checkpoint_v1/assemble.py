"""Package the accepted results and disclosed limitations of this tree update."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def read(rel):
    return json.loads((ROOT / rel).read_bytes())


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def main():
    pins = [
        ('results/lzw_clear_root_v1/STARTED.json', 'source_sha256', 'results/lzw_clear_root_v1/test.py'),
        ('results/lzw_clear_peer_v1/RESULT_v2.json', 'source_sha256', 'results/lzw_clear_peer_v1/verify.py'),
        ('results/fixed_insertion_rank_graph_v3/STARTED.json', 'runner_sha256', 'results/fixed_insertion_rank_graph_v3/run_controls.py'),
        ('results/fixed_insertion_rank_graph_v3/STARTED.json', 'source_sha256', 'results/fixed_insertion_exact_v2/solver.py'),
    ]
    checks = []
    for receipt, field, source in pins:
        actual = sha(source)
        assert actual == read(receipt)[field].lower(), source
        checks.append({'receipt': receipt, 'source': source, 'sha256': actual})
    clear = read('results/lzw_clear_root_v1/RESULT.json')
    clear_replay = read('results/decision_tree_clear_checkpoint_v1/VERIFY_RESULT.json')
    assert len(clear['cases']) == 332 and all(c['pair_status'] == 'EXCLUDED' for c in clear['cases'])
    assert clear_replay['status'] == 'PASS' and clear_replay['settings_replayed'] == 332
    graph = read('results/fixed_insertion_rank_graph_v3/REPORT.json')
    assert len(graph['summary']) == 12
    graph_review = read('results/fixed_insertion_rank_graph_review_v1/attempt_06/RESULT.json')
    assert graph_review['status'] == 'PASS_INDEPENDENT_SAVED_CONTROL_REVIEW'
    assert graph_review['edge_certificates_checked_exactly'] == 53624
    graph_start = read('results/fixed_insertion_rank_graph_review_v1/attempt_06/STARTED.json')
    for name, expected in graph_start['pins'].items():
        base = 'results/fixed_insertion_rank_graph_review_v1/attempt_06/' if name == graph_start['source'] else 'results/fixed_insertion_rank_graph_v3/'
        assert sha(base + name) == expected.lower(), name
    ledger = read('data/research-map.json')
    by_id = {n['id']: n for n in ledger['nodes']}
    assert by_id['lzw-single-clear-label-screen']['status'] == 'excluded'
    assert by_id['lzw-hidden-resets']['status'] == by_id['fixed-depth-insertion-deck']['status'] == 'open'
    assert by_id['fixed-insertion-rank-graph-calibration']['status'] == 'calibration'
    summary = {
        'status': 'VERIFIED_SCOPED_RESEARCH_PROGRESS', 'goal': 'ACTIVE_UNSOLVED',
        'utc': datetime.now(timezone.utc).isoformat(),
        'clear_model': {
            'verdict': 'All 83 single fixed observed CLEAR labels excluded',
            'settings': 332, 'directions': ['forward', 'reverse'], 'hidden_initial_data_codes': [0, 1],
            'assumptions': 'Canonical greedy always-growing LZW data dictionary; injective fixed data-index labeling; one CLEAR symbol resets to common initial dictionary and emits nothing; no other controls, freeze, eviction, reuse or hidden internal resets. Markers omitted; no retained EOF.',
            'proof': 'Every repeated directed pair requires CLEAR in its inclusive spanning window. Four windows suffice to leave no candidate label. Minimum among the seven saved windows is four in each direction.',
            'certificate_intersection_sizes': [83, 24, 6, 1, 0],
            'controls': read('results/lzw_clear_root_v1/CONTROLS_RESULT.json'),
            'reproduction': 'Different interval implementation agrees on all 332 settings; separate root arithmetic replay reconstructs saved positions, checks every window and enumerates all 99 subsets through cardinality four in each direction.',
            'scope': 'First eight bodies already reused; no solution, no language inference, no new ninth-body or private-fixture access.'
        },
        'rank_graph': {
            'verdict': 'Calibration only; no actual screen warranted at intended inventories',
            'generated_cases': 12, 'bodies_per_case': 8, 'events_per_case': 914,
            'plant_inventories': [20, 20, 26, 26, 30, 30],
            'plant_clique_lower_bounds': [10, 9, 9, 9, 8, 10],
            'null_clique_lower_bounds': [11, 11, 13, 11, 12, 12],
            'separate_saved_control_verification': {key: graph_review[key] for key in [
                'status', 'controls', 'positive_replayed_events', 'all_control_event_rows_reconstructed',
                'edge_certificates_checked_exactly', 'reported_cliques_checked']},
            'decision': 'Every null lower bound remains below 20, so no null is rejected at inventory 20, 26 or 30. Require stronger calibrated constraints before testing Eye data.',
            'limits': 'Greedy cliques are valid lower bounds, not maximum cliques or exact inventory values. Sample score separation alone is not a sound exclusion criterion.'
        },
        'provenance_disclosures': [
            'CLEAR peer saw a root-result prefix before its own verdict: independent implementation/reproduction, not blinded verification.',
            'CLEAR peer v1/v2 source files were overwritten; only their original hashes and attempt receipts remain. Peer v3 had a pre-input STARTED but no pre-input EXECUTION; later execution summaries are post-hoc. See RETENTION_ERRATUM.json.',
            'Graph v1 used two bodies instead of eight; v2 m30 plants actually used 26 symbols and omitted a pre-generation runner pin. An in-place corrected rerun was interrupted, original v2 outputs and runner restored to recorded hashes, and the correct experiment performed in fresh v3.',
            'Design-stage 780 grouped-segment comparisons were not the claimed arbitrary bound-vector oracle. Root separately tested all 3,905 abstract bound vectors; design erratum preserved.',
            'Archive preserves the original bytes presently available, including corrections and failures; it cannot recover overwritten peer v1/v2 source bytes.'
        ],
        'page': {'file': 'research-map.html', 'nodes': len(ledger['nodes']),
                 'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
                 'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
                 'features': ['step-by-step property path', 'full tree', 'cumulative rules', 'entry conditions',
                              'status guidance', 'evidence links', 'revisit conditions', 'search and local pins']},
        'source_pins_verified': checks,
        'official_operation_references': [
            {'url': 'https://go.dev/src/compress/lzw/reader.go', 'use': 'Primary example of dictionary CLEAR operation; the tested generic stream does not claim to be this byte format.'},
            {'url': 'https://go.dev/src/compress/lzw/writer.go', 'use': 'Primary greedy encoder with CLEAR; finite-table details are not imported into the tested always-growing model.'}
        ]
    }
    save('RESULT.json', summary)
    save('SOURCE_AND_PAGE_VERIFICATION.json', {'status': 'PASS', 'source_pins': checks,
        'page': summary['page'], 'hashes': {p: sha(p) for p in ['data/research-map.json', 'research-map.html', 'README.md']},
        'existing_tests': 'All 10 existing ledger and DOM-interaction tests passed during this turn. Static build validation checks node scope, reachability and evidence paths. No GUI opened.'})
    print(json.dumps({'status': 'PACKAGED', 'page': summary['page']}))


if __name__ == '__main__':
    main()
