"""Freeze and seal W412 before handing the new answers to the grader."""
from collections import deque
from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import sleep
from unittest.mock import patch

from audit import check_toys
from ft1578_runtime import ROOT, awake, environment, pin, read, task_info, verify, write
import packets
from pl1988_model import Sheets
from run import utc
from schedule import BATCH_LAUNCH, EARLY_CONTINUATION_LAUNCH, EARLY_PROPOSAL_LAUNCH, HERE, WORK
from sz1996_practice import digest

RESULTS = ROOT / 'results/work/W412'
NAMESPACE = 'W412/20261205/early-v1'
START = '2026-12-05T10:17:59Z'
ARM_ORDER = ('early', 'batch')
GEOMETRY_FIELD = 'geometry.frame'


def create(end):
    frame = read(packets.FRAME)['geometry']['frame']
    geometry = {'path': str(packets.FRAME.relative_to(ROOT)), 'field': GEOMETRY_FIELD,
                'field_sha256': digest(frame)}
    factory = Sheets(frame, ())
    runes = packets.runos()
    old_windows = []
    for i, (start, stop) in enumerate(((0, 7), (7, 13), (13, 19), (19, 25))):
        group = runes[start:stop]
        occupied = []
        for arm in ('plant', 'wrong'):
            label = f'{packets.NAMESPACE}/cohort/{i+1}/{arm}'
            _, admitted = packets.draw_source(factory, group, occupied, label, arm == 'plant', end)
            old_windows.extend(admitted['windows'])
    assert len(old_windows) == 112

    def patched_pin(path):
        return geometry if path == packets.FRAME else pin(path)

    original = packets.draw_source

    def disjoint_draw(sheets, runes_here, occupied, label, wanted, deadline):
        if not occupied:
            start = 0
            for name, body in runes_here:
                occupied.extend(start + a for rune, a, _ in old_windows if rune == name)
                start += len(body)
        sheets.known_fragments.update(factory.known_fragments)
        return original(sheets, runes_here, occupied, label, wanted, deadline)

    with patch.multiple(packets, NAMESPACE=NAMESPACE, RESULTS=RESULTS, pin=patched_pin,
                        draw_source=disjoint_draw):
        tickets, answers, admissions = packets.create(WORK / 'tickets', end)
    write(RESULTS / 'reservations.json',
          dict(prior_windows=old_windows, prior_namespace=packets.NAMESPACE))
    return tickets, answers, admissions


def phase_boxes(tickets):
    for row in tickets:
        parent = WORK / 'tickets' / row['ticket']
        for mode in ARM_ORDER:
            box = parent / mode
            box.mkdir()
            os.link(parent / 'packet.json', box / 'packet.json')


def run_tickets(tickets, end):
    pending = deque((mode, row['ticket']) for mode in ARM_ORDER for row in tickets)
    active = {}
    failed = {}
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < end:
                mode, label = pending.popleft()
                box = WORK / 'tickets' / label / mode
                with (box / 'worker.log').open('w') as stream:
                    command = [sys.executable, '-B', str(HERE / 'schedule.py'), mode, str(box), str(end)]
                    active[mode, label] = subprocess.Popen(command, cwd=ROOT, stdout=stream,
                                                           stderr=subprocess.STDOUT, start_new_session=True)
            if not active:
                break
            for (mode, label), proc in list(active.items()):
                rc = proc.poll()
                if rc is None:
                    rss, _, _ = task_info(proc.pid)
                    if awake() >= end or rss >= 5 << 30:
                        failed[mode, label] = 'DEADLINE' if awake() >= end else 'MEMORY_CAP'
                        os.killpg(proc.pid, signal.SIGKILL)
                    continue
                box = WORK / 'tickets' / label / mode
                row = read(box / 'summary.json')
                if rc or not row:
                    failed.setdefault((mode, label), f'WORKER_EXIT_{rc}')
                print(f'{utc()} {mode} {label} {row["status"] if row else failed[mode,label]} '
                      f'{row["aggregate_cpu_s"]:.3f} CPU s' if row else
                      f'{utc()} {mode} {label} {failed[mode,label]}', flush=True)
                del active[mode, label]
            sleep(.25)
    finally:
        for proc in active.values():
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
    failed.update(dict.fromkeys(pending, 'DEADLINE'))
    return failed


