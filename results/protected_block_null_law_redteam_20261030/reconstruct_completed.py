"""Reconstruct completed artificial science only; never resume the stopped pilot."""
import json
import sys
import time

from audit import GENERATED, ROOT, build_artificial, clock, fresh, verify_freeze
from inputs import blob, dump, export


def main(tag):
    assert tag.isalnum()
    clock('before completed-product reconstruction', production_enlargement=False)
    verify_freeze()
    start = time.monotonic()
    out = GENERATED / ('completed_rebuild_'+tag)
    fresh(out)
    artificial = out / 'artificial'
    build_artificial(artificial)
    pins = json.loads((ROOT / 'ARTIFICIAL_MANIFEST.json').read_text())
    for name, pin in pins.items():
        assert blob(artificial / name) == pin, name
    # Reauthenticate/export only; do not execute any historical null or Python replay.
    exported = out / 'input'
    fresh(exported)
    export(exported)
    expected = json.loads((ROOT / 'INPUT_EXPORT.json').read_text())
    assert json.loads((exported / 'input.json').read_text()) == expected
    assert blob(exported / 'pairs.jsonl') == expected['export']
    result = {'status': 'COMPLETED_ARTIFICIAL_PRODUCTS_MATCH', 'artificial_files': len(pins),
              'deterministic_differences': 0, 'input_reauthenticated_pairs': 64,
              'input_export_differences': 0, 'historical_replays_performed': 0,
              'production_audit': 'STOPPED_AT_PILOT; NOT_REBUILT',
              'seconds': time.monotonic()-start}
    dump(ROOT / 'COMPLETED_REBUILD.json', result)
    clock('completed-product reconstruction checkpoint', **result)


if __name__ == '__main__':
    main(sys.argv[1])
