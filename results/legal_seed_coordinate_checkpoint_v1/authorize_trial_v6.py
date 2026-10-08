"""Verify the named independent review and grant the fixed synthetic run."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRIAL = ROOT / 'results/recency_legal_seed_design_v1/attempt_06'
REVIEW = ROOT / 'results/recency_legal_seed_review_v1/attempt_16/REVIEW_RESULT.json'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

review_bytes = REVIEW.read_bytes()
review = json.loads(review_bytes)
freeze_bytes = (TRIAL / 'SOURCE_FREEZE.json').read_bytes()
assert review['status'] == 'PASS' and review['eligible_for_full_synthetic_trial']
assert sha(freeze_bytes) == review['producer_source_freeze_sha256']
assert sha((TRIAL / 'evaluate.py').read_bytes()) == review['producer_evaluator_sha256']
freeze = json.loads(freeze_bytes)
for pin in freeze['pins']:
    assert sha((ROOT / pin['path']).read_bytes()) == pin['sha256'], pin['path']
for name in ['STARTED.json', 'SOLVER_INPUT.json', 'TRUTH_SEPARATE.json']:
    assert not (TRIAL / name).exists(), 'Existing trial must be preserved: ' + name
record = {
    'status': 'GO', 'utc': datetime.now(timezone.utc).isoformat(),
    'review_path': REVIEW.relative_to(ROOT).as_posix(),
    'review_sha256': sha(review_bytes),
    'source_freeze_sha256': sha(freeze_bytes), 'verified_pin_count': len(freeze['pins']),
    'scope': 'Only the four preselected synthetic EN/FI cases in attempt_06/TRIAL_MENU.json. No resampling or actual Eye input. Freeze all four selections before evaluation opens generated truth.',
    'source_revisions': 'Prior runner/evaluator defects preserved; approval relies on independent attempt_16 review after the corrected source freeze.',
    'goal_status': 'Active and unsolved',
}
with (OUT / 'ROOT_GO_LEGAL_SEED_V6.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'status': 'GO', 'pins_verified': len(freeze['pins'])}))
