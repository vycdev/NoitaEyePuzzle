"""Freeze, solve and seal the W393 cohort before grading the fresh answers."""
from collections import deque
from datetime import datetime
from itertools import chain
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

import cc2123_baseline as baseline
import cc2123_chain
from cc2123_common import launch, reap, stop
from dr2012_model import LENGTHS, N, SPACE
from ft1578_runtime import ROOT, awake, environment, pin, read, task_info, verify, write
from jl1966_cases import pattern
import mp2130_engine as engine
import mp2130_formula
from sz1996_practice import digest

from audit import apply_key, check_toys, check_twin, independent_replay, shape_legal
from factored import FactoredFormula
from packets import BOOK, FRAME, NAMESPACE, RESULTS, WORK, create, frame_ok

WIDTHS = tuple(range(8, 17))
MOVE_LIMIT = 32
PROPOSAL_CPU = 360
CONTINUATION_CPU = 540
START = '2026-12-05T06:48:57Z'
FROZEN = ROOT / 'results/movepropose_2130_20261130/CC2130_FREEZE.json'
HERE = Path(__file__).resolve().parent


def utc():
    return subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()


def propose(packet, end, factory=FactoredFormula, limit=MOVE_LIMIT, budget=PROPOSAL_CPU, checkpoint=None):
    started = process_time()
    case = engine.project(packet)
    formula = factory(case, WIDTHS)
    build_cpu = process_time()-started
    queues = {width:[] for width in WIDTHS}
    todo = deque(width for width in WIDTHS if width not in formula.rejected)
    widths = {width:dict(status='UNKNOWN', count_status='UNKNOWN', count=0) for width in WIDTHS}
    for width, reason in formula.rejected.items():
        widths[width].update(status='UNSAT', count_status='EXACT', reason=reason)
    order = []

    def snapshot(status):
        return dict(status=status, widths=widths, proposals=queues, order=order,
                    proposal_cpu_s=process_time()-started, build_cpu_s=build_cpu,
                    queries=formula.calls, shape=formula.shape(), awake_capped=awake()>=end)

    if checkpoint:
        checkpoint(snapshot('CPU_CAP'))
    try:
        while todo and len(order) < limit and process_time()-started < budget-0.8 and awake() < end:
            any_width = formula.calls % 2 == 0 and len(todo) > 1
            width = todo[0] if any_width else todo.popleft()
            status, witness = formula.query(None if any_width else width, 420)
            if status is False:
                for closed in list(todo) if any_width else [width]:
                    row = widths[closed]
                    row.update(status='SAT' if row['count'] else 'UNSAT', count_status='EXACT')
                if any_width:
                    todo.clear()
                if checkpoint:
                    checkpoint(snapshot('CPU_CAP'))
                continue
            if not any_width:
                todo.append(width)
            if status is not True:
                continue
            deck, sites, move = witness
            selected = engine.width_of(move)
            if not any_width:
                assert selected == width
            assert shape_legal(N, move, sites, WIDTHS)
            assert apply_key(deck, move, sites, case['prefixes']) == case['ciphertext']
            formula.block(selected, move)
            seed_deck = engine.starter(case, witness, packet['ticket'])
            assert apply_key(seed_deck, move, sites, case['prefixes']) == case['ciphertext']
            order.append(move)
            queues[selected].append(dict(move=move, deck=seed_deck, witness_sites=sites))
            widths[selected]['status'] = 'SAT'
            widths[selected]['count'] += 1
            if checkpoint:
                checkpoint(snapshot('CPU_CAP'))
    finally:
        final = snapshot('CPU_CAP')
        formula.close()
    status = ('EXHAUSTED' if not todo else 'COVERED_32' if len(order) == limit else 'CPU_CAP')
    if awake() >= end and status == 'CPU_CAP':
        status = 'TASK_DEADLINE'
    assert len(set(order)) == len(order)
    return final | {'status':status, 'proposal_cpu_s':process_time()-started}


def guarded_proposal(folder, end, variant):
    command = [sys.executable, '-B', str(__file__), variant, str(folder), str(end)]
    python_path = os.pathsep.join((str(ROOT / 'scripts'), str(HERE)))
    with patch.dict(os.environ, {'PYTHONPATH':python_path}):
        job = launch(command, folder, 'proposal-process')
    memory_capped = False
    try:
        while (receipt := reap(job, end)) is None:
            if task_info(job[0].pid)[0] >= (5 << 30):
                memory_capped = True
                job[0].kill()
            sleep(.10)
    finally:
        stop(job)
    if receipt['returncode'] == 0:
        output = read(folder / 'proposal-complete.json')
        assert output is not None
    elif receipt['returncode'] == -signal.SIGPROF or memory_capped:
        output = read(folder / 'proposal-progress.json')
        if output is None:
            widths = {w:dict(status='UNKNOWN', count_status='UNKNOWN', count=0) for w in WIDTHS}
            output = dict(status='CPU_CAP', widths=widths, proposals={}, order=[], build_cpu_s=None,
                          queries=0, shape={}, awake_capped=False)
        output['proposal_cpu_s'] = receipt['cpu_s']
        output['hard_cpu_stop'] = not memory_capped
        if memory_capped:
            output['status'] = 'MEMORY_CAP'
    else:
        raise RuntimeError(job[2].read_text()[-3000:])
    output['proposal_worker_cpu_s'] = receipt['cpu_s']
    return output


