"""Freeze W431 inputs, supervise opaque workers, and seal before reveal."""
from collections import deque
from datetime import datetime
from itertools import pairwise
import os
from pathlib import Path
from random import Random
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

from audit import check_toys
import cohort as prior
from cz1759_model import prefix_lengths
from dr2012_model import LENGTHS, SPACE, replay
from ft1578_runtime import ROOT, awake, environment, pin, read, task_info, verify, write
from jl1966_cases import pattern
import packets
from pl1988_model import Sheets, seed
from run import gauged_move, utc
from sz1996_practice import digest
from worker import (CONTINUATION_CAP, CONTINUATION_LAUNCH, DELAY_LAUNCH, DELAY_SLICE, HERE,
                    MOVE_LIMIT, PROPOSAL_CAP, PROPOSAL_LAUNCH, RESULTS, WORK, json_lines)

NAMESPACE = 'W431/20261209/short-first-v1'
START = '2026-12-09T18:09:02Z'
OLD = ROOT / 'results/work/W412'
STRATA = ((0, 7), (7, 13), (13, 19), (19, 25))
GEOMETRY_FIELD = 'geometry.frame'


def geometry_pin(frame):
    info = dict(path=str(packets.FRAME.relative_to(ROOT)), field=GEOMETRY_FIELD,
                field_sha256=digest(frame))
    assert info == read(OLD / 'inputs.json')['geometry']
    return info


def occupied_offsets(group, windows):
    occupied = []
    offset = 0
    for name, body in group:
        occupied.extend(offset + lo for rune, lo, _ in windows if rune == name)
        offset += len(body)
    return occupied


def reserve(factory, groups, end):
    """Reconstruct only source intervals using the archived samplers, never old keys."""
    previous = []
    by_stage = {}
    for namespace in (packets.NAMESPACE, prior.NAMESPACE):
        current = []
        for i, group in enumerate(groups, 1):
            occupied = occupied_offsets(group, previous)
            for kind in ('plant', 'wrong'):
                label = f'{namespace}/cohort/{i}/{kind}'
                _, info = packets.draw_source(factory, group, occupied, label, kind == 'plant', end)
                current.extend(info['windows'])
        assert len(current) == 112
        if namespace == packets.NAMESPACE:
            assert current == read(OLD / 'reservations.json')['prior_windows']
        previous.extend(current)
        by_stage[namespace] = current
    return by_stage, previous


def create(frame, end):
    started = process_time()
    runos = packets.runos()
    groups = [runos[lo:hi] for lo, hi in STRATA]
    factory = Sheets(frame, ())
    by_stage, previous = reserve(factory, groups, end)
    admissions = []
    tickets = []
    truth = {}

    def check_deadline():
        if awake() >= end:
            raise TimeoutError('Packet admission deadline')

    for i, group in enumerate(groups, 1):
        label = f'{NAMESPACE}/cohort/{i}'
        occupied = occupied_offsets(group, previous)
        plain, source = packets.draw_source(factory, group, occupied, f'{label}/plant', True, end)
        width = Random(seed(f'{label}/width')).randint(8, 16)
        for attempt in range(1, 129):
            with patch('cd2089_run.check', check_deadline):
                key, raw, move_draws = packets.draw_cipher(plain, NAMESPACE, f'{label}/key/{attempt}', width,
                                                            align_glyph=False)
            glyphs, key, first = packets.rename_wire(raw, key)
            if packets.frame_ok(glyphs):
                break
        else:
            raise RuntimeError(f'{label}: full inventory/framing admission failed')
        assert prefix_lengths(glyphs) == factory.forks
        assert replay(key, plain, glyphs) == LENGTHS
        crib = pattern([row[:30] for row in plain], SPACE)[0]
        euler, draws = packets.euler_sheet(glyphs, label)
        info = dict(group=i, runos=[roman for roman, _ in group], width=width, source=source,
                    key_attempt=attempt, legal_move_draws=move_draws, label_before_rename=first,
                    euler_draws=draws)
        admissions.append(info)
        for role, wire in (('plant', glyphs), ('euler', euler)):
            ticket = f'{seed(f"{label}/ticket/{role}"):064x}'[:16]
            box = WORK / 'tickets' / ticket
            box.mkdir(parents=True, exist_ok=False)
            path = box / 'packet.json'
            write(path, dict(ticket=ticket, glyphs=wire, crib=crib))
            answer = dict(role=role, group=i, details=info)
            if role == 'plant':
                answer.update(key=key, plain=plain)
            truth[ticket] = answer
            tickets.append(dict(ticket=ticket, packet=pin(path), answer_commitment=digest(answer)))
    tickets.sort(key=lambda t: t['ticket'])
    current = [window for info in admissions for window in info['source']['windows']]
    merged = sorted(previous + current)
    assert (len(previous), len(current), len(factory.known_fragments)) == (224, 56, 280)
    assert all(hi-lo == 136 for _, lo, hi in merged)
    assert all(a[0] != b[0] or a[2] <= b[1] for a, b in pairwise(merged))
    write(RESULTS / 'inputs.json', dict(tickets=tickets, book=pin(packets.BOOK), geometry=geometry_pin(frame),
                                        admission_cpu_s=process_time()-started))
    write(RESULTS / 'reservations.json', dict(prior=by_stage, fresh=current))
    return tickets, truth, admissions


