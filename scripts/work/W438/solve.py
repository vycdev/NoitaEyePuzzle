"""Blind four-mask proposals and the frozen two-stage continuation."""
from collections import deque
from contextlib import ExitStack
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

from audit import apply_key, shape_legal
import cc2123_baseline as baseline
import cc2123_chain as chain
import mp2130_engine as engine
from factored import FactoredFormula
from ft1578_runtime import awake, read, task_info, write
from run import WIDTHS
from schedule import forward_wire, native_result, own_cpu
from source import WORK, check_frame, head_mask, replay_key

PROPOSAL = 240.
PROPOSAL_PROCESS = 239.5
CONTINUATION = 300.
CONFLICTS = 420
MOVE_CAP = 12
FULL_CAP = 3
MEMORY = 5 << 30


def record(stream, row):
    stream.write(json.dumps(row, separators=(',', ':')) + '\n')


def verified_move(case, witness, ticket, fixed_width):
    deck, sites, move = map(list, witness)
    width = engine.width_of(move)
    assert fixed_width in (None, width)
    assert sites[-1] == 0 and len(sites) == 27 and shape_legal(83, move, sites, WIDTHS)
    starter = engine.starter(case, witness, ticket)
    for reset in (deck, starter):
        assert sorted(reset) == list(range(83))
        assert apply_key(reset, move, sites, case['prefixes']) == case['ciphertext']
        assert forward_wire(reset, move, sites, case['prefixes']) == case['ciphertext']
    return dict(width=width, move=move, witness_deck=deck, deck=starter, witness_sites=sites)


def proposals(packet, folder, end):
    signal.setitimer(signal.ITIMER_PROF, max(.01, PROPOSAL_PROCESS - process_time()))
    states = {}
    counts = [0] * 4
    verified = 0
    with ExitStack() as stack:
        queries = stack.enter_context((folder / 'queries.jsonl').open('x', buffering=1))
        moves = stack.enter_context((folder / 'moves.jsonl').open('x', buffering=1))
        for index, mask in enumerate(packet['masks'], 1):
            case = engine.project(packet | {'crib': mask})
            formula = FactoredFormula(case, WIDTHS)
            stack.callback(formula.close)
            widths = deque(width for width in WIDTHS if width not in formula.rejected)
            states[index] = (case, formula, widths)
            record(queries, dict(kind='build', template=index, widths=list(widths),
                                 rejected=formula.rejected, shape=formula.shape(), cpu_s=process_time()))

        live = deque(index for index, (_, _, widths) in states.items() if widths)
        while live and verified < MOVE_CAP and awake() < end and process_time() < PROPOSAL_PROCESS:
            index = live.popleft()
            case, formula, widths = states[index]
            shared = formula.calls % 2 == 0 and len(widths) > 1
            width = None if shared else widths.popleft()
            before = process_time()
            status, witness = formula.query(width, CONFLICTS)
            record(queries, dict(kind='query', template=index, call=formula.calls, width=width,
                                 status=status, cpu_before_s=before, cpu_s=process_time()))
            if status is False and shared:
                widths.clear()
            if status is not False and not shared:
                widths.append(width)
            if widths:
                live.append(index)
            if status is True:
                result = verified_move(case, witness, packet['ticket'], width)
                formula.block(result['width'], result['move'])
                counts[index - 1] += 1
                verified += 1
                record(moves, result | dict(template=index, local=counts[index - 1], order=verified,
                                             call=formula.calls, cpu_s=process_time()))
        write(folder / 'proposal_end.json',
              dict(status='MOVE_CAP' if verified == MOVE_CAP else 'EXHAUSTED' if not live else
                   'DEADLINE' if awake() >= end else 'CPU_CAP',
                   counts=counts, unclosed={i: list(widths) for i, (_, _, widths) in states.items()}))
    signal.setitimer(signal.ITIMER_PROF, 0.)


def json_lines(path):
    if not path.exists():
        return []
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.endswith('\n')]


def run_proposal(folder, end):
    started = process_time()
    with (folder / 'proposal.log').open('x') as log:
        proc = subprocess.Popen([sys.executable, '-B', __file__, 'proposal', str(folder), str(end)],
                                stdout=log, stderr=subprocess.STDOUT)
        watchdog = None
        try:
            while True:
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                rss, cpu, threads = task_info(proc.pid)
                if awake() >= end or rss >= MEMORY or threads > 1 or (
                        cpu is not None and cpu >= PROPOSAL_PROCESS + .05):
                    watchdog = ('DEADLINE' if awake() >= end else
                                'RESOURCE_CAP' if rss >= MEMORY or threads > 1 else 'CPU_CAP')
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                    break
                sleep(.08)
        finally:
            if proc.returncode is None and 'usage' not in locals():
                proc.kill()
                proc.wait()
        proc.returncode = os.waitstatus_to_exitcode(status)
    ending = read(folder / 'proposal_end.json')
    disposition = (watchdog or
                   ('CPU_CAP' if proc.returncode == -signal.SIGPROF else
                    'ERROR' if proc.returncode or ending is None else ending['status']))
    return dict(status=disposition, child_cpu_s=own_cpu(usage), host_cpu_s=process_time() - started,
                wait4=dict(user_s=usage.ru_utime, system_s=usage.ru_stime, returncode=proc.returncode,
                           max_rss_bytes=usage.ru_maxrss))


