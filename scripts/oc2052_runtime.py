"""Step 2052 clocks, frozen input pins and the step 2049 scoring adapter."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime
from unittest.mock import patch

import os2049_run as scan
from os2049_practice import digest, mask_cells

OUT = Path('results/ordercal_2052_20261129')
WORK = OUT / 'generated'
OLD = Path('results/orderscan_2049_20261128')
NATIVE = WORK / 'os2049_native'
START = json.loads((OUT / 'START.json').read_bytes())
DEADLINE = START['start_awake'] + START['limit_awake_seconds']
# Reserve 45 minutes for 671 fits, verification and delivery.
CAL_DEADLINE = DEADLINE - 2700
PAIR_DEADLINE = DEADLINE - 300
MASK = mask_cells()[0]
OLD_PLAN = json.loads((OLD / 'FREEZE.json').read_bytes())


def read(path):
    return json.loads(path.read_bytes())


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def now():
    return clock_gettime(CLOCK_UPTIME_RAW)


def check(deadline=DEADLINE):
    if now() >= deadline:
        raise TimeoutError('Reached the step 2052 measured awake deadline for this stage')


def checkpoint(stage, event, **fields):
    row = dict(stage=stage, event=event, utc=utc(), **fields,
               awake_seconds=round(now()-START['start_awake'], 3),
               remaining_awake_seconds=round(DEADLINE-now(), 3))
    with (OUT / 'CLOCK.jsonl').open('a') as stream:
        print(json.dumps(row, sort_keys=True), file=stream)
    print(json.dumps(row, sort_keys=True), flush=True)


def save(path, value, *, pretty=False, exclusive=True):
    if exclusive and path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = WORK / 'tmp' / (path.name + '.writing')
    temporary.parent.mkdir(parents=True, exist_ok=True)
    temporary.write_text(json.dumps(value, sort_keys=True, allow_nan=False,
                                    indent=2 if pretty else None,
                                    separators=None if pretty else (',', ':')) + '\n')
    temporary.replace(path)
    return pin(path)


def verify(specs):
    for spec in specs:
        assert pin(Path(spec['path'])) == spec, spec['path']


def frozen_scorer():
    binary = pin(NATIVE)
    assert all(binary[k] == OLD_PLAN['build'][k] for k in ('bytes', 'sha256'))
    assert len(MASK) == 666 and digest(MASK) == OLD_PLAN['mask_sha256']
    assert OLD_PLAN['threshold'] == 8879 and OLD_PLAN['config']['cpu_budget_s'] == 1.25
    assert OLD_PLAN['optimizer_seed'] == scan.seed('optimizer', 8)
    return dict(binary=binary, config=OLD_PLAN['config'], mask_sha256=digest(MASK),
                optimizer_seed=OLD_PLAN['optimizer_seed'], prior=pin(OLD/'FREEZE.json'))


def score(glyphs, deadline, proposals=None):
    check(deadline)
    config = OLD_PLAN['config']
    if proposals is not None:
        config = dict(config, cpu_budget_s=20)
    with patch.multiple(scan, NATIVE=NATIVE, STOP=deadline):
        result = scan.native(scan.clock_glyphs(glyphs, MASK), config, deadline,
                             proposals=proposals)
    del result['positions']
    return result
