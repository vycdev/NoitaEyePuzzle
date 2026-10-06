"""Archive explicit new sources, map and receipts without touching experiment input."""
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
    'scripts/hold_length_group_bound.py', 'scripts/hold_length_group_screen.py',
    'results/length_group_checkpoint_v1/preserve.py',
    'results/length_group_checkpoint_v1/verify.py',
]
DIRECTORIES = [
    'hold_length_group_controls_v1', 'hold_length_group_independent_v1',
    'hold_length_group_root_review_v1', 'hold_length_group_physical_v1',
    'hold_length_group_actual_v1', 'hold_length_group_actual_independent_v1',
    'homophonic_null_natural_v1', 'homophonic_null_natural_review_v1',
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
        'purpose': 'Preserve original bytes of the explicit length-group decision-map checkpoint',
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
        'policy': 'Frozen worker receipts, sources and failed attempts retain original whitespace and bytes.',
        'git_normalization': 'Text may normalize CRLF to LF; manifest records both hashes and tar retains originals.',
        'raw_or_private_input_archived': False,
    })
    summary = {
        'status': 'PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS', 'goal_status': 'ACTIVE',
        'tree': {'nodes': 97, 'routes': 7, 'scoped_exclusions': 34},
        'actual': {
            'input_scope': 'Isolated, extensively reused first eight bodies; markers omitted',
            'original_events': 914, 'suffix_events': 906, 'shared_first_card': 66,
            'nonheld_frame_positions': 82, 'individual_bound': 24, 'grouped_bound': 25,
            'excluded_support_max': 24, 'support27': 'OPEN',
            'model': 'Common arbitrary reset deck, fixed hold h, common arbitrary B fixing h; emit, swap, apply B; shared nonempty nonheld support.',
            'relaxation': 'Distinct fillers within every same-length group; filler reuse still allowed between different lengths.',
            'grouped_path': [[2, 5, 255, 9], [35, 1, 0, 8], [37, 1, 0, 8]],
            'independent_comparison': {
                'time_sets': 82, 'individual_table_cells': 20992,
                'grouped_table_cells': 96512, 'grouped_path': 'MATCH',
                'both_bounds': 'MATCH',
                'per_body_frame_sequences': 'Not retained by current independent result; not compared',
                'baseline_path': 'Producer path verified against independent cells; not independent path equality',
            },
            'key_or_plaintext': False, 'ninth_or_marker_explanation': False,
        },
        'group_controls': {
            'tiny_menus': [36, 36], 'strict_global_example': {'old': 1, 'grouped': 2, 'exact': 2},
            'producer_physical_plants': [[18, 20], [21, 21]],
            'planted_support': 27, 'recurrence_checks_each': 906,
            'independent_physical_replay': [18, 20],
        },
        'one_null_natural_calibration': {
            'model': 'Exactly one shared observed null label; all others fixed one-character homophones',
            'languages': ['English', 'Finnish'], 'events_each': 914, 'labels_each': 83,
            'null_events_each': 96, 'emitted_characters_each': 818,
            'unique_full_planted_witness_each': True, 'null_label_each': 82,
            'independent_audit': 'Source review plus exact re-encoding of all 16 saved bodies; no full-corpus rerun',
            'provenance': 'Earlier premature public-source hash read disclosed; exploratory calibration, not blind or fully preregistered',
            'actual_eye_screen': False,
        },
        'checks': {'build': 'PASS', 'page_tests': '8 PASS', 'freshness': 'PASS', 'original_archive': 'PASS'},
        'next': 'Couple filler identities across different lengths with sound controlled bounds; separately freeze a finite one-null source screen with independent verification. Keep all seven research routes and avoid unchanged repeats.',
        'original_byte_members': len(rows),
        'finished_utc': datetime.now(timezone.utc).isoformat(),
    }
    write_new('summary.json', summary)
    print(json.dumps({'status': summary['status'], 'archive_members': len(rows),
                      'archive_bytes': (OUT / 'original_bytes.tar').stat().st_size}))


if __name__ == '__main__':
    main()
