"""Rebuild the per-boundary cells from compact source records."""
import json
import sys
from pathlib import Path

stage = sys.argv[1]
if stage not in ('pilot', 'main', 'rerun_pilot', 'rerun_main'):
    raise ValueError(stage)
root = Path(__file__).parent
with (root / 'generated' / f'{stage}_records.jsonl').open() as stream:
    rows = [json.loads(line) for line in stream]
result = {}
for scope in ('all', 'en', 'fi'):
    subset = [r for r in rows if scope == 'all' or r['language'] == scope]
    result[scope] = {}
    for kind in ('primary', 'any'):
        events = [e for r in subset for e in r['events'] if kind == 'any' or (e['i'] == 0 and e['j'] == 1 and e['s'] == 0)]
        result[scope][kind] = {
            arm: {field: sum(e['flags'][arm][field] for e in events) for field in ('c32', 'c49', 'A', 'closed')}
            for arm in ('UP2', 'UP24', 'DOWN2', 'DOWN24')
        }
print(json.dumps(result, indent=2))
