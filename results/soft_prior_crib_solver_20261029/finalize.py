"""Delivery checks and compact manifest; never reruns a recovery experiment."""
import ast
import json
import platform
import sys
from common import *

clock('before_stage4_artifact_closeout')
verify_pins()
for seal_name, protocol_name in [('PROTOCOL_SEAL.json', 'PROTOCOL.json'),
                                 ('PROTOCOL_V2_SEAL.json', 'PROTOCOL_V2.json')]:
    seal = json.loads((ROOT / seal_name).read_text())
    assert digest(ROOT / protocol_name) == seal['sha256']
    for item in seal['implementation']:
        assert digest(ROOT / item['path']) == item['sha256']
for source in ROOT.glob('*.py'):
    ast.parse(source.read_text(), filename=source.name)
calibration = json.loads((ROOT / 'CALIBRATION.json').read_text())
assert calibration['reading'] == 'TOO WEAK' and calibration['strict_best_count'] == 2
assert not (ROOT / 'generated/recovery').exists(), 'Stage2 must not have started'
assert json.loads((ROOT / 'INDEPENDENT_REPLAY.json').read_text())['verdict'] == 'PASS'
assert json.loads((ROOT / 'RECOVERY.json').read_text())['N11']['plants_run'] == 0
files = []
for path in sorted((ROOT / 'generated').rglob('*')):
    if path.is_file() and not {'cache', 'tmp', '__pycache__'} & set(path.relative_to(ROOT).parts):
        files.append({'path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size, 'sha256': digest(path)})
save('GENERATED_MANIFEST.json', {'files': files, 'total_bytes': sum(x['bytes'] for x in files),
     'excluded': 'task-local cache/tmp directories only', 'regeneration': 'REPRODUCE.md'})
save('PROVENANCE.json', {'python': sys.version, 'platform': platform.platform(),
     'machine': platform.machine(), 'numpy': __import__('numpy').__version__,
     'packages_installed': [], 'downloads': 0, 'owned_paths': [str(ROOT.relative_to(REPO)),
         'notes/SOFT_PRIOR_CRIB_SOLVER_20261029.md', 'notes/pending/step157_IDEAS_ROWS.md'],
     'input_allowlist': 'exact step142 paths in MODULE_PINS.json, synthetic generated paths named by that step historical seals, repository AGENTS.md, exact differential-crib ledger/map matches; no123/147 result artifacts',
     'other_clone_reads': 0, 'other_clone_writes': 0, 'Eye_reads_hashes_fits': 0,
     'private_fixture_or_scratch_reads': 0, 'subagents': 0, 'numeric_workers_threads': [1, 1]})
checkpoint = clock('stage4_artifact_closeout_checkpoint')
save('SUMMARY.json', {'reading': 'TOO WEAK', 'precheck': 'PASS 4/4 packets and keys;14/14 actions',
    'calibration_strict_best': 2, 'calibration_plants': 8, 'wrong_key_controls': 512,
    'same_plaintext_ties': 114, 'all_plaintext_graph_equivalent_controls': 111,
    'wrong_keys_better_than_true': 0, 'positive_source_different_text_controls': 6,
    'finite_different_text_gap_nats': [12.313353449435837, 35.52307056865533],
    'terminal_median_gap_by_corruption': calibration['median_terminal_gap_by_start_corruption'],
    'finite_gap_medians': [0, 0, 0], 'recovery_cases_run': 0, 'recovery_accuracy': None,
    'null_cases_run': 0, 'null_witness_result': 'NOT_MEASURED', 'N17': 'NOT_RUN',
    'owner_gate_credit': 0, 'readable_text': False, 'Eye_reads_hashes_fits': 0,
    'generated_files': len(files), 'generated_bytes': sum(x['bytes'] for x in files),
    'scientific_and_documentation_closeout': checkpoint,
    'git_closeout': 'remains charged to same monotonic cap; see subsequent CLOCK.jsonl entries',
    'next': 'Calibrate the frozen source score on distinct plaintext equivalence classes with complete-decoding wrong-key controls at N11.'})
print(json.dumps({'verdict': 'PASS_CLOSEOUT', 'reading': 'TOO WEAK', 'files': len(files),
                  'bulk_bytes': sum(x['bytes'] for x in files), 'awake_seconds': checkpoint['awake_seconds']}))
