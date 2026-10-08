"""Seal the completed four-case selection before generated-truth evaluation."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRIAL = ROOT / 'results/recency_legal_seed_design_v1/attempt_06'
raw = (TRIAL / 'SELECTION.json').read_bytes()
selection = json.loads(raw)
seal = json.loads((TRIAL / 'SELECTION_FREEZE.json').read_bytes())
digest = hashlib.sha256(raw).hexdigest()
assert seal['status'] == 'FROZEN' and seal['selection_sha256'] == digest
assert seal['selection_case_count'] == 4 and selection['truth_access'] is False
assert [r['case_id'] for r in selection['cases']] == ['EN_725', 'EN_925', 'FI_725', 'FI_925']
for row in selection['cases']:
    case_path = TRIAL / ('CASE_RESULT_' + row['case_id'] + '.json')
    assert hashlib.sha256(case_path.read_bytes()).hexdigest() == row['case_result_sha256']
    assert (TRIAL / ('CASE_COMPLETION_' + row['case_id'] + '.json')).exists()
record = {'status': 'GO_FROZEN_SELECTION', 'utc': datetime.now(timezone.utc).isoformat(),
          'selection_sha256': digest, 'case_count': 4, 'truth_read_at_marker_creation': False,
          'scope': 'Generated truth evaluation and independent audit only; no new search or selection changes.'}
with (OUT / 'TRIAL_EVALUATION_GO.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(record, stream, indent=2)
    stream.write('\n')
command = ['python', str(TRIAL / 'evaluate.py'), '--review',
           'results/recency_legal_seed_review_v1/attempt_16/REVIEW_RESULT.json', '--go',
           'results/legal_seed_coordinate_checkpoint_v1/ROOT_GO_LEGAL_SEED_V6.json']
raise SystemExit(subprocess.run(command, cwd=ROOT).returncode)
