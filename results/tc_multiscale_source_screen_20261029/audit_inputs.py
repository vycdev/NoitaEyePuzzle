"""Read only the explicitly named historical archives and inspect required fields."""
import hashlib
import json
from pathlib import Path

H = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029')
OUT = Path(__file__).resolve().parent
manifest = json.loads((H / 'GENERATED_MANIFEST.json').read_text())
pins = []
for name in ('confirm_packets.jsonl', 'confirm_scores.jsonl'):
    path = H / 'generated' / name
    expected = next(x for x in manifest['files'] if x['path'].endswith('/' + name))
    data = path.read_bytes()
    actual = {'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    assert (actual['bytes'], actual['sha256']) == (expected['bytes'], expected['sha256'])
    pins.append(actual)
packets = [json.loads(x) for x in (H / 'generated/confirm_packets.jsonl').read_text().splitlines()]
selected = [p for arm in ('TB3', 'TB6') for p in [x for x in packets if x['id'] == arm][:8]]
assert len(selected) == 16
checks = [{'arm': p['id'], 'trial': p['trial'], 'attempts': p['structural_attempts'],
           'rejection_counts': p['rejections'], 'accepted_plan_saved': 'edits' in p,
           'rejected_plan_history_saved': any(k in p for k in ('rejected_plans', 'discarded_plans', 'attempt_history'))}
          for p in selected]
receipt = {'status': 'INCOMPLETE', 'authenticated_archives': pins, 'selected_packets': checks,
           'reason': 'The packet schema records accepted edits and aggregate rejection counts, but does not save discarded proposal plans. The historical seed replay can regenerate candidate attempts and check counts, but cannot authenticate the individual rejected plans against saved records.',
           'fresh_draws': 0, 'pilot': 'NOT RUN', 'screen': 'NOT RUN'}
(OUT / 'INPUT_AUDIT.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({'status': receipt['status'], 'selected': len(checks),
                  'rejected_attempts': sum(x['attempts'] - 1 for x in checks),
                  'rejected_histories_saved': sum(x['rejected_plan_history_saved'] for x in checks)}))
