"""Stage checkpoints and compact receipts for the Noita puzzle score audit."""
from datetime import datetime, timezone
import json
from pathlib import Path
from shutil import disk_usage
from time import monotonic, process_time

OUT = Path('results/exploreye2_1872_20261126')
START_UTC = '2026-11-26T21:30:10Z'
START_MONOTONIC = 1251522.0
AWAKE_LIMIT = 7200


def write(name, data):
    path = OUT / f'xe1872_{name}.json'
    with path.open('x') as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
    return path


def checkpoint(name, *, stage, **fields):
    elapsed = monotonic() - START_MONOTONIC
    assert elapsed < (900 if stage == 0 else AWAKE_LIMIT), (stage, elapsed)
    free = disk_usage('.').free
    assert free >= 6 * 1024**3, free
    row = dict(start_utc=START_UTC, start_monotonic_seconds=START_MONOTONIC,
               utc=datetime.now(timezone.utc).isoformat(), stage=stage,
               awake_seconds=round(elapsed, 3), free_bytes=free,
               process_cpu_seconds=round(process_time(), 6), **fields)
    write(name, row)
    return row


def read(path):
    return json.loads((Path("results") / path).read_text())


def check_time():
    if monotonic() - START_MONOTONIC >= AWAKE_LIMIT:
        raise TimeoutError("Step 1872 reached its awake-time limit")
