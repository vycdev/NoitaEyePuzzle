"""Archive original research bytes before Git's line-ending normalization."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md', 'data/research-map.json', 'research-map.html',
         'notes/SCIENTIFIC_RESEARCH_DIRECTION.md', 'notes/HIDDEN_WHEEL_GRAPH_BOUNDS.md',
         'scripts/wheel_triangle_obstruction.py', 'scripts/wheel_twohop_support.py',
         'results/hidden_wheel_checkpoint_v1/preserve.py']
DIRECTORIES = [
    'current_primary_leads_v1', 'mod101_next_test_design_v1',
    'unknown_step_wheel_recovery_v1', 'unknown_step_wheel_recovery_replay_v1',
    'unknown_step_wheel_recovery_review_v1', 'unknown_step_wheel_recovery_review_v2',
    'unknown_step_wheel_recovery_review_v3', 'unknown_step_wheel_recovery_review_v4',
    'unknown_step_wheel_recovery_review_v5', 'unknown_step_wheel_recovery_review_v6',
    'wheel_interval_pair_design_v1', 'wheel_triangle_actual_independent_v1',
    'wheel_triangle_actual_v1', 'wheel_triangle_controls_v1', 'wheel_triangle_independent_v1',
    'wheel_twohop_actual_independent_v1', 'wheel_twohop_actual_v1', 'wheel_twohop_controls_v1',
    'wheel_twohop_independent_v1', 'wheel_twohop_source_review_v1', 'wheel_twohop_source_review_v2',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, data):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(data, handle, indent=2)
        handle.write('\n')


def main():
    write_new('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Preserve explicit new follow-up artifacts, failed attempts and source bytes',
        'actual_input_access': False, 'directories': DIRECTORIES, 'files': FILES,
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
            if len(raw) != row['bytes'] or sha(raw) != row['local_sha256']:
                raise ValueError('Archive member mismatch: ' + row['path'])
    write_new('manifest.json', {'files': rows, 'members': len(rows),
                               'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes())})
    summary = {
        'status': 'PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS',
        'fixed_q': {'steps': [0, *range(33, 59)], 'certificates': 37, 'edges_per_certificate': 6,
                    'mutual_pairs': 49, 'types': {'two_forward': 18, 'two_reverse': 13, 'both': 6},
                    'independent_actual_audit': 'PASS'},
        'interval_steps': {'max_twohop_targets': 78, 'anchor': 26, 'required_interval_width': 40,
                           'all_83_counts_replayed': True, 'certificate_paths': 78,
                           'verified_edge_positions': 156, 'independent_actual_audit': 'PASS',
                           'scope': 'Shared static injective coordinate map, every interval offset, optional zero and common nonzero scalar; arbitrary step sets remain open.'},
        'unknown_step_recovery': {'scope': 'Synthetic only', 'keys_recovered': 0, 'plants': 2,
                                 'heldout_coverage': [[56, 113], [46, 113]],
                                 'readiness': 'UNKNOWN_NOT_READY_FOR_ACTUAL',
                                 'candidate_retention_repair': 'Exact unchanged fit replay; saved both keys and independently recomputed metrics'},
        'other_branches': ['Modulo101 source review: no new specified generator; provenance requirement corrected.',
                           'Bounded primary-source review: no complete decoder found in inspected sources; no global absence claim.'],
        'preserved_failures': ['Two-anchor Hall control timeout', 'Incorrect independent interval-case expectation',
                               'Synthetic recovery replay preregistration/encoding/setup/schema errors before optimizer calls'],
        'tree': {'nodes': 85, 'routes': 7, 'scoped_exclusions': 32},
        'checks': {'build': 'PASS', 'page_tests': '8 PASS', 'original_archive': 'PASS'},
        'original_byte_members': len(rows),
        'completion_limit': 'No Eye key or plaintext, no all-nine encoder/decoder, no ninth input accessed. Goal remains active.',
        'finished_utc': datetime.now(timezone.utc).isoformat(),
    }
    write_new('summary.json', summary)
    print(json.dumps({'status': summary['status'], 'archive_members': len(rows),
                      'interval_width_minimum': 40, 'fixed_q_certificates': 37}))


if __name__ == '__main__':
    main()