def execute(mode, folders, end):
    pending = deque(folders)
    active = {}
    failures = {}
    while pending or active:
        try:
            while pending and len(active) < 2 and awake() < end:
                folder = pending.popleft()
                with (folder / 'worker.log').open('w') as stream:
                    argv = [sys.executable, '-B', str(HERE / 'worker.py'), mode, str(folder), str(end)]
                    active[folder] = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                                      start_new_session=True)
            if not active:
                break
            for folder, proc in list(active.items()):
                rc = proc.poll()
                if rc is None:
                    rss, _, _ = task_info(proc.pid)
                    if awake() >= end or rss >= 5 << 30:
                        failures[folder.name] = 'DEADLINE' if awake() >= end else 'MEMORY_CAP'
                        os.killpg(proc.pid, signal.SIGKILL)
                    continue
                if rc:
                    failures.setdefault(folder.name, f'WORKER_EXIT_{rc}')
                print(f'{utc()} {mode} {folder.name} {failures.get(folder.name, "COMPLETE")}', flush=True)
                del active[folder]
            sleep(.25)
        except BaseException:
            for proc in active.values():
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
            raise
    failures.update({box.name: 'DEADLINE' for box in pending})
    return failures


def seal(label, folders, failures):
    manifest = {}
    for folder in folders:
        artifacts = [pin(p) for p in sorted(folder.rglob('*')) if p.is_file()]
        manifest[folder.name] = dict(files=artifacts, failure=failures.get(folder.name))
    bulk = WORK / f'{label}_manifest.json'
    write(bulk, manifest)
    compact = RESULTS / f'{label}_seal.json'
    write(compact, dict(utc=utc(), manifest=pin(bulk), tickets={ticket: dict(
        file_count=len(row['files']), sha256=digest(row['files']), failure=row['failure'])
        for ticket, row in manifest.items()}))
    for row in manifest.values():
        for artifact in row['files']:
            verify(artifact)
    return compact


def diagnostic(tickets, truth, main_seal, end):
    boxes = []
    commitments = {}
    for item in tickets:
        ticket = item['ticket']
        answer = truth[ticket]
        if answer['role'] != 'plant':
            continue
        parent = WORK / 'tickets' / ticket
        moves = [r for r in json_lines(parent / 'events.jsonl') if r['kind'] == 'move']
        generating = gauged_move(answer['key'])
        real = next((r for r in moves if r['move'] == generating), None)
        if len(moves) < 10 or real is None:
            commitments[ticket] = dict(status='INELIGIBLE_TAPE', moves=len(moves), truth_found=real is not None)
            continue
        ordered = [r for r in moves if r != real][:9] + [real]
        folder = WORK / 'delay' / ticket
        folder.mkdir(parents=True)
        os.link(parent / 'packet.json', folder / 'packet.json')
        write(folder / 'moves.json', ordered)
        boxes.append(folder)
        commitments[ticket] = dict(status='ELIGIBLE', packet=pin(folder / 'packet.json'),
                                   moves=pin(folder / 'moves.json'))
    write(RESULTS / 'delay_inputs.json', dict(utc=utc(), main_seal=pin(main_seal), tickets=commitments))
    failed = execute('delay', boxes, end)
    return seal('delay', boxes, failed)


