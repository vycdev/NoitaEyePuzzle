"""Freeze exact v6 inputs before independent review and target generation."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
OLD = OUT.parent / 'attempt_05'
previous = json.loads((OLD / 'SOURCE_FREEZE.json').read_bytes())
pins = []
for row in previous['pins']:
    old_path = ROOT / row['path']
    path = OUT / old_path.name if old_path.parent == OLD else old_path
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if old_path.parent != OLD or old_path.name not in {'evaluate.py', 'evaluator_control.py', 'freeze.py'}:
        assert digest == row['sha256'], str(path)
    pins.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': digest})
pins.append({'path': Path(__file__).relative_to(ROOT).as_posix(),
             'sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
record = {
    'created_utc': datetime.now(timezone.utc).isoformat(),
    'status': 'SOURCE_FROZEN_BEFORE_INDEPENDENT_V6_REVIEW_AND_TARGET_GENERATION',
    'pins': pins,
    'menu_path': (OUT / 'TRIAL_MENU.json').relative_to(ROOT).as_posix(),
    'unchanged_from_v5': 'Runner, scorer source/binary, legality/search kernel, input generator, fixed menu and model dependencies have identical bytes.',
    'changed': 'Selected-key evaluator and its local controls; this helper replaces the unused legacy freeze.py as the authoritative freeze command.',
    'pre_freeze_disclosure': 'The legacy helper failed due to missing throughput_benchmark.py; its stale metadata also referred to attempt_03. Root then ran local evaluator unit tests before this formal freeze. Those tests are debugging evidence, not a prospective/blind control. Independent v6 tests follow this freeze. No trial targets or truth have been generated.',
    'trial_truth_access': False
}
with (OUT / 'SOURCE_FREEZE.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'status': record['status'], 'pin_count': len(pins),
                  'freeze_sha256': hashlib.sha256((OUT/'SOURCE_FREEZE.json').read_bytes()).hexdigest(),
                  'evaluator_sha256': hashlib.sha256((OUT/'evaluate.py').read_bytes()).hexdigest()}))
