"""Run step 1813 on synthetic Noita puzzle decks only."""
from hashlib import sha256
from pathlib import Path
from shutil import copy2
from subprocess import check_output
from unittest.mock import patch

import fs1808_run as historical
import fs1811_run as previous
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite5_1813'
OUT = ROOT / 'results/freesite5_1813_20261126'
PRIOR = previous.OUT
MISSES = ('open-en1', 'open-fi1')
JOINT = ('open-en0', 'hold-en-3', 'open-fi1', 'open-en1', 'shuffle-en')
LIMIT = 14400


def checkpoint(name, **fields):
    start = read(OUT / 'START.json')['start_awake']
    elapsed = awake() - start
    write(OUT / f'{name}.json', dict(utc=utc(), awake_seconds=round(elapsed, 3),
                                     remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields))
    print(name, fields.get('status'), fields.get('case'), round(elapsed, 3), flush=True)


def stage_begin(stage, seconds):
    start = read(OUT / 'START.json')['start_awake']
    label = f'STAGE{stage}_START'
    prior = read(OUT / f'{label}.json')
    end = prior['deadline_awake'] if prior else min(start + LIMIT - 180, awake() + seconds)
    if awake() >= end:
        raise TimeoutError(f'Stage {stage} awake limit')
    if not prior:
        checkpoint(label, status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def configure(end):
    with patch.multiple(historical, WORK=WORK, OUT=OUT, PRIOR_WORK=previous.WORK):
        h, fit, old = historical.configure(end)
    import fs1805_reader

    fs1805_reader.RULE = historical.PRIOR / 'READER_RULE.json'
    h.adapter.WORKER = ROOT / 'scripts/fs1813_worker.py'
    return h, fit, old


def checked(spec):
    return read(ROOT / verify(spec)['path'])


def verify_pins():
    archived = [*previous.verify_pins()]
    retained = read(PRIOR / 'RETENTION.json')['items']
    for item in retained:
        assert item['path'].startswith('generated/freesite4_1811/')
        verify(item)

    def names(path):
        return check_output(['git', 'ls-tree', '-r', '--name-only', '073472679', '--', path],
                            cwd=ROOT, text=True).splitlines()

    tracked = [*names(str(PRIOR.relative_to(ROOT))), 'notes/FREESITE4_20261126.md']
    tracked.extend(f'scripts/fs1811_{name}.py' for name in
                   ('bank', 'checks', 'repair', 'run', 'stages', 'worker'))
    tracked.append('scripts/sh1723_footprint.c')
    for name in tracked:
        rev = '6ceee4c52' if name.endswith('sh1723_footprint.c') else '073472679'
        assert check_output(['git', 'show', f'{rev}:{name}'], cwd=ROOT) == (ROOT / name).read_bytes(), name
    assert archived == read(PRIOR / 'STAGE0.json')['pins']
    return dict(historical=len(archived), retained=len(retained), tracked=len(tracked))


def stage0(h):
    from fs1795_checks import blind_packet

    pins = verify_pins()
    cases = {}
    for label in ('1811-Finnish', '1808-supplied-moves', 'fresh-known-key'):
        if label in (saved := (read(OUT / 'STAGE0.json') or {}).get('cases', {})):
            cases[label] = saved[label]
            continue
        checkpoint('STAGE0_CASE', status='REPLAY', case=label, free_bytes=free_disk())
        h.require_time()
        seed = None
        if label == '1811-Finnish':
            source = read(PRIOR / 'STAGE2_DECISION_open-fi1.json')
            packet = checked(source['input'])['packet']
            key = checked(source['witness'])
        elif label == '1808-supplied-moves':
            source = read(historical.OUT / 'SHORT_PATHS.json')['cases']['open-en1']['move_row_oracle']['decision']
            packet = checked(source['source'])['packet']
            key = checked(source['witness'])
        else:
            freeze = read(ROOT / 'results/freesite_1795_20261125/fs1795_freeze.json')
            practice, books = h.practice({'en0': freeze['roster']['books']['en0']})
            with patch.object(h.plants, 'seed', lambda text: int.from_bytes(
                    sha256(f'FREESITE5_1813/{text}'.encode()).digest()[:8], 'big')):
                packet, key, info = h.plants.draw(practice, books['en0'], 'L1249', 'no-adjacent', label)
            seed = info['seed']
            key['sites'] = packet['sites']
            packet = blind_packet(packet, h.CUTS)
        source = WORK / 'inputs' / f'fs1813-{label}.json'
        attempt = len(list((WORK / 'workers').glob(f'fs1813-{label}*.json')))
        dest = WORK / 'workers' / f'fs1813-{label}-{attempt}.json'
        write(source, dict(tag=label, key=key, packet=packet, menus=[[p] for p in key['sites']]))
        timing = h.simple_worker(f'fs1813-{label}-{attempt}', 'frozen-roundtrip', 150, source, dest)
        row = read(dest)
        assert timing['status'] == 'FINISHED' and timing['peak_sampled_threads'] == 1, timing
        assert row['eligible'] and row['replay'] == dict(messages=9, letters=1027, forward=True, reverse=True), row
        cases[label] = dict(replay=row, timing=timing, input=pin(source), output=pin(dest), draw_seed=seed)
        checkpoint('STAGE0', status='RUNNING', pins=pins, cases=cases)
    checkpoint('STAGE0', status='PASS', pins=pins, cases=cases)


def main(stage):
    end = stage_begin(stage, {0: LIMIT, 1: 4200, 2: 7200, 3: LIMIT}[stage])
    try:
        h, fit, old = configure(end)
        if stage == 0:
            stage0(h)
        else:
            assert read(OUT / f'STAGE{stage - 1}.json')['status'] == 'PASS'
            from fs1813_stages import stages
            stages[stage](h, fit, old)
    except Exception as error:
        current = read(OUT / f'STAGE{stage}.json') or {}
        errors = current.get('errors', []) + [repr(error)]
        checkpoint(f'STAGE{stage}', **(current | dict(status='ERROR', errors=errors)))
        raise


if __name__ == '__main__':
    import sys
    main(int(sys.argv[1]))
