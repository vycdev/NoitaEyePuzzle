"""Preserve the original bytes of this explicit decision-map checkpoint."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md',
 'data/research-map.json',
 'research-map.html',
 'notes/HOLD_ASSIGNMENT_PAIR_BOUND.md',
 'notes/SCIENTIFIC_RESEARCH_DIRECTION.md',
 'scripts/hold_normalized_screen.py',
 'results/normalized_hold_checkpoint_v1/preserve.py']
DIRECTORIES = ['historical_script_next_model_v1',
 'hold_cycle_group_design_v1',
 'hold_cycle_group_review_v1',
 'hold_normalized_actual_v1',
 'hold_normalized_controls_v1',
 'hold_normalized_diagnostic_v1',
 'hold_normalized_independent_v1',
 'hold_normalized_runner_review_v1',
 'homophonic_null_design_v1',
 'homophonic_null_independent_v1',
 'homophonic_null_corrected_controls_v1']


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
        'private_or_raw_input_archived': False,
    })
    summary = {'status': 'PROGRESS_UNSOLVED',
     'previous_goal_turn': 'PROGRESS',
     'goal_status': 'ACTIVE',
     'tree': {'nodes': 94, 'routes': 7, 'scoped_exclusions': 33},
     'normalized_actual': {'shared_first_card': 66,
                           'bodies': 8,
                           'original_events': 914,
                           'suffix_events': 906,
                           'observed_nonheld_frame_positions': 82,
                           'permitted_ciphertext_card66_recurrences': 13,
                           'forbidden_hold_selections': 0,
                           'baseline': 20,
                           'enhanced': 24,
                           'excluded_support_max': 23,
                           'support27_status': 'OPEN',
                           'independent_result': 'PASS',
                           'comparison': {'time_sets': 82,
                                          'frame_sequences': 8,
                                          'cycle_table_cells': 42496,
                                          'both_DP_paths': 'MATCH'},
                           'scope': 'Common arbitrary reset deck, common fixed hold, common base '
                                    'fixing hold, arbitrary shared nonheld code support; initial '
                                    'markers omitted, first eight reused, no ninth/key/content.'},
     'next_group_constraint': {'local_example': [2, 4, 6],
                               'tiny_exact_cases': 24,
                               'current_global_implementation': 'Provably equals baseline because '
                                                                'singleton bypasses remain; no actual '
                                                                'run',
                               'replacement': 'Once-per-length group DP, independently source-reviewed '
                                              'design only; needs implementation and physical '
                                              'calibration.'},
     'one_null_calibration': {'model': 'Exactly one global observed null label; other labels each emit '
                                       'one fixed character across bodies, homophones allowed',
                              'exact_planted_witness': 'PASS',
                              'candidate_null_labels': [7],
                              'source_position_witnesses': 2,
                              'independent_key_oracle_cases': 250,
                              'provable_negatives': 3,
                              'scope': 'Tiny synthetic known-source only; no natural/full-size or '
                                       'actual Eye screen',
                              'preservation': 'Original positive/key and shared-key-negative fixture '
                                              'defects retained; partial worker repairs and '
                                              'interrupted review retained without PASS claims.'},
     'historical_review': 'Bounded local review found no new specified mechanism; scope addendum '
                          'permits explicit empirical models without historical attribution.',
     'checks': {'build': 'PASS',
                'freshness': 'PASS',
                'page_tests': '8 PASS',
                'original_archive': 'PASS'},
     'new_actual_input_run': True,
     'complete_decoder_or_plaintext': False,
     'next': 'Implement corrected length-group partition bound and full-size controls; separately '
             'calibrate the one-null matcher on natural/full-size fixed-key source plants. Do not '
             'rerun completed normalized24 or bypassable group program unchanged.'}
    summary['original_byte_members'] = len(rows)
    summary['finished_utc'] = datetime.now(timezone.utc).isoformat()
    write_new('summary.json', summary)
    print(json.dumps({'status': 'PROGRESS_UNSOLVED', 'archive_members': len(rows)}))


if __name__ == '__main__':
    main()