def seal(tickets, failed):
    sealed = {}
    for row in tickets:
        label = row['ticket']
        sealed[label] = {}
        for mode in ARM_ORDER:
            box = WORK / 'tickets' / label / mode
            files = [pin(p) for p in sorted(box.rglob('*')) if p.is_file()]
            sealed[label][mode] = dict(files=files, failure=failed.get((mode, label)))
    path = RESULTS / 'seal.json'
    write(path, dict(utc=utc(), tickets=sealed))
    for arms in sealed.values():
        for arm in arms.values():
            for artifact in arm['files']:
                verify(artifact)
    return path


def freeze():
    receipt = read(RESULTS / 'native_build.json')
    for row in [*receipt['compiled'].values(), *receipt['models']]:
        checked = verify(row)
        assert checked['sha256'] == row.get('frozen_sha256', row['sha256'])
    names = ('cohort.py', 'schedule.py', 'build.py')
    support = [*sorted((ROOT / 'scripts/work/W393').glob('*.py'))]
    support += [ROOT / 'scripts' / name for name in
                ('mp2130_engine.py', 'mp2130_formula.py', 'cc2123_chain.py',
                 'cc2123_baseline.py', 'cc2123_common.py', 'cc2123_opening.py',
                 'cd2089_run.py', 'pl1988_model.py', 'dr2012_model.py',
                 'ft1578_runtime.py', 'br2061_grade.py', 'jl1966_cases.py')]
    from pysat import __version__ as sat_version

    protocol = RESULTS / 'protocol.md'
    protocol.write_bytes((ROOT / 'notes/work/WORK_W412.md').read_bytes())
    write(RESULTS / 'freeze.json',
          dict(utc=utc(), namespace=NAMESPACE,
               gate='W412 supplied-crib only, 3/4 plants >=1007/1027 and legal replay; 0/8 readable controls',
               protocol=pin(protocol), scripts=[pin(HERE / name) for name in names],
               support=[pin(p) for p in support], build=pin(RESULTS / 'native_build.json'),
               python=sys.version.split()[0], pysat=sat_version,
               proposal_limit_cpu_s=360, continuation_limit_cpu_s=540, batch_limit_cpu_s=180,
               launch_cpu_s=[EARLY_PROPOSAL_LAUNCH, EARLY_CONTINUATION_LAUNCH, BATCH_LAUNCH],
               limit_moves=32, conflicts=420))


def main():
    environment(WORK / 'tmp')
    remaining = 9900 - (datetime.fromisoformat(utc()) - datetime.fromisoformat(START)).total_seconds()
    end = awake() + remaining
    assert remaining > 900 and not (WORK / 'tickets').exists()
    freeze()
    toys = check_toys()
    write(RESULTS / 'toys.json', toys)
    print(f'{utc()} {len(toys["cases"])} exhaustive finite projection comparisons passed', flush=True)
    tickets, answers, admissions = create(end)
    phase_boxes(tickets)
    print(f'{utc()} {len(tickets)} opaque inputs admitted', flush=True)
    failed = run_tickets(tickets, end)
    seal_file = seal(tickets, failed)
    print(f'{utc()} committed all outputs to {seal_file.relative_to(ROOT)}', flush=True)
    for row in tickets:
        assert digest(answers[row['ticket']]) == row['answer_commitment']
    write(WORK / 'reveal.json', dict(utc=utc(), seal=pin(seal_file), truth=answers, admissions=admissions))
    print(f'{utc()} fresh answer commitments verified and revealed', flush=True)


if __name__ == '__main__':
    main()
