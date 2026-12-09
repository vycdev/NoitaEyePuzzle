"""Run one opaque ticket, or one post-seal delayed-tape diagnostic."""
from pathlib import Path
import json
import os
import signal
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from audit import shape_legal
import cc2123_baseline as baseline
import cc2123_chain as chain
from ft1578_runtime import ROOT, awake, environment, read, write
import mp2130_engine as engine
from run import WIDTHS, utc
import schedule
from sz1996_practice import digest
from verify_run import json_lines

HERE = Path(__file__).resolve().parent
WORK = ROOT / 'generated/work_W431'
RESULTS = ROOT / 'results/work/W431'
MODES = ('first_offer', 'short_first')
MOVE_LIMIT = 16
PROPOSAL_LAUNCH = 178.
PROPOSAL_CAP = 180.
CONTINUATION_LAUNCH = 328.
CONTINUATION_CAP = 330.
DELAY_LAUNCH = 59.5
DELAY_SLICE = 5.8


def move_packet(packet, move):
    return packet | {'ticket': digest([packet['ticket'], move['move']])}


def tape(folder, end):
    started = process_time()
    build = ending = None
    moves = []
    error = None
    with (folder / 'proposal.log').open('w') as err, (folder / 'events.jsonl').open('w', buffering=1) as log:
        argv = [sys.executable, '-B', __file__, 'proposal', str(folder), str(end)]
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        try:
            for line in schedule.proposal_lines(proc, end):
                event = json.loads(line)
                log.write(line)
                if event['kind'] == 'build':
                    build = event
                elif event['kind'] == 'end':
                    ending = event
                else:
                    assert event['kind'] == 'move'
                    moves.append(event)
                    proc.stdin.write('resume\n')
                    proc.stdin.flush()
        except (BrokenPipeError, OSError, RuntimeError) as exc:
            error = str(exc)
            if not isinstance(exc, BrokenPipeError):
                proc.kill()
        finally:
            proc.stdin.close()
            proc.stdout.close()
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)

    if proc.returncode == -signal.SIGPROF:
        status = 'CPU_CAP'
    elif proc.returncode == 0 and ending is not None:
        # The reused producer's status string contains its original size.
        status = 'COVERED_16' if ending['status'] == 'COVERED_32' else ending['status']
    else:
        status = 'PROPOSAL_ERROR'
    host = process_time() - started
    charge = usage.ru_utime + usage.ru_stime
    summary = dict(status=status, proposal_cpu_s=charge, host_cpu_s=host, total_cpu_s=charge + host,
                   wait4_proposal=dict(user_s=usage.ru_utime, system_s=usage.ru_stime,
                                       returncode=proc.returncode, max_rss=usage.ru_maxrss),
                   moves=len(moves), error=error)
    write(folder / 'proposal.json', summary)
    return build, moves, summary


def first_offer(packet, folder, end, build, moves):
    started = process_time()
    attempts = []
    native_cpu = 0.
    selected = None
    with patch.object(schedule, 'WORK', WORK):
        for move in moves:
            left = CONTINUATION_LAUNCH - (process_time() - started) - native_cpu
            if left <= 10. or awake() >= end:
                break
            name = f'offer-{move["index"]:02d}'
            record = schedule.continuation(move_packet(packet, move), folder / name,
                                           schedule.offer(build, [move]), end, left, 'early')
            charged = sum(trial['cpu_s'] for trial in record['native'])
            native_cpu += charged
            attempts.append(dict(index=move['index'], folder=name, allowance_cpu_s=left,
                                 native_cpu_s=charged, status=record['status']))
            selected = record['legal_key']
            if selected is not None:
                break
    host = process_time() - started
    return dict(attempts=attempts, selected=selected, native_cpu_s=native_cpu, host_cpu_s=host,
                cpu_s=host + native_cpu)


class NativeIncomplete(Exception):
    """The supervised child did not produce an admissible response."""


