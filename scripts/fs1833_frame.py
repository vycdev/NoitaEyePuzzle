"""Clock, provenance and literal CSV framing for Noita step 1833."""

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
OUT = ROOT / 'results/framesum2_1833_20261126'
WORK = OUT / 'generated'
SOURCE = ROOT / 'data/derived/trigrams.csv'
N = 83
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
CSV_NAMES = tuple({'E': 'east', 'W': 'west'}[name[0]] + name[1] for name in NAMES)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
FIRST = (50, 80, 36, 76, 63, 34, 27, 77, 33)
STAGE_CAPS = {'STAGE0': 900, 'STAGE1': 2700, 'STAGE2': 1200, 'STAGE3': 1800}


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
        raise TimeoutError(f'Step 1833 exceeded the awake time cap at {awake:.3f}s')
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
    from fs1833_practice import OLD, old_definition, old_false_hits, practice_factory

    begin('STAGE0')
    stop = json.loads((OLD / 'STAGE2.json').read_text())
    closeout = json.loads((OLD / 'CLOSEOUT.json').read_text())
    safe = (stop['status'] == 'SKIPPED_NULL_CONTROL' and stop['csv_reads_this_stage'] == 0
            and stop['eye_formula_scores'] == 0 and stop['permutation_ranks_computed'] is False
            and closeout['eye_menu_runs'] == 0
            and not {'best', 'score_histograms', 'qualifying_formula_tables'} & stop.keys())
    if not safe:
        checkpoint('STAGE0', status='STOP_PRIOR_EYE_EVALUATION')
        return

    from fs1831_menu import inventory as old_inventory

    old_protocol = json.loads((OLD / 'PROTOCOL.json').read_text())
    assert old_inventory()['sha256'] == old_protocol['menu']['sha256']
    archive = json.loads((OLD / 'STAGE0.json').read_text())
    bodies, last, source_hash = load_frames()
    body_hashes = [digest(bytes(body)) for body in bodies]
    assert (source_hash == archive['sha256'] == old_protocol['input']['sha256']
            and list(FIRST) == archive['first'] and list(last) == archive['last']
            and body_hashes == archive['body_sha256'])
    assert archive['convention']['source'] == 'scripts/corpus.py'

    tick('STAGE0')
    factory = practice_factory(old_protocol['controls']['null_books'])
    replay = []
    for case in json.loads((OLD / 'STAGE1.json').read_text())['null']['hits']:
        draw = factory(case['case'], legacy=True)
        hit = old_false_hits(draw)
        assert hit['hits'] == case['hits'] and draw.law == case['law'] and draw.book == case['book']
        for row in hit['rows']:
            assert row['definition'] == stop['false_hit_definitions'][row['id']] == old_definition(row['id'])
        replay.append(dict(case=case['case'], law=draw.law, book=draw.book, **hit))
    tick('STAGE0')
    checkpoint('STAGE0', status='PASS', prior_stop=pin(OLD / 'STAGE2.json'),
               prior_eye_scores=0, prior_eye_maxima=0, prior_permutation_ranks=0,
               source=pin(SOURCE), first=FIRST, last=last, rows=sum(LENGTHS) + len(NAMES),
               body_lengths=LENGTHS, body_sha256=body_hashes,
               source_discrepancy='E2 last glyph is 34 by CSV and the 1831 framing receipt; 45 in the narrative is a typo.',
               old_false_hits=replay)


if __name__ == '__main__':
    stage0()
