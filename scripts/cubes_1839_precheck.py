"""Check step 1839's named synthetic inputs and frozen reader."""
from datetime import datetime, timezone
import re
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / 'results/cubes_1839_20261126'
WORK = OUT / 'generated'
ORIGIN = ROOT / 'results/statecont_1838_20261126'
DATA = ROOT / 'generated/statecont_1838'
REVISION = 'c97c7f58c8373ddcaeb4f0fc37cfcad976255fa9'
CONTROL = 'sealed-en0'
SHUFFLE = 'sealed-shuffle'
PILOT = ('en0-855', 'en1-855', 'en0-720', 'en1-720')


def check():
    environment(WORK / 'tmp')
    start_utc = datetime(2026, 11, 26, 12, 58, 18, tzinfo=timezone.utc)
    start = dict(utc=start_utc.isoformat(), awake=awake() - (time.time() - start_utc.timestamp()),
                 hard_awake_seconds=10800, stage_limits_awake_seconds=[1200, 3000, 3600, 1800])
    write(OUT / 'START.json', start)
    free = free_disk()
    stored = read(ORIGIN / 'STAGE0.json')
    planned = read(ORIGIN / 'STAGE2.json')
    assert stored['revision'] == REVISION
    assert subprocess.check_output(['git', 'rev-parse', 'c97c7f58c']).decode().strip() == REVISION
    freeze_path = 'results/freesite7_1817_20261126/PANEL_FREEZE.json'
    freeze = subprocess.check_output(['git', 'show', f'{REVISION}:{freeze_path}'])
    assert freeze == (ROOT / freeze_path).read_bytes()
    panel = read(ROOT / freeze_path)
    code = [verify(spec) for spec in panel['code'] + panel['dependencies']]
    import pysolvers
    native = verify(stored['pysolvers'], pysolvers.__file__)
    assets = {name: verify(spec) for name, spec in stored['assets'].items()}

    inputs = {name: verify(stored['cases'][name]['input']) for name in (CONTROL, SHUFFLE)}
    for index in (0, 1):
        for supply in ('1822', '855', '720'):
            label = f'en{index}-{supply}'
            spec = stored['cases'][f'fresh-en{index}'][supply]['input']
            if supply != '1822':
                assert spec == planned['planned_cases'][f'{supply}-en{index}']
            inputs[label] = verify(spec)

    match = re.compile(r'sampled branch|random.cube|sample.{0,22}branch.{0,22}(estimat|forecast)|'
                       r'branch.{0,24}(total.time|forecast)|sites.withheld|Step 16(?:6[5-9]|7[0-9]|8[0-4])',
                       re.I)
    ledger = {}
    for name in ('notes/IDEAS.md', 'data/research-map.json'):
        ledger[name] = dict(pin=pin(ROOT / name), matched_lines=[
            i for i, line in enumerate((ROOT / name).read_text().splitlines(), 1) if match.search(line)])
    # This recovered, already exactly graded synthetic witness is for evaluation only.
    from fs1795_reader import certify
    witness = verify(stored['cases'][CONTROL]['witness'])
    replay = certify(read(ROOT / inputs[CONTROL]['path'])['packet'], read(ROOT / witness['path']))
    assert replay == dict(messages=9, letters=1027, forward=True, reverse=True)

    elapsed = awake() - start['awake']
    assert elapsed < start['stage_limits_awake_seconds'][0]
    write(OUT / 'STAGE0.json', dict(utc=utc(), awake_seconds=elapsed, status='PASS',
                                   revision=REVISION, frozen_code=code, native=native, assets=assets,
                                   inputs=inputs, known_key=witness, known_key_replay=replay,
                                   free_disk_bytes=free, ledger=ledger, ledger_pattern=match.pattern,
                                   earlier_repeat=False, nearest=[
                                       '1665–1684: smaller sites-supplied W4 branches for speed',
                                       '1657: sampled independent Glucose checks of prior proof closures',
                                       '1838: continuation and fraction proxies, no sampled total',
                                   ]))


if __name__ == '__main__':
    check()
