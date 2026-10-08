"""Record the accepted conclusions, source pins and limits of this checkpoint."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def read(rel):
    return json.loads((ROOT / rel).read_bytes())


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    verification = read('results/joint_constraints_checkpoint_v1/VERIFICATION.json')
    assert verification['status'] == 'PASS'
    actual = read('results/insertion_side_eye_exploration_v1/RESULT.json')
    peer = read('results/insertion_side_search_review_v1/attempt_06/RESULT.json')
    assert peer['status'] == 'PASS'
    assert actual['repeated_event_count'] == peer['repeated_event_rows_reconstructed'] == 419
    assert actual['coefficient_rows'] == peer['distinct_coefficient_rows_reconstructed'] == 406
    pins = read('results/insertion_side_eye_exploration_v1/STARTED.json')['pins']
    for rel, expected in pins.items():
        assert sha(ROOT / rel) == expected
    for folder in ['insertion_prospective_side_v1', 'insertion_fullcoverage_side_v1']:
        pinned = read('results/' + folder + '/STARTED.json')['pins']
        source_files = {'run.py': ROOT / 'results' / folder / 'run.py',
                        'search.cpp': ROOT / 'results/insertion_support_search_v3/search.cpp',
                        'search.exe': ROOT / 'results/insertion_support_search_v3/search.exe',
                        'solver.py': ROOT / 'results/fixed_insertion_exact_v2/solver.py'}
        for name, path in source_files.items():
            assert sha(path) == pinned[name]
    tiny = read('results/insertion_joint_gate_v1/attempt_02/RESULT.json')
    assert tiny['case_count'] == 64 and tiny['strict_gain_count'] == 10
    accepted = {'status': 'VERIFIED_RESEARCH_PROGRESS', 'goal': 'ACTIVE_UNSOLVED',
        'previous_goal_turn': 'PROGRESS: scoped CLEAR exclusion and graph calibration committed as184936b',
        'actual_search': {'scope': 'Reused first-eight bodies, omitted markers, forward only, common reset, fixed insertion depth41',
                          'cases': [{k: c[k] for k in ['inventory', 'seed', 'support', 'uncovered_rows', 'status']} for c in actual['cases']],
                          'eligible_events': 419, 'unique_rank_forms': 406,
                          'verification': 'Independent saved-input reconstruction and rank-selection replay matches every coefficient row and event; all source/executable pins checked.',
                          'conclusion': 'No candidate palette found. All3 are UNKNOWN; no exclusion, recovered plaintext, full key or ninth-message inference.'},
        'method_progress': {
            'graph_ceiling': verification['graph_coloring'],
            'exact_joint_gain': {'controls': 64, 'strict_gains': 10, 'sizes': [5, 7], 'comparison': 'exact graph chromatic number2 versus shared-side rank minimum3'},
            'unknown_side_search': {'old_objective': 'Support-only optimizer failed on3 reused plants; smoother top-m objective recovered all repeated ranks on all3 reused plants, though one side assignment differed in unobservable bits.',
                                    'fresh_uniform_menu': {'exact_repeated_rank_cases': 4, 'plants': 6, 'full83coverage_cases': 0},
                                    'endpoint_key_menu': {'exact_repeated_rank_cases': 4, 'plants': 6, 'full83coverage_cases': 2, 'exact_among_full83': 2},
                                    'scope': 'Supplied inventory and fixed depth41. First-occurrence order and complete plaintext/key remain unresolved. Null heuristic failures are not exclusions.'},
            'rank_span': verification['rank_span'],
            'canonical_lzw': verification['canonical_lzw'],
            'lzw_witness': 'Available codes[0,1,0,3] with two single-character seeds have no repeated pair but decode to01010 and greedily reencode as[0,1,2,0]. Phrase-extension uniqueness is strictly stronger for a fixed index map. Unknown index mapping remains unresolved.'},
        'corrections_and_limits': [
            'Playfair alphabet capacity and fixed-width overlap ideas were duplicates; no new exclusion is credited.',
            'The initial25-node full-size joint DFS cannot reach82 decisions; its UNKNOWN outcomes establish no recovery capability. Tiny exhaustive joint comparisons supply the valid gain.',
            'The first dictionary report considered decoder acceptance only and was too broad; canonical phrase-extension novelty corrects it. Errata and failed attempts are preserved.',
            'The first prospective side report had an erroneous event-rank metric; post-selection corrections and root scalar literal replay establish the published4/6 count. Source and selections were not changed.',
            'All83cards in a model do not imply all83labels appear in a generated message. Coverage is now reported separately.',
            'First native compilation failed on a sandbox temporary-object rename; the same algorithm succeeded in a fresh attempt with a workspace-local compiler temporary directory.',
            'One shell preparation command failed before execution. Successful v3 preparation is saved as prepare_support_v3.py.',
            'Heuristic searches do not prove minima or exclusions. No actual ninth message or private fixture was accessed.'
        ],
        'next_actions': [
            'Add first-occurrence order and endpoint-rank constraints to a complete witness recovery method.',
            'Calibrate a search that can vary insertion depth before testing that wider model; do not repeat the same fixed-depth search unchanged.',
            'Use canonical dictionary phrase uniqueness when testing a separately specified reset or frozen-table model.'
        ]}
    save('RESULT.json', accepted)
    ledger = read('data/research-map.json')
    save('SOURCE_AND_PAGE_VERIFICATION.json', {'status': 'PASS', 'actual_source_pins': pins,
        'prospective_source_and_binary_pins_match': True,
        'page_hashes': {p: sha(ROOT / p) for p in ['README.md', 'data/research-map.json', 'research-map.html']},
        'nodes': len(ledger['nodes']), 'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
        'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
        'tests': '10 existing ledger/DOM-interaction tests pass; static page build and --check pass. No GUI used.'})
    print(json.dumps({'status': 'PACKAGED', 'goal': accepted['goal'], 'actual_cases': accepted['actual_search']['cases']}))


if __name__ == '__main__':
    main()
