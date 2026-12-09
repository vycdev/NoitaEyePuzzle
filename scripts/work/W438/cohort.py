"""Freeze, dispatch and seal the W438 gate, retaining answers in evaluator memory."""
from collections import deque
from datetime import datetime
import os
import signal
import subprocess
import sys
from time import sleep

from ft1578_runtime import ROOT, awake, environment, pin, read, task_info, verify, write
from run import utc
from solve import CONFLICTS, CONTINUATION, FULL_CAP, MEMORY, MOVE_CAP, PROPOSAL, PROPOSAL_PROCESS
from source import NAMESPACE, RESULTS, WORK, create_fresh, packets

HERE = ROOT / 'scripts/work/W438'
START = '2026-12-09T19:48:19Z'
from sz1996_practice import digest


def freeze():
    if (RESULTS / 'freeze.json').exists():
        raise FileExistsError('This gate has already been frozen')
    from pysat import __version__ as pysat_version

    native = read(RESULTS / 'native_build.json')
    for spec in (*native['compiled'].values(), *native['models'], *native['training']):
        verify(spec)
    published = read(RESULTS / 'preflight.json')
    verify(published['menu'])
    verify(published['toys'])
    assert len(published['development']) == 4
    protocol = RESULTS / 'protocol.md'
    protocol.write_bytes((ROOT / 'notes/work/WORK_W438.md').read_bytes())
    support = [
        ROOT / 'scripts/work/W393' / name for name in ('audit.py', 'factored.py', 'native.py',
                                                       'packets.py', 'run.py')]
    support += [ROOT / 'scripts/work/W412' / name for name in ('schedule.py', 'verify_run.py',
                                                               'wrong_root_audit.py')]
    support += [ROOT / 'scripts' / name for name in (
        'mp2130_engine.py', 'mp2130_formula.py', 'cc2123_chain.py', 'cc2123_baseline.py',
        'cc2123_common.py', 'cc2123_opening.py', 'dr2012_model.py', 'eg1279_generator.py',
        'pl1988_model.py', 'cd2089_run.py', 'jl1966_cases.py', 'br2061_grade.py', 'ft1578_runtime.py',
        'cz1760_packets.py', 'cz1759_sources.py', 'nj1775_model.py', 'ra1941_model.py',
        'cm1959_model.py', 'jc1962_model.py', 'mf1956_model.py')]
    record = dict(utc=utc(), namespace=NAMESPACE, python=sys.version.split()[0], pysat=pysat_version,
                  protocol=pin(protocol), book=pin(packets.BOOK), menu=published['menu'],
                  preflight=pin(RESULTS / 'preflight.json'),
                  native_build=pin(RESULTS / 'native_build.json'),
                  scripts=[pin(src) for src in sorted(HERE.glob('*.py'))],
                  support=[pin(src) for src in support],
                  budgets=dict(proposal=PROPOSAL, proposal_child_cutoff=PROPOSAL_PROCESS,
                               continuation=CONTINUATION, conflicts=CONFLICTS, short_pass=MOVE_CAP,
                               short_cpu_s=7, full_pass=FULL_CAP, concurrent_heavy=2),
                  gate=dict(plants=4, minimum_pass=3, correct_minimum=1007, total_characters=1027,
                            max_readable_euler=0, legal_replay=True, certify_all_residuals=True))
    write(RESULTS / 'freeze.json', record)
    return record


def dispatch(cases, end):
    pending = deque(row['ticket'] for row in cases)
    active = {}
    failed = {}
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < end:
                ticket = pending.popleft()
                folder = WORK / 'tickets' / ticket
                with (folder / 'worker.log').open('x') as log:
                    command = [sys.executable, '-B', str(HERE / 'solve.py'), 'solve',
                               str(folder), str(end)]
                    active[ticket] = subprocess.Popen(command, cwd=ROOT, stdout=log,
                                                       stderr=subprocess.STDOUT, start_new_session=True)
            if not active:
                break
            for ticket, proc in list(active.items()):
                code = proc.poll()
                if code is None:
                    rss, _, _ = task_info(proc.pid)
                    if awake() >= end or rss >= MEMORY:
                        failed[ticket] = 'DEADLINE' if awake() >= end else 'MEMORY_CAP'
                        os.killpg(proc.pid, signal.SIGKILL)
                    continue
                folder = WORK / 'tickets' / ticket
                summary = read(folder / 'summary.json')
                if code or summary is None:
                    failed.setdefault(ticket, f'WORKER_EXIT_{code}')
                print(utc(), ticket, failed[ticket] if ticket in failed else
                      (summary['proposal']['status'], summary['continuation']['status']), flush=True)
                del active[ticket]
            sleep(.25)
    finally:
        for proc in active.values():
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
    failed.update(dict.fromkeys(pending, 'DEADLINE_NOT_LAUNCHED'))
    return failed


def seal(cases, failed):
    sealed = {}
    for case in cases:
        ticket = case['ticket']
        folder = WORK / 'tickets' / ticket
        files = [pin(p) for p in sorted(folder.rglob('*')) if p.is_file()]
        sealed[ticket] = dict(files=files, failure=failed.get(ticket))
    path = RESULTS / 'seal.json'
    write(path, dict(utc=utc(), tickets=sealed, freeze=pin(RESULTS / 'freeze.json'),
                     inputs=pin(RESULTS / 'inputs.json')))
    for outcome in sealed.values():
        for receipt in outcome['files']:
            verify(receipt)
    return pin(path)


def main():
    environment(WORK / 'tmp')
    seconds = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START)).total_seconds()
    end = awake() + 4500 - seconds
    assert end - awake() > 900 and not (WORK / 'tickets').exists()
    frozen = freeze()
    print(utc(), 'wrote freeze', digest(frozen), flush=True)
    cases, answers, admissions = create_fresh(read(RESULTS / 'menu.json')['entries'], end)
    print(utc(), 'admitted', len(cases), 'opaque cases', flush=True)
    failed = dispatch(cases, end)
    output_seal = seal(cases, failed)
    print(utc(), 'sealed', len(cases), 'outputs', output_seal['sha256'], flush=True)
    for row in cases:
        assert digest(answers[row['ticket']]) == row['answer_commitment']
    write(WORK / 'reveal.json', dict(utc=utc(), seal=output_seal, answers=answers, admissions=admissions))
    print(utc(), 'fresh answer commitments verified and revealed', flush=True)


if __name__ == '__main__':
    main()
