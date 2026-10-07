"""Preserve the failed original serialization trial without claiming a result."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def main():
    started = json.loads((OUT / 'SOFT_STARTED.json').read_bytes())
    checks = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected
              for path, expected in started['pins'].items()}
    assert all(checks.values())
    result = {
        'utc': datetime.now(timezone.utc).isoformat(),
        'status': 'UNKNOWN_SERIALIZATION_ERROR', 'original_pins_match': checks,
        'cases': [{'case_id': f'case_{i:02d}', 'native_returncode': 0, 'wrapper_returncode': 1,
                   'json_error': 'Extra data', 'error_character': offset}
                  for i, offset in enumerate([921, 922, 943, 942], 1)],
        'cause': 'snapshot_json closes its object before the caller appends metadata and another closing brace; the output is malformed.',
        'limits': 'The v1 wrapper parsed before saving stdout. The four raw outputs were not persisted; no candidate maps or recovery results can be claimed from these attempts.',
        'repair_policy': 'Preserve v1source,binary,wrapper and STARTED/EXECUTION markers. Repair only serializer in a new source/binary; fresh wrapper saves stdout before parsing. Use the same fixed seeds and budgets. Known answers remain unopened.',
    }
    with (OUT / 'SOFT_FAILURE_RECEIPT.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')
    print('ORIGINAL_SOFT_FAILURES_PRESERVED')


if __name__ == '__main__':
    main()
