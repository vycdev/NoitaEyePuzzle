"""Copy and replay the opened READERS716 baseline."""
from pathlib import Path
import subprocess

from rv1454_common import (
    ASSETS, OUT, ROOT, START, WORK, awake, checkpoint, child, disk, load, pin,
    setup, utc, verify_pin, write,
)
from fg1412_common import runtime_packet

BASE = ROOT / 'generated/rd1452'
HISTORY = ROOT / 'results/readers716_1452_20261119'
FREEZE = '9c7ff4552'
REPORT = '02d10fcbc'


def committed(path, revision):
    relative = path.relative_to(ROOT)
    saved = subprocess.run(['git', 'show', f'{revision}:{relative}'], cwd=ROOT, check=True,
                           capture_output=True, timeout=20).stdout
    if saved != path.read_bytes():
        raise ValueError(f'Committed bytes differ for {relative}')


def verify_copies():
    protocol = HISTORY / 'PROTOCOL.json'
    bulk = HISTORY / 'BULK_MANIFEST.json'
    origins = HISTORY / 'STAGE0_PINS.json'
    trace = BASE / 'pilot/free/en0/native.json.reader-events'
    committed(protocol, FREEZE)
    committed(origins, FREEZE)
    committed(bulk, REPORT)
    specs = {p['path']: p for p in [*load(protocol)['pins'], *load(origins)['origin'],
                                   load(protocol)['shuffle']['packet']]}
    manifest = {p['path']: p for p in load(bulk)['artifacts']}
    for path in (trace, trace.with_name('input.txt')):
        specs[str(path.relative_to(ROOT))] = manifest[str(path.relative_to(ROOT))]
    verified = []
    for spec in specs.values():
        path = ROOT / spec['path']
        if path.is_relative_to(BASE):
            verified.append(verify_pin(spec, WORK / path.relative_to(BASE)))
        else:
            verified.append(verify_pin(spec))
    return verified


def read_branches(path, count):
    with path.open('rb') as stream:
        for line in stream:
            yield line
            if line.startswith(b'r '):
                count -= 1
                if not count:
                    return
    raise ValueError(f'Missing reader branches in {path}')


def stage0():
    OUT.mkdir(parents=True, exist_ok=True)
    if not START.exists():
        write(START, dict(utc=utc(), awake_clock=awake(), free_bytes=disk(), cap_seconds=12600))
    setup()
    checkpoint('STAGE0_START')
    copy = child(['/bin/cp', '-pR', str(BASE) + '/.', WORK], WORK / 'copy', 120)
    if copy['returncode'] != 0 or copy['watchdog']:
        raise RuntimeError(f'Copy failed: {copy}')
    verified = verify_copies()
    location = WORK / 'replay1452'
    location.mkdir(exist_ok=True)
    reference = WORK / 'pilot/free/en0'
    native = location / 'native.json'
    runtime = location / 'input.txt'
    runtime_packet(reference / 'input.txt', runtime, 600, 'en', ASSETS, node_limit=150)
    replay = child([WORK / 'rdr', runtime, native, '--reader-observe', '--rd-free'],
                   location, 180)
    assert replay['returncode'] == 0 and replay['watchdog'] is None, replay
    expected = b''.join(read_branches(reference / 'native.json.reader-events', 150))
    actual = b''.join(read_branches(native.with_suffix('.json.reader-events'), 150))
    assert actual == expected, '1452 free reader branch stream differs byte for byte'
    branch_log = location / 'first150.log'
    branch_log.write_bytes(actual)
    assert load(native)['expanded'] == 150 and len(actual.splitlines()) == 820
    checkpoint('STAGE0', status='PASS', matched_reader_branches=150, matched_event_lines=820,
               previous_freeze=FREEZE, previous_report=REPORT, pins=verified, copy=copy, replay=replay,
               matched_stream=pin(branch_log))


if __name__ == '__main__':
    try:
        stage0()
    except Exception as exc:
        checkpoint('STAGE0', status='FAIL', error=repr(exc))
        raise
