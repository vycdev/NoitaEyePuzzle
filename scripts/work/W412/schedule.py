"""W412's two orderings around the frozen W393 proposal and continuation."""
from collections import deque
import json
import os
from select import select
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

from audit import apply_key, shape_legal
import cc2123_baseline as baseline
import cc2123_chain as chain
from cc2123_common import launch, reap, stop
from factored import FactoredFormula
from ft1578_runtime import ROOT, awake, pin, read, task_info, write
import mp2130_engine as engine
from run import WIDTHS, utc

WORK = ROOT / 'generated/work_W412'
HERE = Path(__file__).resolve().parent
LIMIT = 32
EARLY_PROPOSAL_LAUNCH = 355
EARLY_CONTINUATION_LAUNCH = 535
BATCH_LAUNCH = 175
MEMORY_LIMIT = 5 << 30


def own_cpu(usage):
    return usage.ru_utime + usage.ru_stime


def forward_wire(deck, move, sites, text):
    wire = []
    space = len(sites) - 1
    for body in text:
        board = deck[:]
        emitted = []
        for token in body:
            emitted.append(board[sites[token]])
            board = board[1:] + board[:1]
            if token == space:
                board = [board[before] for before in move]
        wire.append(emitted)
    return wire


def proposal_process(box, end, cutoff):
    """The process CPU timer stays armed while the process blocks at a handoff."""
    signal.setitimer(signal.ITIMER_PROF, max(.01, cutoff - process_time()))
    packet = read(box / 'packet.json')
    case = engine.project(packet)
    formula = FactoredFormula(case, WIDTHS)
    pending = deque(width for width in WIDTHS if width not in formula.rejected)
    widths = {width: dict(status='UNKNOWN', count_status='UNKNOWN', count=0) for width in WIDTHS}
    for width, reason in formula.rejected.items():
        widths[width].update(status='UNSAT', count_status='EXACT', reason=reason)
    build_cpu = process_time()
    count = 0

    def send(row):
        print(json.dumps(row, separators=(',', ':')), flush=True)

    send(dict(kind='build', cpu_s=build_cpu, widths=widths, shape=formula.shape()))
    try:
        with (box / 'queries.jsonl').open('w', buffering=1) as trace:
            while pending and count < LIMIT and process_time() < cutoff and awake() < end:
                shared = formula.calls % 2 == 0 and len(pending) > 1
                width = None if shared else pending.popleft()
                before = process_time()
                status, witness = formula.query(width, 420)
                query = dict(call=formula.calls, width=width, status=status,
                             cpu_before=before, cpu_return=process_time())
                trace.write(json.dumps(query, separators=(',', ':')) + '\n')
                if status is False:
                    closed = list(pending) if shared else [width]
                    for item in closed:
                        row = widths[item]
                        row.update(status='SAT' if row['count'] else 'UNSAT', count_status='EXACT')
                    if shared:
                        pending.clear()
                    continue
                if not shared:
                    pending.append(width)
                if status is not True:
                    continue

                deck, sites, move = witness
                actual_width = engine.width_of(move)
                assert shared or actual_width == width
                assert shape_legal(len(deck), move, sites, WIDTHS)
                assert apply_key(deck, move, sites, case['prefixes']) == case['ciphertext']
                formula.block(actual_width, move)
                starter = engine.starter(case, witness, packet['ticket'])
                assert apply_key(starter, move, sites, case['prefixes']) == case['ciphertext']
                count += 1
                widths[actual_width]['count'] += 1
                widths[actual_width]['status'] = 'SAT'
                send(dict(kind='move', index=count, call=formula.calls, cpu_s=process_time(),
                          width=actual_width, move=move, deck=starter, witness_deck=deck,
                          witness_sites=sites, widths=widths))
                if sys.stdin.readline().strip() != 'resume':
                    send(dict(kind='end', status='OFFER_STOP', cpu_s=process_time(), widths=widths,
                              queries=formula.calls, shape=formula.shape()))
                    return
            status = ('EXHAUSTED' if not pending else 'COVERED_32' if count == LIMIT
                      else 'DEADLINE' if awake() >= end else 'CPU_CAP')
            send(dict(kind='end', status=status, cpu_s=process_time(), widths=widths,
                      queries=formula.calls, shape=formula.shape()))
    finally:
        formula.close()


