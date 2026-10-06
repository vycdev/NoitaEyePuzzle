"""Preserve explicit native-recovery and priced-bound checkpoint artifacts."""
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
    'scripts/aki_native_language_trial.py', 'scripts/aki_substitution_calibration.py',
    'scripts/aki_substitution_calibration_v2.py', 'scripts/aki_substitution_calibration_v3.py',
    'scripts/aki_substitution_calibration_v4.py', 'scripts/bijective25_anneal.cpp',
    'scripts/hold_priced_bound.py', 'scripts/hold_priced_bound_v2.py',
    'scripts/hold_priced_bound_v3.py', 'scripts/hold_priced_bound_v4.py',
    'scripts/build_research_map.py', 'web/research-map.js', 'web/research-map.css',
    'web/research-map.template.html', 'tests/test_research_map.cjs',
    'results/native_recovery_checkpoint_v1/preserve.py',
    'results/native_recovery_checkpoint_v1/verify.py',
]
DIRECTORIES = [
    'aki_native_eye_review_v1', 'aki_native_eye_saved_review_v1',
    'aki_native_eye_trial_v1', 'aki_native_eye_trial_v2',
    'aki_native_language_controls_v1', 'aki_native_language_review_v1',
    'aki_trigram_quotient_independent_v1', 'aki_trigram_quotient_v1',
    'aki_unknown_text_design_v1', 'hold_integer_occupancy_controls_v1',
    'hold_priced_independent_v1', 'hold_priced_scalable_v1',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def main():
    write_new('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Preserve exact current bytes of the explicitly listed checkpoint files',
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
        'policy': 'Preserve current original bytes, frozen snapshots where present, receipts and failed attempts without whitespace repair.',
        'git_normalization': 'Manifest records original and Git-LF hashes; tar preserves original bytes.',
        'raw_or_private_input_archived': False,
        'known_caveats': [
            'Early priced-bound sources were revised during development and source pins invalidated; not every superseded source has a separate frozen snapshot. Failed receipts are retained, not promoted to valid completions.',
            'The original native Eye v1 menu was never executed; v2 repairs the audit-result gate before input access.',
            'Earlier Python synthetic failures, public-text timeouts, and native tuning are preserved; the algorithm was not selected blindly.',
            'Native build source and compiler/binary identity metadata are preserved; the ignored scratch executable is not archived.',
            'Saved actual candidate outputs and register tapes are derived data, not verified plaintext. The extensively reused first eight are not blind research data.',
            'Independent native audits replay saved artifacts and interface checks but do not rebuild the language models or independently rerun the optimizers.',
        ],
    })
    ledger = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    summary = {
        'status': 'PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS', 'goal_status': 'ACTIVE',
        'tree': {'nodes': len(ledger['nodes']),
                 'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
                 'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
                 'explicit_entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes'])},
        'ui': 'Four additional rule branches; existing offline search, filters, pins, evidence, next-action and history panels retained.',
        'hold_price_bound': {
            'scope': 'Synthetic only; actual fixed-hold bound remains 25 and support 27 remains open.',
            'tiny_implementation_comparisons': 126, 'independent_price_vectors': 90,
            'fullsize': {'events': 906, 'labels': 82, 'known_support': 27,
                         'old_individual_bound': 18, 'unpriced_group_bound': 20,
                         'heterogeneous_price_bound': 5, 'combined_bound': 20,
                         'elapsed_seconds': 38.484},
            'uniform_prices': 'Cancel and cannot improve the baseline.',
            'fullsize_audit': 'Source and saved result review, no independent fullsize rerun.',
        },
        'integer_occupancy': {
            'formula': 'U >= 2*(q*I-M)/(q*(q+1)) for integer q>=1',
            'scalar_checks': 50624, 'independent_occupancy_vectors': 3905,
            'strict_scalar': {'old': 10, 'new': 11, 'realized_union': 11},
            'small_schedules': 60, 'improved_group_cells': 0, 'improved_global_bounds': 0,
            'actual_application': False,
        },
        'aki_trigram_algebra': {
            'independent_counts': 'PASS', 'all125_unique_permutations': 86,
            'prefix83_unique_permutations': 68, 'all125_tap_reachability': [25, 25],
            'prefix83_tap_reachability': [24, 23], 'actual_input_access': False,
        },
        'native_calibration': {
            'positive_plants': 2, 'events_per_plant': 914,
            'full_plaintext_recoveries': 2, 'heldout_characters_correct_each': '228/228',
            'heldout_bodies_exact_each': '2/2', 'used_labels_english_finnish': [23, 18],
            'all_used_mappings_correct': True,
            'limits': 'Artificial EN/FI 25-character subsets; full125 trigram encoding; unused reset slots underdetermined. Prior failed algorithms informed tuning.',
            'shuffled_fit_heldout_matches': ['21/228', '18/228'],
            'independent_saved_replay': 'PASS; no independent language-model rebuild.',
        },
        'native_eye_trial': {
            'input': 'Extensively reused first eight bodies, 914 events, markers omitted.',
            'cases': 6, 'menu': 'Two fixed 25-character alphabets times three common phases; one shared distinct reset.',
            'fit_events': 677, 'withheld_from_fit_events': 237,
            'complete_cases': 6, 'caps_hit': False, 'inspected_complete_outputs': 48,
            'verified_plaintexts': 0, 'outcome': 'INCONCLUSIVE, not a family or language exclusion.',
            'independent_audit': 'All key bijections and 48 saved tape/text outputs verified; tapes match prior named phase result. No optimizer rerun, model rebuild or fresh ciphertext re-encoding.',
            'review': 'results/aki_native_eye_saved_review_v1/attempt_02/review.json',
        },
        'key_or_plaintext': False, 'ninth_or_marker_explanation': False,
        'checks': {'build': 'PASS', 'page_tests': '8 PASS', 'freshness': 'PASS', 'original_archive': 'PASS'},
        'next': 'Keep all seven routes visible. Require a fullsize price improvement before actual hold-price search. For register language work, address plant difficulty/domain mismatch or supply a new structural prediction before repeating actual heuristic menus.',
        'original_byte_members': len(rows),
        'finished_utc': datetime.now(timezone.utc).isoformat(),
    }
    write_new('summary.json', summary)
    print(json.dumps({'status': summary['status'], 'archive_members': len(rows),
                      'archive_bytes': (OUT / 'original_bytes.tar').stat().st_size}))


if __name__ == '__main__':
    main()
