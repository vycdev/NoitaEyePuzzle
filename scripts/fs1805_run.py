"""Run and checkpoint the step 1805 synthetic practice reader."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shutil
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite2_1805'
OUT = ROOT / 'results/freesite2_1805_20261126'
OLD_WORK = ROOT / 'generated/freesite_1795'
OLD_OUT = ROOT / 'results/freesite_1795_20261125'
START_UTC = '2026-11-26T01:54:47+00:00'
STAGE_LIMIT = 4800
HARD_LIMIT = 14400
CLOSEOUT = 180


def start():
    path = OUT / 'START.json'
    if row := read(path):
        return row
    elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
    row = dict(start_utc=START_UTC, start_awake=awake() - elapsed,
               free_bytes=free_disk(), initial_df_available='123 GiB', hard_awake_seconds=HARD_LIMIT,
               workers=1, footprint_bytes=5 << 30, disk_floor_bytes=6 << 30)
    write(path, row)
    return row


def checkpoint(name, **fields):
    elapsed = awake() - start()['start_awake']
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(HARD_LIMIT - elapsed, 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status'), row['awake_seconds'], flush=True)
    return row


def stage_begin(name, cap=HARD_LIMIT):
    path = OUT / f'{name}_START.json'
    if row := read(path):
        return row['deadline_awake']
    ceiling = start()['start_awake'] + HARD_LIMIT - CLOSEOUT
    end = min(ceiling, awake() + cap)
    if awake() >= end:
        raise TimeoutError('No awake time remains for this stage')
    checkpoint(f'{name}_START', status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def configure(end):
    for item in ('assets', 'inputs', 'workers', 'sources', 'tmp'):
        (WORK / item).mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').write_text('*\n')
    environment(WORK / 'tmp')
    import ho1783_run as h
    import js1789_run as fit
    import fs1795_run as old

    for path in (OLD_WORK / 'assets').iterdir():
        if path.is_file() and not (WORK / 'assets' / path.name).exists():
            shutil.copy2(path, WORK / 'assets' / path.name)
    for path in (OLD_WORK / 'sources').glob('pg*.txt'):
        if path.name in {'pg13920.txt', 'pg18115.txt', 'pg1874.txt', 'pg2305.txt',
                         'pg394.txt', 'pg766.txt', 'pg79167.txt'}:
            if not (WORK / 'sources' / path.name).exists():
                shutil.copyfile(path, WORK / 'sources' / path.name)
    for name in ('proposal-footprint', 'kernels.dylib'):
        if not (WORK / name).exists():
            shutil.copy2(OLD_WORK / name, WORK / name)
    h.WORK, h.OUT, h.ASSETS, h.ACTIVE = WORK, OUT, WORK / 'assets', end
    h.setup()
    h.adapter.WORKER = ROOT / 'scripts/fs1805_worker.py'
    fit.WORK, fit.LIB = WORK, WORK / 'assets/js1789.dylib'
    old.WORK = WORK
    return h, fit, old


def from_pin(spec):
    return read(ROOT / verify(spec)['path'])


def generated_truth(h, tag, frozen):
    from fs1795_checks import seed

    practice, books = h.practice(frozen['roster']['books'])
    with patch.object(h.plants, 'seed', lambda label: seed(f"{frozen['seeds'][tag]}/{label}")):
        packet, key, draw = h.plants.draw(practice, books[tag.split('-')[1]], 'L1249', 'no-adjacent', tag)
    path = WORK / 'inputs' / f'{tag}.historical-answer.json'
    write(path, dict(packet=packet, key=key, draw=draw))
    manifest = read(OLD_OUT / 'fs1795_opened_inputs.json')
    verify(manifest['answers'][tag], path)
    return packet, key


def stage0(h, old):
    from fs1795_checks import blind_packet
    from fs1795_reader import certify
    from fm1577_common import decrypt
    from sc1409_replay_io import text_hash
    from hashlib import sha256
    from subprocess import check_output

    h.require_time()
    old_freeze = OLD_OUT / 'fs1795_freeze.json'
    frozen = read(old_freeze)
    archived = check_output(['git', 'show', f'89029a2f2:{old_freeze.relative_to(ROOT)}'])
    assert archived == old_freeze.read_bytes()
    specs = frozen['sources'] + [frozen[k] for k in ('rule_file', 'frozen_v4w', 'proposal_schedule')]
    checked = [verify(spec) for spec in specs]
    manifest = read(OLD_OUT / 'fs1795_replay_packets.json')
    native = [*manifest['native'].values(), frozen['native_fitter']]
    checked.extend(verify(spec, WORK / Path(spec['path']).relative_to(OLD_WORK.relative_to(ROOT)))
                   for spec in native)
    candidates = read(OLD_OUT / 'fs1795_certificates.json')['cases']
    rows = {}
    for tag in ('dev-fi-2', 'open-fi0'):
        checkpoint('STAGE0_CASE', status='RUNNING', case=tag)
        h.require_time()
        certified = candidates[tag]
        spec = certified['solver_input']
        data = from_pin(spec)
        data_packet = data['packet']
        if tag == 'open-fi0':
            packet, truth = generated_truth(h, tag, frozen)
            assert blind_packet(packet, h.CUTS) == data_packet
        else:
            truth = read(OLD_WORK / 'inputs' / f'{tag}.key.json')
        key = {field: certified[field] for field in ('sites', 'q', 'T')}
        key['plaintext'] = decrypt(data_packet['ciphertext'], key['q'], key['T'], key['sites'])
        assert text_hash(key['plaintext']) == certified['text_sha256']
        replay = certify(data_packet, key)
        row = old.read_case(h, f'check-{tag}', data_packet, {'menus': data['menus']}, data['proposal'], 125)
        assert row['status'] == 'LEGAL_KEY', row
        grade = old.inspect_grade(data_packet, truth, row)
        assert grade['correct'] == certified['grade']['correct'] and grade['replays'] == 9
        rows[tag] = dict(certificate=replay, solver=row, grade=grade, pinned_input=spec)
    checkpoint('STAGE0_CASE', status='RUNNING', case='fresh-known-key')
    h.require_time()
    _, books = h.practice(frozen['roster']['books'])
    practice = h.plants.source_practice(books)
    label = 'fs1805-fresh-known-key'
    with patch.object(h.plants, 'seed', lambda word: int.from_bytes(sha256(f'{label}/{word}'.encode()).digest()[:8], 'big')):
        packet, key, draw = h.plants.draw(practice, books['en0'], 'L1249', 'no-adjacent', label)
    key['sites'] = packet['sites']
    source = WORK / 'inputs' / f'{label}.json'
    destination = WORK / 'workers' / f'{label}.json'
    write(source, dict(tag=label, key=key, packet=blind_packet(packet, h.CUTS),
                       menus=[[site] for site in packet['sites']]))
    timing = h.simple_worker(label, 'roundtrip', 100, source, destination)
    assert timing['status'] == 'FINISHED', timing
    rows[label] = dict(roundtrip=read(destination), timing=timing,
                       draw_seed=draw['seed'], input=pin(source))
    checkpoint('STAGE0', status='PASS', pins=checked, cases=rows, frozen_receipt=pin(old_freeze))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('stage0', 'oracle', 'stage1'))
    args = parser.parse_args()
    stage = 'STAGE1' if args.stage == 'oracle' else args.stage.upper()
    end = stage_begin(stage, STAGE_LIMIT if stage == 'STAGE1' else HARD_LIMIT)
    h, fit, old = configure(end)
    if args.stage == 'stage0':
        try:
            stage0(h, old)
        except (AssertionError, OSError, RuntimeError, ValueError) as error:
            checkpoint('STAGE0', status='FAIL', error=repr(error))
            raise
    elif args.stage == 'oracle':
        from fs1805_develop import oracles
        oracles(h, fit, old)
    else:
        from fs1805_develop import develop
        develop(h, fit, old)


if __name__ == '__main__':
    main()