def native_result(request, receipts, allowance, started, end):
    argv, directory, label, deadline, data = request
    left = allowance - (process_time() - started) - sum(r['cpu_s'] for r in receipts)
    if left <= 0 or awake() >= end:
        return None
    job = launch(argv, directory, label, data)
    directory = Path(directory)
    cause = None
    try:
        while (receipt := reap(job, min(deadline, end))) is None:
            rss, cpu, threads = task_info(job[0].pid)
            if rss >= MEMORY_LIMIT or threads > 1:
                cause = 'RESOURCE_CAP'
            elif cpu is not None and cpu >= left:
                cause = 'CPU_CAP'
            if cause:
                job[0].kill()
            sleep(.025)
    finally:
        stop(job)
    receipt.update(label=label, input=pin(directory / f'{label}.in'), launch_cpu_left=left,
                   cpu_requested=float(data.splitlines()[0].split()[3]),
                   watchdog=cause, program=Path(argv[0]).name)
    receipts.append(receipt)
    if receipt['returncode']:
        if not cause and awake() < end:
            raise RuntimeError(job[2].read_text()[-2000:] or str(receipt))
        return None
    return job[1].read_text(), receipt


def continuation(packet, box, proposal, end, allowance, mode):
    """Drive the existing continuation generator while retaining wait4 evidence."""
    started = process_time()
    box.mkdir()
    reserve = min(300., max(0., allowance - 10.))
    if mode == 'batch':
        reserve = min(reserve, max(63., allowance * 300. / 535.))
    receipts = []
    with (patch.object(baseline, 'BUILD', WORK / 'build'),
          patch.object(chain, 'SHEET_CPU', allowance),
          patch.object(chain, 'REPAIR_RESERVE', reserve)):
        stream = engine.judge_steps(packet, box, end, proposal, proposal_cpu=0)
        response = None
        try:
            while True:
                request = stream.send(response)
                response = native_result(request, receipts, allowance, started, end)
                if response is None:
                    break
        except StopIteration:
            pass
        finally:
            stream.close()
    result = read(box / 'result.json')
    if result['status'] == 'RUNNING':
        result['status'] = 'CONTINUATION_CAP'
    selected = result.get('legal_key')
    if selected:
        key, text = selected['key'], selected['plaintext']
        assert key['advance'] == 1
        assert sorted(key['physical']) == list(range(83)) and len(key['sites']) == 27
        assert shape_legal(83, key['row'], key['sites'], WIDTHS)
        assert forward_wire(key['physical'], key['row'], key['sites'], text) == packet['glyphs']
    result.update(allowance_cpu_s=allowance, reserve_cpu_s=reserve, native=receipts,
                  host_cpu_s=process_time()-started)
    result['measured_cpu_s'] = result['host_cpu_s'] + sum(r['cpu_s'] for r in receipts)
    write(box / 'audit.json', result)
    return result


def offer(build, rows, ending=None):
    queues = {}
    for move in rows:
        item = {key: move[key] for key in ('move', 'deck', 'witness_sites')}
        queues.setdefault(move['width'], []).append(item)
    return dict(proposals=queues, widths=(ending or rows[-1])['widths'],
                build_cpu_s=build['cpu_s'], queries=ending['queries'] if ending else rows[-1]['call'],
                shape=(ending or build)['shape'], awake_capped=False)


def proposal_lines(proc, end):
    pending = b''
    while True:
        ready, _, _ = select([proc.stdout], [], [], .10)
        if not ready:
            rss, _, _ = task_info(proc.pid)
            if rss >= MEMORY_LIMIT or awake() >= end:
                proc.kill()
                raise RuntimeError('Proposal memory cap' if rss >= MEMORY_LIMIT else 'Task deadline')
            continue
        chunk = os.read(proc.stdout.fileno(), 16384)
        if not chunk:
            if pending:
                raise RuntimeError('Incomplete proposal event')
            return
        pending += chunk
        *lines, pending = pending.split(b'\n')
        for line in lines:
            yield line.decode() + '\n'