class ShortFirst:
    def __init__(self, packet, folder, end, allowance):
        self.packet = packet
        self.folder = folder
        self.end = end
        self.allowance = allowance
        self.started = process_time()
        self.native = []
        self.steps = []

    def left(self):
        return self.allowance - (process_time() - self.started) - sum(r['cpu_s'] for r in self.native)

    def run_step(self, label, move, operation, *args, prior):
        box = self.folder / f'{label}-{move["index"]:02d}'
        box.mkdir()
        left = self.left()
        start = len(self.native)

        def run_one(*request):
            response = schedule.native_result(request, self.native, self.allowance, self.started, self.end)
            if response is None:
                raise NativeIncomplete
            return response

        try:
            with patch.object(chain, 'run_one', run_one):
                result = operation(move_packet(self.packet, move), box, *args)
        except NativeIncomplete:
            result = None
        self.steps.append(dict(stage=label, index=move['index'], source=prior, folder=box.name,
                               cpu_left=left, native_count=len(self.native)-start, result=result))
        return result

    def repair(self, tag, move, deck, cap, prior):
        return self.run_step(tag, move, chain.repair, tag, deck, move['move'], cap, self.end, prior=prior)

    def name(self, tag, move, candidate, prior):
        result = self.run_step(tag, move, chain.try_read, candidate, move['move'],
                               self.left()-2., self.end, prior=prior)
        return result[0] if result is not None else None

    def run(self, moves, slice_cpu, finish):
        judged = []
        selected = None
        with patch.object(baseline, 'BUILD', WORK / 'build'):
            for position, move in enumerate(moves, 1):
                if self.left() <= slice_cpu + .15 or awake() >= self.end:
                    break
                result = self.repair('short', move, move['deck'], slice_cpu, 'starter')
                if result is not None:
                    judged.append((position, move, result))
            ranking = sorted(judged, key=lambda row: (-row[2]['depth'], row[0]))
            finalists = ranking[:chain.TOP]
            if finish:
                for i, (_, move, short) in enumerate(finalists):
                    if short['depth'] == 1027 and self.left() > 3.:
                        selected = self.name('name-short', move, short, 'short')
                        if selected is not None:
                            break
                    left = self.left()
                    if left <= 64. or awake() >= self.end:
                        break
                    cap = (left - 63.) / (len(finalists) - i)
                    repaired = self.repair('long', move, short['deck'], cap, 'short')
                    if repaired is not None and repaired['depth'] == 1027 and self.left() > 3.:
                        selected = self.name('name-long', move, repaired, 'long')
                        if selected is not None:
                            break
        host_cpu = process_time() - self.started
        native_cpu = sum(row['cpu_s'] for row in self.native)
        return dict(steps=self.steps, native=self.native, selected=selected,
                    ranked=[move['index'] for _, move, _ in ranking],
                    finalists=[move['index'] for _, move, _ in finalists],
                    host_cpu_s=host_cpu, native_cpu_s=native_cpu, cpu_s=host_cpu + native_cpu)


def run_ticket(folder, end):
    began = awake()
    packet = read(folder / 'packet.json')
    build, moves, proposal = tape(folder, end)
    print(f'{utc()} {packet["ticket"]} tape {proposal["status"]}, {len(moves)} moves, '
          f'{proposal["total_cpu_s"]:.2f} CPU s', flush=True)
    # Parity of an opaque ticket digit balances order without source metadata.
    order = MODES if int(packet['ticket'][-1], 16) % 2 == 0 else MODES[::-1]
    for mode in order:
        box = folder / mode
        box.mkdir()
        if mode == 'first_offer':
            result = first_offer(packet, box, end, build, moves)
        else:
            result = ShortFirst(packet, box, end, CONTINUATION_LAUNCH).run(moves, chain.JUDGE_CPU, True)
        write(box / 'summary.json', result)
        print(f'{utc()} {packet["ticket"]} {mode}, {result["cpu_s"]:.2f} CPU s, '
              f'legal={bool(result["selected"])}', flush=True)
    write(folder / 'run.json', dict(order=order, awake_s=awake()-began))


def delay(folder, end):
    packet = read(folder / 'packet.json')
    moves = read(folder / 'moves.json')
    assert len(moves) == 10 and len({tuple(m['move']) for m in moves}) == 10
    for move in moves:
        assert shape_legal(83, move['move'], move['witness_sites'], WIDTHS)
        for deck in (move['deck'], move['witness_deck']):
            assert schedule.forward_wire(deck, move['move'], move['witness_sites'], packet['crib']) == [
                body[:30] for body in packet['glyphs']]
    result = ShortFirst(packet, folder, end, DELAY_LAUNCH).run(moves, DELAY_SLICE, False)
    write(folder / 'summary.json', result)


if __name__ == '__main__':
    action, path, deadline = sys.argv[1:]
    folder = Path(path)
    end = float(deadline)
    environment(WORK / 'tmp')
    if action == 'proposal':
        with patch.object(schedule, 'LIMIT', MOVE_LIMIT):
            schedule.proposal_process(folder, end, PROPOSAL_LAUNCH)
    elif action == 'ticket':
        run_ticket(folder, end)
    elif action == 'delay':
        delay(folder, end)
    else:
        raise ValueError(action)
