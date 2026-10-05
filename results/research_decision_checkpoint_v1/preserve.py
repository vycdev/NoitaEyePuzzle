"""Preserve the original bytes of this explicit decision-map checkpoint."""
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
    'scripts/build_research_map.py', 'scripts/hold_occupant_bound.py',
    'tests/test_research_map.cjs', 'web/research-map.css', 'web/research-map.js',
    'web/research-map.template.html', 'results/research_decision_checkpoint_v1/preserve.py',
]
DIRECTORIES = [
    'hold_all_label_incidence_design_v1', 'hold_common_prefix_normalization_v1',
    'hold_common_prefix_source_review_v1', 'hold_global_matching_design_v1',
    'hold_occupant_controls_v1', 'hold_occupant_physical_v1',
    'wheel_reading_spec_review_v1',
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
        'purpose': 'Original-byte archive of explicit new map, source and research artifacts',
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
        if sorted(archive.getnames()) != sorted(paths):
            raise ValueError('Archive membership mismatch')
        for row in rows:
            raw = archive.extractfile(row['path']).read()
            if sha(raw) != row['local_sha256'] or len(raw) != row['bytes']:
                raise ValueError('Archive bytes mismatch: ' + row['path'])
    write_new('manifest.json', {
        'members': len(rows), 'files': rows,
        'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes()),
    })
    write_new('PRESERVATION_NOTE.json', {
        'policy': 'Frozen worker receipts and failures retain original whitespace and bytes.',
        'git_normalization': 'Text blobs may normalize CRLF to LF. Manifest records both hashes; tar retains originals.',
        'private_or_actual_input_archived': False,
    })
    write_new('summary.json', {
        'status': 'PROGRESS_UNSOLVED', 'goal_status': 'ACTIVE',
        'tree': {'nodes': 89, 'routes': 7, 'scoped_exclusions': 32},
        'page_changes': ['Visible child rules', 'Status-specific decision actions',
                         'Latest saved progress', 'Notice and reveal action for filtered selection'],
        'all_occupant_bound': {
            'scope': 'Synthetic only', 'independent_small_cases': 36,
            'singleton_comparison': [8, 12], 'non_singleton_cycle_comparison': [3, 4],
            'physical_comparisons': [[20, 22, 27], [20, 23, 27]],
            'limitation': 'Distinct fillers within each cycle; filler reuse allowed between cycles.',
            'physical_audit_scope': 'Source review confirms recurrence and comparisons. Wrapper trusts hash-pinned stored frames; exact tiny bound audit is independent.',
        },
        'prefix_normalization': {
            'scope': 'Independent algebra/source review plus four forward and four converse synthetic controls; no actual applicability check.',
            'property': 'A shared first emitted card under common reset and fixed hold yields an equivalent suffix model with that known held label.',
            'review_correction': 'Unequal first outputs necessarily produce unequal post-event decks at the common hold.',
        },
        'deferred': {
            'incidence_only': 'Dimensional ceiling 19 cannot improve the established actual bound 20; no Eye run.',
            'dynamic_wheel_reading': 'Transition, reset and emission rules missing; no unique finite test or exclusion.',
        },
        'checks': {'build': 'PASS', 'freshness': 'PASS', 'page_tests': '8 PASS', 'original_archive': 'PASS'},
        'original_byte_members': len(rows),
        'new_actual_input_run': False, 'complete_decoder_or_plaintext': False,
        'next': 'Freeze one first-eight shared-prefix applicability and normalized support protocol, then independently replay its result. Keep other routes available in the map.',
        'finished_utc': datetime.now(timezone.utc).isoformat(),
    })
    print(json.dumps({'status': 'PROGRESS_UNSOLVED', 'archive_members': len(rows)}))


if __name__ == '__main__':
    main()