def freeze(frame):
    from pysat import __version__ as sat_version

    build = read(RESULTS / 'native_build.json')
    expected = read(OLD / 'native_build.json')
    for name, receipt in build['compiled'].items():
        assert verify(receipt)['sha256'] == expected['compiled'][name]['frozen_sha256']
    for receipt, old in zip(build['models'], expected['models'], strict=True):
        assert verify(receipt)['sha256'] == old['sha256']
    protocol = RESULTS / 'protocol.md'
    protocol.write_bytes((ROOT / 'notes/work/WORK_W431.md').read_bytes())
    files = [HERE / name for name in ('build.py', 'worker.py', 'experiment.py')]
    files += [ROOT / 'scripts/work/W412' / name for name in ('cohort.py', 'schedule.py', 'stress.py', 'verify_run.py')]
    files += [ROOT / 'scripts/work/W393' / name for name in ('audit.py', 'factored.py', 'native.py', 'packets.py', 'run.py')]
    files += [ROOT / 'scripts' / name for name in ('mp2130_engine.py', 'mp2130_formula.py',
              'cc2123_chain.py', 'cc2123_baseline.py', 'cc2123_common.py', 'cc2123_opening.py',
              'cd2089_run.py', 'pl1988_model.py', 'dr2012_model.py', 'ft1578_runtime.py',
              'br2061_grade.py', 'ec2055_probe.hpp', 'dh2050_replay.hpp', 'jl1966_cases.py')]
    write(RESULTS / 'freeze.json', dict(utc=utc(), namespace=NAMESPACE, protocol=pin(protocol),
                                        geometry=geometry_pin(frame), book=pin(packets.BOOK),
                                        prior_reservations=pin(OLD / 'reservations.json'),
                                        scripts=[pin(p) for p in files], build=pin(RESULTS / 'native_build.json'),
                                        python=sys.version.split()[0], pysat=sat_version,
                                        cap=[PROPOSAL_CAP, CONTINUATION_CAP, 60.],
                                        launch=[PROPOSAL_LAUNCH, CONTINUATION_LAUNCH, DELAY_LAUNCH],
                                        diagnostic_slice=DELAY_SLICE, moves=MOVE_LIMIT, conflicts=420))


def main():
    environment(WORK / 'tmp')
    elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START)).total_seconds()
    end = awake() + 9900 - elapsed
    assert elapsed < 9000 and not (WORK / 'tickets').exists()
    frame = read(packets.FRAME)['geometry']['frame']
    freeze(frame)
    toys = check_toys()
    write(RESULTS / 'toys.json', toys)
    print(f'{utc()} {len(toys["cases"])} finite move-projection comparisons passed', flush=True)
    tickets, truth, admissions = create(frame, end)
    print(f'{utc()} {len(tickets)} opaque W431 tickets admitted', flush=True)
    boxes = [WORK / 'tickets' / item['ticket'] for item in tickets]
    failed = execute('ticket', boxes, end)
    main_seal = seal('main', boxes, failed)
    print(f'{utc()} both main arms sealed', flush=True)
    delay_seal = diagnostic(tickets, truth, main_seal, end)
    for item in tickets:
        assert digest(truth[item['ticket']]) == item['answer_commitment']
    write(WORK / 'reveal.json', dict(utc=utc(), main_seal=pin(main_seal), delay_seal=pin(delay_seal),
                                     truth=truth, admissions=admissions))
    print(f'{utc()} diagnostic sealed and fresh truth revealed', flush=True)


if __name__ == '__main__':
    main()
