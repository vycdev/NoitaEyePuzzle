"""Preserve this explicitly bounded research checkpoint without reading raw inputs."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = [
    'README.md', 'notes/HOMOPHONES.md', 'notes/SCIENTIFIC_RESEARCH_DIRECTION.md',
    'data/research-map.json', 'research-map.html', 'web/research-map.js',
    'tests/test_research_map.cjs', 'scripts/cyclic_pool_pair_bound.py',
    'results/cyclic_pool_checkpoint_v1/preserve.py',
    'results/cyclic_pool_checkpoint_v1/verify.py',
]
DIRECTORIES = [
    'cyclic_pool_design_review_v1', 'cyclic_pool_pair_actual_v1',
    'cyclic_pool_pair_controls_v1', 'cyclic_pool_pair_independent_v1',
    'cyclic_pool_source_review_v1', 'primary_mechanism_refresh_v2',
    'variable_unit_next_constraint_v1', 'variable_unit_next_constraint_review_v1',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def main():
    write_new('STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Archive exact bytes of the explicitly listed checkpoint paths.',
        'files': FILES, 'directories': DIRECTORIES,
        'exclude': ['__pycache__', '*.pyc'], 'actual_input_access': False,
    })
    paths = set(FILES)
    for name in DIRECTORIES:
        base = ROOT / 'results' / name
        assert base.is_dir(), name
        paths.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    rows = []
    with tarfile.open(OUT / 'original_bytes.tar', 'x') as archive:
        for name in sorted(paths):
            raw = (ROOT / name).read_bytes()
            archive.add(ROOT / name, arcname=name, recursive=False)
            rows.append({'path': name, 'bytes': len(raw), 'local_sha256': sha(raw),
                         'git_lf_sha256': sha(raw.replace(b'\r\n', b'\n'))})
    with tarfile.open(OUT / 'original_bytes.tar') as archive:
        assert sorted(archive.getnames()) == sorted(paths)
        for row in rows:
            assert sha(archive.extractfile(row['path']).read()) == row['local_sha256']
    write_new('manifest.json', {'members': len(rows), 'files': rows,
        'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes())})
    write_new('PRESERVATION_NOTE.json', {
        'original_bytes': 'Archive retains the current bytes before Git line-ending normalization.',
        'raw_or_private_input_archived': False,
        'caveats': [
            'Both cyclic-pool preregistrations say 3321 pairs; exclusive addenda correct this to 3403. Both frozen implementations enumerate all 3403 pairs.',
            'Root saw independent completion after freezing its algorithm and before its own execution; disclosed before execution, with frozen source unchanged.',
            'Independent graph comparison required schema/path repairs; failed attempts and frozen retry sources are retained.',
            'The variable-unit control harness required an assertion repair; failed and superseded named versions remain recorded. Positive-plant node counts did not improve.',
            'The public-source follow-up uses a mutable main-branch URL, not a pinned revision. No external mechanism was executed.',
        ],
    })
    ledger = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    actual = json.loads((ROOT / 'results/cyclic_pool_pair_actual_v1/ROOT_ACCEPTANCE.json').read_bytes())
    assert actual['status'] == 'PASS_INDEPENDENTLY_VERIFIED'
    write_new('summary.json', {
        'status': 'PROGRESS_UNSOLVED', 'goal_status': 'ACTIVE',
        'previous_goal_turn': 'PROGRESS',
        'tree': {'nodes': len(ledger['nodes']),
                 'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
                 'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
                 'explicit_entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes'])},
        'cyclic_pool_test': {
            'model': 'Disjoint shared pools; exactly one cyclic advance per class occurrence; order and phase may differ per body.',
            'input': 'Reused first eight canonical bodies, initial markers omitted.',
            'events': 914, 'labels': 83, 'pairs_checked': 3403,
            'compatible_pairs': 10, 'required_pools_at_least': 78,
            'selected_pair_witnesses': 3003, 'exclusion': 'At most 77 pools under the declared model only.',
            'independent_comparison': actual['comparison_path'],
            'optimality_claimed': False, 'no_plaintext_equalities_required': True,
            'body_reversal_invariant': True,
        },
        'variable_string_prune': {
            'status': 'SOUND_SYNTHETIC_ONLY', 'tiny_cases': 180,
            'synthetic_full_size_plants': 3, 'nodes_unchanged': [1196, 4771, 1346],
            'speedup_demonstrated': False, 'actual_run': False,
            'previous_capped_source_menu': 'INCONCLUSIVE',
        },
        'page_navigation': 'Filtered expansion/collapse preserves the query and status selection; controlled lists have accessible IDs.',
        'primary_source_refresh': 'Bounded inspection found no verified all-nine decoder; source-only ARX example is a stationary byte map.',
        'key_or_plaintext': False, 'ninth_or_marker_explanation': False,
        'checks': {'page_build': 'PASS', 'page_tests': '8 PASS', 'page_freshness': 'PASS', 'original_archive': 'PASS'},
        'archive_members': len(rows), 'utc': datetime.now(timezone.utc).isoformat(),
        'next': 'Keep general homophones and other routes open. Avoid the excluded small cyclic-pool variant and repeated capped source menus without new capability. Require a distinct prediction for another selection rule or framing.',
    })
    print(json.dumps({'status': 'PROGRESS_UNSOLVED', 'archive_members': len(rows),
                      'archive_bytes': (OUT / 'original_bytes.tar').stat().st_size}))


if __name__ == '__main__':
    main()