def ticket(box, mode, end):
    started = process_time()
    start_wall = awake()
    cutoff = EARLY_PROPOSAL_LAUNCH if mode == 'early' else BATCH_LAUNCH
    packet = read(box / 'packet.json')
    build = ending = None
    moves = []
    attempts = []
    read_selected = False
    cont_used = 0.
    error = None
    with (box / 'proposal.log').open('w') as err, (box / 'events.jsonl').open('w', buffering=1) as log:
        proc = subprocess.Popen([sys.executable, '-B', __file__, 'proposal', str(box), str(end), str(cutoff)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        try:
            for line in proposal_lines(proc, end):
                log.write(line)
                event = json.loads(line)
                if event['kind'] == 'build':
                    build = event
                    continue
                if event['kind'] == 'end':
                    ending = event
                    continue
                assert event['kind'] == 'move'
                moves.append(event)
                if mode == 'early' and not read_selected:
                    remaining = EARLY_CONTINUATION_LAUNCH - cont_used
                    if remaining > 10. and awake() < end:
                        name = f'handoff-{len(moves):02}'
                        result = continuation(packet, box / name, offer(build, [event]), end, remaining, mode)
                        attempts.append(dict(name=name, index=len(moves), cpu_s=result['measured_cpu_s'],
                                             judged=len(result['judges']), status=result['status']))
                        cont_used += result['measured_cpu_s']
                        read_selected = bool(result['legal_key'])
                    else:
                        attempts.append(dict(index=len(moves), status='CONTINUATION_CAP_NO_LAUNCH',
                                             cpu_s=0., judged=0))
                proc.stdin.write('stop\n' if read_selected else 'resume\n')
                proc.stdin.flush()
        except (BrokenPipeError, OSError, RuntimeError) as exc:
            error = str(exc)
        finally:
            proc.stdin.close()
            proc.stdout.close()
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
    p_cpu = own_cpu(usage)
    p_status = (ending['status'] if ending else
                'CPU_CAP' if proc.returncode == -signal.SIGPROF else 'PROPOSAL_ERROR')
    if error and not (error == '[Errno 32] Broken pipe' and p_status == 'CPU_CAP'):
        p_status = 'WORKER_ERROR'
    # Batch-first uses the actual charged proposal-process time, plus coordinator CPU.
    if mode == 'batch' and moves and p_status in ('EXHAUSTED', 'COVERED_32'):
        remaining = BATCH_LAUNCH - p_cpu - (process_time() - started)
        if remaining > 10. and awake() < end:
            result = continuation(packet, box / 'batch', offer(build, moves, ending), end, remaining, mode)
            attempts.append(dict(name='batch', cpu_s=result['measured_cpu_s'],
                                 judged=len(result['judges']), status=result['status']))
            cont_used = result['measured_cpu_s']
            read_selected = bool(result['legal_key'])
        else:
            attempts.append(dict(status='CONTINUATION_CAP_NO_LAUNCH', cpu_s=0., judged=0))
    host_cpu = process_time() - started
    row = dict(status=p_status, proposal_cpu_s=p_cpu, continuation_cpu_s=cont_used,
               host_cpu_s=host_cpu, aggregate_cpu_s=p_cpu + max(0., host_cpu -
                   sum(read(box / a['name'] / 'audit.json')['host_cpu_s'] for a in attempts if 'name' in a)) + cont_used,
               wait4_proposal=dict(user_s=usage.ru_utime, system_s=usage.ru_stime, returncode=proc.returncode,
                                   max_rss=usage.ru_maxrss),
               moves=len(moves), attempts=attempts, selected=read_selected, error=error,
               awake_s=awake()-start_wall, finished_utc=utc())
    write(box / 'summary.json', row)
    print(f'{utc()} {mode} {box.parent.name} {p_status} moves={len(moves)} '
          f'proposal={p_cpu:.2f} continuation={cont_used:.2f} CPU s', flush=True)


if __name__ == '__main__':
    mode, location, deadline, *rest = sys.argv[1:]
    if mode == 'proposal':
        proposal_process(Path(location), float(deadline), float(rest[0]))
    else:
        ticket(Path(location), mode, float(deadline))