def proposal_worker(folder, end, factory):
    signal.setitimer(signal.ITIMER_PROF, max(.01, PROPOSAL_CPU - .5 - process_time()))
    packet = read(folder / 'packet.json')
    result = propose(packet, end, factory=factory,
                     checkpoint=lambda row:write(folder / 'proposal-progress.json', row))
    write(folder / 'proposal-complete.json', result)
    signal.setitimer(signal.ITIMER_PROF, 0)


def continue_ticket(packet, folder, end, proposal):
    build = read(RESULTS / 'native_build.json')
    if not build or not build.get('models'):
        write(folder / 'result.json', dict(status='CONTINUATION_BLOCKED', legal_key=None,
                                           cpu_s=proposal['proposal_cpu_s']))
        return
    build_dir = WORK / 'build'
    for artifact in [*build['compiled'].values(), *build['models']]:
        verify(artifact)
    budget = min(CONTINUATION_CPU - 1, 899 - proposal['proposal_cpu_s'])
    with (patch.object(baseline, 'BUILD', build_dir),
          patch.object(cc2123_chain, 'SHEET_CPU', budget),
          patch.object(cc2123_chain, 'REPAIR_RESERVE', 300)):
        engine.judge_pipeline({'sheet':engine.judge_steps(packet, folder, end, proposal, proposal_cpu=0)}, end)


def worker(folder, end):
    packet = read(folder / 'packet.json')
    output = guarded_proposal(folder, end, 'factored')
    write(folder / 'proposals.json', output)
    print(f'{utc()} {output["status"]}, {len(output["order"])} moves, {output["proposal_cpu_s"]:.2f} CPU s', flush=True)
    continue_ticket(packet, folder, end, output)


def run_tickets(tickets, end):
    pending = deque(row['ticket'] for row in tickets)
    active = {}
    failures = {}
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < end:
                ticket = pending.popleft()
                folder = WORK / 'cohort' / ticket
                with (folder / 'worker.log').open('w') as stream:
                    proc = subprocess.Popen([sys.executable, '-B', str(__file__), 'worker', str(folder), str(end)],
                                            cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                            start_new_session=True)
                active[ticket] = proc
            if not active:
                break
            for ticket, proc in list(active.items()):
                rc = proc.poll()
                if rc is None:
                    rss, _, _ = task_info(proc.pid)
                    if rss >= (5 << 30) or awake() >= end:
                        failures[ticket] = 'MEMORY_CAP' if rss >= (5 << 30) else 'TASK_DEADLINE'
                        os.killpg(proc.pid, signal.SIGKILL)
                    continue
                if rc and ticket not in failures:
                    failures[ticket] = f'WORKER_EXIT_{rc}'
                print(f'{utc()} {ticket} finished with return code {rc}', flush=True)
                del active[ticket]
            sleep(.25)
    finally:
        for proc in active.values():
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
    failures.update(dict.fromkeys(pending, 'TASK_DEADLINE'))
    return failures


def artifacts(tickets, failures):
    sealed = {}
    for ticket in tickets:
        label = ticket['ticket']
        folder = WORK / 'cohort' / label
        files = [folder / name for name in ('proposals.json', 'result.json', 'worker.log')]
        sealed[label] = dict(files={p.name:pin(p) for p in files if p.exists()}, error=failures.get(label))
    write(RESULTS / 'seal.json', dict(utc=utc(), tickets=sealed))
    return sealed


def gauged_move(key):
    space = key['sites'][SPACE]
    return [(key['row'][(i + space) % N] - space) % N for i in range(N)]


