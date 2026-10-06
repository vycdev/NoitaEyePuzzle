"""Preserve this decision-tree checkpoint from explicit files and result directories."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = [
    'README.md', 'data/research-map.json', 'research-map.html',
    'notes/HOLD_ASSIGNMENT_PAIR_BOUND.md', 'notes/SCIENTIFIC_RESEARCH_DIRECTION.md',
    'scripts/homophonic_null_source_screen.py', 'scripts/aki_25cell_source_screen.py',
    'scripts/run_aki_25cell_screen.py', 'scripts/build_research_map.py',
    'web/research-map.js', 'web/research-map.css', 'web/research-map.template.html',
    'tests/test_research_map.cjs',
    'results/null_automaton_checkpoint_v1/preserve.py',
    'results/null_automaton_checkpoint_v1/verify.py',
]
DIRECTORIES = [
    'homophonic_null_screen_controls_v1', 'homophonic_null_screen_review_v1',
    'homophonic_null_screen_independent_v1', 'homophonic_null_eye_screen_v1',
    'hold_cross_length_prices_design_v1', 'hold_cross_length_prices_root_review_v1',
    'hold_nonempty_tangent_controls_v1', 'eye_primary_followup_v1',
    'aki_25cell_design_v1', 'aki_25cell_review_v1', 'aki_25cell_source_controls_v1',
    'aki_25cell_full_source_controls_v1', 'aki_25cell_eye_screen_v1',
    'aki_25cell_eye_screen_v2', 'aki_25cell_independent_screen_v1',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def main():
    write_new('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Preserve original bytes of the explicit null/automaton decision-tree checkpoint',
        'actual_input_access': False, 'files': FILES, 'directories': DIRECTORIES,
        'exclude': ['__pycache__', '*.pyc'],
    })
    paths = set(FILES)
    for name in DIRECTORIES:
        base = ROOT / 'results' / name
        if not base.is_dir():
            raise FileNotFoundError(base)
        paths.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    rows = []
    with tarfile.open(OUT / 'original_bytes.tar', 'x') as archive:
        for name in sorted(paths):
            raw = (ROOT / name).read_bytes()
            archive.add(ROOT / name, arcname=name, recursive=False)
            rows.append({'path': name, 'bytes': len(raw), 'local_sha256': sha(raw),
                         'git_lf_sha256': sha(raw.replace(b'\r\n', b'\n'))})
    with tarfile.open(OUT / 'original_bytes.tar', 'r') as archive:
        assert sorted(archive.getnames()) == sorted(paths)
        for row in rows:
            raw = archive.extractfile(row['path']).read()
            assert sha(raw) == row['local_sha256'] and len(raw) == row['bytes'], row['path']
    write_new('manifest.json', {
        'members': len(rows), 'files': rows,
        'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes()),
    })
    write_new('PRESERVATION_NOTE.json', {
        'policy': 'Frozen worker sources, receipts and failed attempts retain original whitespace and bytes.',
        'git_normalization': 'Manifest records original and Git-LF hashes; tar retains original bytes.',
        'raw_or_private_input_archived': False,
        'known_caveats': [
            'The early Aki control marker has a trailing literal escape and is preserved unchanged.',
            'The source implementation calls itself simplified; register geometry is 9/7/9, not 5-by-5.',
            'Unused Aki v1 menu and earlier wrapper, plus failed pre-input attempts, are preserved.',
            'Neither source screen compares normalized-content hashes absent from the producer receipts.',
        ],
    })
    ledger = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    summary = {
        'status': 'PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS', 'goal_status': 'ACTIVE',
        'tree': {'nodes': len(ledger['nodes']), 'routes': 7, 'scoped_exclusions': 36,
                 'explicit_entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes'])},
        'ui': 'Entry conditions on main forks and child/rule-path transitions; condition search; existing status, evidence, filtering, pins and progress panels retained.',
        'input_scope': 'Extensively reused isolated first eight bodies, 914 events, canonical labels 0..82; initial markers omitted.',
        'one_null_source_screen': {
            'model': 'Exactly one observed global null; all other labels fixed one-character outputs shared across bodies; nonempty complete source windows with at least two distinct emitted characters overall.',
            'menu': 'Two named Kalevala snapshots, letters-only NFC-uppercase-NFC, forward/reversed ciphertext body order.',
            'cases': 4, 'null_candidates_per_case': 83, 'outcome': 'EXHAUSTED_NO_WITNESS',
            'caps_hit': False, 'independent_empty_witness_sets_and_metadata': 'PASS',
            'not_compared': ['per-null diagnostics', 'normalized-content hashes'],
            'comparison': 'results/homophonic_null_screen_independent_v1/COMPARISON_RESULT_FINAL.json',
        },
        'aki_25cell_source_screen': {
            'model': 'Pinned five 25-cell permutations; canonical forward triple digits; distinct arbitrary reset and phase 0/1/2 independently per body; exact injective full-window source match.',
            'menu': 'Two named Kalevala snapshots, letters-only and collapsed-space normalization.',
            'cases': 4, 'body_phase_scans': 96, 'eligible_offsets': 57521904,
            'matches': 0, 'caps_hit': False,
            'independent_comparison': 'All 96 tapes, phase statuses, offset counts, candidate maps, source/input byte identities, normalized lengths, dimensions and settings agree.',
            'not_compared': ['normalized-content hashes absent from producer'],
            'comparison': 'results/aki_25cell_independent_screen_v1/attempt_03/ROOT_COMPARISON.json',
            'controls': 'Both independent 800,000-character plants recover all 24 planted windows including final offset; independent matcher also agrees with 300 tiny direct-oracle cases.',
            'scope_limit': 'Source describes simplified implementation; other register sizes, rules, unknown plaintext and sources remain open.',
        },
        'fixed_hold_tangent_controls': {
            'actual_bound_unchanged': 25, 'support27': 'OPEN',
            'constant_floor_prices': 'Provably dominated before actual application.',
            'strict_tiny_improvements': ['two examples 2 to exact 3', 'all-nonempty example 3 to exact 4'],
            'independent_checks': 'Exact scalar tangent proof checks and exhaustive base permutations for the three strict examples; not a second full priced-DP implementation.',
            'actual_application': False, 'fullsize_benchmark': False,
        },
        'key_or_plaintext': False, 'ninth_or_marker_explanation': False,
        'checks': {'build': 'PASS', 'page_tests': '8 PASS', 'freshness': 'PASS', 'original_archive': 'PASS'},
        'next': 'Maintain all seven routes. Benchmark and independently verify a scalable filler-dependent bound on a full-size known-key plant before any actual price search. Require specified mechanisms and positive controls for other register or unknown-text variants; do not repeat the completed source menus unchanged.',
        'original_byte_members': len(rows),
        'finished_utc': datetime.now(timezone.utc).isoformat(),
    }
    write_new('summary.json', summary)
    print(json.dumps({'status': summary['status'], 'archive_members': len(rows),
                      'archive_bytes': (OUT / 'original_bytes.tar').stat().st_size}))


if __name__ == '__main__':
    main()
