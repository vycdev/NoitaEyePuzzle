"""Clock, provenance and literal CSV framing for Noita step 1831."""

import csv
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from shutil import disk_usage
import subprocess
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/framesum_1831_20261126'
WORK = OUT / 'generated'
SOURCE = ROOT / 'data/derived/trigrams.csv'
FLETCHER_RECEIPT = 'results/rapid_fire_marathon_20261025/19_RESULT.json'
N = 83
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
CSV_NAMES = tuple({'E': 'east', 'W': 'west'}[name[0]] + name[1] for name in NAMES)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
FIRST = (50, 80, 36, 76, 63, 34, 27, 77, 33)
STAGE_CAPS = {'STAGE0': 1200, 'STAGE1': 2400, 'STAGE2': 1200, 'STAGE3': 1800}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def read(name):
    return json.loads((OUT / f'{name}.json').read_text())


@cache
def start():
    return read('START')


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start()['start_awake']


def tick(stage=None):
    awake = elapsed()
    if not 0 <= awake < start()['hard_awake_seconds']:
        raise TimeoutError(f'Step 1831 exceeded the awake time cap at {awake:.3f}s')
    if stage and awake - read(f'{stage}_START')['awake_seconds'] >= STAGE_CAPS[stage]:
        raise TimeoutError(f'{stage} exceeded its awake time cap')
    return awake


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(tick(), 3), cpu_seconds=round(process_time(), 3), **fields)
    with (OUT / f'{name}.json').open('x') as stream:
        json.dump(row, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(name, row.get('status', ''), row['utc'], row['awake_seconds'], flush=True)
    return row


def begin(stage):
    checkpoint(f'{stage}_START', status='RUNNING', cap_awake_seconds=STAGE_CAPS[stage],
               free_bytes=disk_usage(ROOT).free)


def digest(payload):
    return sha256(payload).hexdigest()


def pin(path):
    path = ROOT / path
    payload = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(payload), sha256=digest(payload))


def load_frames():
    """Read once and independently check every stored numeric trigram."""
    payload = SOURCE.read_bytes()
    records = {name: [] for name in CSV_NAMES}
    reader = csv.DictReader(StringIO(payload.decode('ascii')))
    assert reader.fieldnames == ['message', 'index', 'row_pair', 'type', 'digits_base5', 'value']
    for row in reader:
        line = records[row['message']]
        index = int(row['index'])
        value = int(row['value'])
        digits = row['digits_base5']
        assert index == len(line) and len(digits) == 3 and all(c in '01234' for c in digits)
        assert value == int(digits, 5) and 0 <= value < N
        assert row['type'] == ('down' if index % 2 else 'up')
        line.append(value)
    lines = tuple(tuple(line) for line in records.values())
    body = tuple(line[1:] for line in lines)
    assert tuple(map(len, body)) == LENGTHS and tuple(line[0] for line in lines) == FIRST
    assert set().union(*map(set, lines)) == set(range(N))
    return tuple(body), tuple(line[-1] for line in lines), digest(payload)


def stage0():
    begin('STAGE0')
    bodies, last, source_hash = load_frames()
    old_rows = {row['name']: row for row in json.loads((ROOT / FLETCHER_RECEIPT).read_text())['details']
                if row['start'] == 1 and not row['reverse']}
    assert set(old_rows) == set(CSV_NAMES)
    assert tuple(old_rows[name]['observed'][-1] for name in CSV_NAMES) == last
    old_matches = [name for name in CSV_NAMES
                   if old_rows[name]['expected'][0] == old_rows[name]['observed'][-1]]
    repeat = dict(source=pin(FLETCHER_RECEIPT),
                  excluded='Last target, trim penultimate as well, raw sum mod 83, plain tier only.',
                  archived_matches=old_matches, archived_score=len(old_matches),
                  archived_predictions=[old_rows[name]['expected'][0] for name in CSV_NAMES],
                  retain='The separately charged shared-constant tier was never tested in case 19.')
    tick('STAGE0')
    checkpoint('STAGE0', status='PASS', trigrams=str(SOURCE.relative_to(ROOT)), sha256=source_hash,
               rows=sum(LENGTHS) + len(NAMES), body_lengths=list(map(len, bodies)), order=NAMES,
               first=FIRST, last=last, body_sha256=[digest(bytes(body)) for body in bodies],
               convention=dict(source='scripts/corpus.py', direction_to_digit=dict(center=0, up=1,
                   right=2, down=3, left=4), radix=5, value='25*d0+5*d1+d2',
                   up='upper left, upper right, lower', down='lower right, lower left, upper',
                   label_inventory=list(range(N)), row_delimiter=5),
               prior_exact_repeat=True,
               ledger=dict(revision=start()['baseline'], files=['notes/IDEAS.md', 'data/research-map.json', 'notes/'],
                   search='checksum, Luhn, weighted sum, first differences, frame/marker/index and trailer/last glyph',
                   related={
                       'notes/NINE_BRANCH_MEMORY_AND_CHECKSUM_WRAPPER_20261023.md': 'Fixed two-label modulo 101 completion and trie constraint; 0/9, distinct rule.',
                       'notes/IDEAS.md': 'A47 Gaussian norm 101; A84 physical rows/row pairs; D2/M1/P3 length, offsets and seed.',
                       'notes/MARATHON110_20261109.md': 'Step 1228 used a running source sum and two source-rank trailer checksums.',
                       'notes/HEADERIN_20261126.md': 'Step 1827 tested an encrypted-first-glyph hypothesis via shared opening survival.',
                       'notes/ROWLAYOUT_20261126.md': 'Step 1824 tested physical row seams.',
                       'notes/RAPID_FIRE_MARATHON_20261025.md': 'Case 19 archives the exact raw sum component. '
                                                           'The other component uses reverse weights.',
                   }), exact_repeat=repeat)


if __name__ == '__main__':
    stage0()