def grade(tickets, truth, admissions, sealed):
    base = WORK / 'cohort'
    output_texts = {}
    rows = {}
    by_group = {}
    for ticket in tickets:
        label = ticket['ticket']
        folder = base / label
        answer = truth[label]
        assert digest(answer) == ticket['answer_commitment']
        assert not (folder / 'answer.json').exists()
        for receipt in sealed[label]['files'].values():
            verify(receipt)
        write(folder / 'answer.json', answer)
        packet = read(folder / 'packet.json')
        proposal = read(folder / 'proposals.json') or {'status':'NOT_RUN','order':[],'widths':{},'shape':{}}
        result = read(folder / 'result.json') or {}
        by_group.setdefault(answer['group'], {})[answer['arm']] = packet
        judges = result.get('judges', [])
        ranked = sorted(judges, key=lambda row: (row['exact_S'], row['width'], row['move']))
        moves = [item['move'] for item in ranked]
        score = dict(ticket=label, arm=answer['arm'], group=answer['group'],
                     proposal_status=proposal['status'], proposed=len(proposal['order']),
                     build_cpu_s=proposal.get('build_cpu_s'), proposal_cpu_s=proposal.get('proposal_cpu_s'),
                     continuation_status=result.get('status', 'NOT_RUN'), continuation_cpu_s=result.get('cpu_s'),
                     queries=proposal.get('queries'), widths=proposal['widths'], shape=proposal['shape'],
                     judged=len(judges), finalists=len(result.get('repairs', [])),
                     best_depth=max((r['depth'] for r in judges + result.get('repairs', [])), default=0),
                     selected=False, error=sealed[label]['error'])
        assert frame_ok(packet['glyphs'])
        if answer['arm'] == 'plant':
            true = gauged_move(answer['key'])
            score.update(size=engine.width_of(true), generating_width_status=proposal['widths'].get(str(engine.width_of(true))),
                         discovery_rank=proposal['order'].index(true)+1 if true in proposal['order'] else None,
                         short_score_rank=moves.index(true)+1 if true in moves else None,
                         verified_plant_cells=independent_replay(answer['key'], answer['plain'], packet['glyphs'], WIDTHS),
                         correct=0, qualified_text=False)
        selected = result.get('legal_key')
        if selected:
            text = selected['plaintext']
            crib = pattern([row[:30] for row in text], SPACE)[0]
            score.update(selected=True, crib_equal=crib == packet['crib'],
                         replayed=independent_replay(selected['key'], text, packet['glyphs'], WIDTHS))
            output_texts[label] = [''.join('abcdefghijklmnopqrstuvwxyz '[a] for a in row) for row in text]
            if answer['arm'] == 'plant':
                correct = sum(a == b for a,b in zip(chain.from_iterable(text),
                                                    chain.from_iterable(answer['plain']), strict=True))
                score.update(correct=correct, qualified_text=correct >= 1007 and score['crib_equal'],
                             exact=correct == 1027, residual_equivalence_witness=correct < 1027)
        rows[label] = score
    for group, arms in by_group.items():
        assert arms['plant']['glyphs'] == arms['wrong']['glyphs']
        assert arms['plant']['crib'] != arms['wrong']['crib']
        assert arms['plant']['crib'] == arms['euler']['crib']
        admissions[group-1]['independent_euler_changed_cells'] = check_twin(arms['plant']['glyphs'], arms['euler']['glyphs'])
    write(RESULTS / 'cohort.json', dict(utc=utc(), admissions=admissions, by_ticket=rows, selected_texts=output_texts))


def run():
    # Global ceiling leaves writing time before the 3-hour user deadline.
    remaining = 9900 - (datetime.fromisoformat(utc())-datetime.fromisoformat(START)).total_seconds()
    end = awake() + remaining
    assert remaining > 900
    assert not (RESULTS / 'seal.json').exists()
    protocol = read(FROZEN)
    verified = [verify(row) for row in [*protocol['source'], *protocol['frozen_2123']]
                if row['path'].startswith('scripts/')]
    from pysat import __version__ as sat_version
    write(RESULTS / 'freeze.json', dict(utc=utc(), protocol=pin(ROOT / 'notes/work/WORK_W393.md'),
                                       source=[pin(path) for path in sorted(HERE.glob('*.py'))],
                                       frozen_dependencies=verified, widths=WIDTHS, move_limit=MOVE_LIMIT,
                                       proposal_cpu=PROPOSAL_CPU, continuation_cpu=CONTINUATION_CPU,
                                       namespace=NAMESPACE, book=pin(BOOK), geometry=pin(FRAME),
                                       python=sys.version.split()[0], pysat=sat_version))
    toys = check_toys()
    write(RESULTS / 'toys.json', toys)
    print(f'{utc()} {len(toys["cases"])} exhaustive toy audits passed', flush=True)
    tickets, truth, admissions = create(WORK / 'cohort', end)
    print(f'{utc()} {len(tickets)} opaque ticket inputs admitted and committed', flush=True)
    failures = run_tickets(tickets, end)
    sealed = artifacts(tickets, failures)
    print(f'{utc()} all ticket outputs sealed', flush=True)
    grade(tickets, truth, admissions, sealed)
    print(f'{utc()} grades written', flush=True)


if __name__ == '__main__':
    environment(WORK / 'tmp')
    if len(sys.argv) > 1:
        _, mode, directory, deadline = sys.argv
        folder, end = Path(directory), float(deadline)
        if mode == 'worker':
            worker(folder, end)
        else:
            assert mode in ('factored', 'original')
            factory = FactoredFormula if mode == 'factored' else mp2130_formula.SelectorFormula
            proposal_worker(folder, end, factory)
    else:
        run()