def continuation(packet, folder, moves, end):
    """Use W412 repair and naming with W438's cross-template order and budget."""
    started = process_time()
    native = []
    trials = []
    offers = []

    def used():
        return process_time() - started + sum(receipt['cpu_s'] for receipt in native)

    def call(operation, directory, *args):
        stream = engine.defer_native(operation, *args)
        try:
            request = next(stream)
            result = native_result(request, native, CONTINUATION, started, end)
            if result is None:
                return None
            try:
                stream.send(result)
            except StopIteration as finished:
                return finished.value
            raise RuntimeError(f'Unexpected second native call in {directory.name}')
        finally:
            stream.close()

    def attempt(move, stage, position, reset, cap):
        directory = folder / f'{stage}-{position:02}'
        directory.mkdir()
        case = packet | {'crib': packet['masks'][move['template'] - 1]}
        trial = dict(stage=stage, position=position, move_order=move['order'],
                     template=move['template'], local=move['local'], width=move['width'],
                     requested_cpu_s=cap, native_start=len(native), depth=None)
        trials.append(trial)
        answer = call(chain.repair, directory, case, directory, 'repair', reset, move['move'], cap, end)
        if answer is not None:
            trial.update(depth=answer['depth'], exact_S=answer['score'], internal_cap=answer['capped'])
            if answer['depth'] == 1027 and CONTINUATION - used() > 2.:
                naming = call(chain.try_read, directory, case, directory, answer, move['move'],
                              CONTINUATION - used() - 2., end)
                if naming and naming[0]:
                    named = naming[0]
                    assert named['key']['row'] == move['move']
                    independently_matched = head_mask(named['plaintext']) == case['crib']
                    assert named['crib_matches'] == independently_matched
                    trial['exact_replay'] = replay_key(named['key'], named['plaintext'], packet['glyphs'])
                    trial['matches'] = independently_matched
                    offers.append(dict(stage=stage, position=position, move_order=move['order'],
                                       template=move['template'], matches=independently_matched, **named))
        trial['native_stop'] = len(native)
        return answer

    ranked = []
    selected = None
    status = 'UNRESOLVED' if moves else 'NO_VERIFIED_MOVES'
    with patch.object(baseline, 'BUILD', WORK / 'build'):
        for position, move in enumerate(moves, 1):
            if CONTINUATION - used() <= chain.JUDGE_CPU + 2. or awake() >= end:
                status = 'CONTINUATION_CAP'
                break
            answer = attempt(move, 'short', position, move['deck'], chain.JUDGE_CPU)
            if offers and offers[-1]['matches']:
                selected = offers[-1]
                break
            if answer is not None:
                ranked.append(((-answer['depth'], move['template'], move['local']), move, answer))
            else:
                status = 'CONTINUATION_CAP'
                break

        finalists = sorted(ranked, key=lambda row: row[0])[:FULL_CAP]
        if selected is None and status != 'CONTINUATION_CAP':
            for position, (_, move, short) in enumerate(finalists, 1):
                left = CONTINUATION - used()
                if left <= 64. or awake() >= end:
                    status = 'CONTINUATION_CAP'
                    break
                cap = (left - 63.) / (len(finalists) - position + 1)
                answer = attempt(move, 'full', position, short['deck'], cap)
                if offers and offers[-1]['matches']:
                    selected = offers[-1]
                    break
                if answer is None:
                    status = 'CONTINUATION_CAP'
                    break

    return dict(status='OFFER_STOP' if selected else status, trials=trials, native=native, offers=offers,
                selected=selected, shortlist=[move['order'] for _, move, _ in finalists],
                cpu_s=used())


def solve(folder, end):
    packet = read(folder / 'packet.json')
    assert set(packet) == {'ticket', 'glyphs', 'masks'} and len(packet['masks']) == 4
    check_frame(packet['glyphs'])
    started = awake()
    proposal = run_proposal(folder, end)
    proposal['cpu_s'] = proposal['child_cpu_s'] + proposal['host_cpu_s']
    verified = json_lines(folder / 'moves.jsonl')
    if proposal['status'] == 'ERROR':
        raise RuntimeError((folder / 'proposal.log').read_text()[-3000:])
    result = continuation(packet, folder, verified, end)
    write(folder / 'summary.json',
          dict(proposal=proposal, continuation=result, verified=len(verified), awake_s=awake() - started))
    print(packet['ticket'], proposal['status'], round(proposal['cpu_s'], 2), len(verified),
          result['status'], round(result['cpu_s'], 2), flush=True)


if __name__ == '__main__':
    phase, location, cutoff = sys.argv[1:]
    box = Path(location)
    if phase == 'proposal':
        proposals(read(box / 'packet.json'), box, float(cutoff))
    else:
        solve(box, float(cutoff))
