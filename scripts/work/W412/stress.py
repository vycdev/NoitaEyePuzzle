"""Feed a sealed, deliberately delayed legal move order to the early continuation."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import process_time

from audit import apply_key, shape_legal
from cohort import RESULTS, START, WORK
from diagnose import single_offer
from ft1578_runtime import awake, environment, pin, read, verify, write
from jl1966_cases import pattern
from run import WIDTHS, gauged_move, utc
from schedule import EARLY_CONTINUATION_LAUNCH, continuation, forward_wire
from verify_run import json_lines, native_audit


def worker(folder, deadline):
    packet, moves = (read(folder/name) for name in ('packet.json', 'moves.json'))
    used = 0.
    attempts = []
    for index, move in enumerate(moves, 1):
        wire = [body[:30] for body in packet['glyphs']]
        for deck in (move['deck'], move['witness_deck']):
            assert shape_legal(83, move['move'], move['witness_sites'], WIDTHS)
            assert forward_wire(deck, move['move'], move['witness_sites'], packet['crib']) == wire
            assert apply_key(deck, move['move'], move['witness_sites'], packet['crib']) == wire
        left = EARLY_CONTINUATION_LAUNCH-used
        if left <= 10. or awake() >= deadline:
            attempts.append(dict(index=index, cpu_s=0., status='CAP_NO_LAUNCH', judged=0, selected=False))
            continue
        result = continuation(packet, folder/f'offer-{index:02}', single_offer(move), deadline, left, 'early')
        used += result['measured_cpu_s']
        attempts.append(dict(index=index, cpu_s=result['measured_cpu_s'], status=result['status'],
                             judged=len(result['judges']), selected=bool(result['legal_key'])))
        if result['legal_key']:
            break
    write(folder/'summary.json', dict(utc=utc(), continuation_cpu_s=used, attempts=attempts))


def launch(folder, deadline):
    timeout = min(840., deadline-awake())
    if timeout <= 0.:
        return 'DEADLINE'
    argv = [sys.executable, '-B', __file__, 'worker', str(folder), str(awake()+timeout)]
    with (folder/'worker.log').open('w') as stream:
        process = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc = process.wait(timeout=timeout+1.)
        except subprocess.TimeoutExpired:
            return 'DEADLINE'
        finally:
            if process.returncode is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
    return 'COMPLETE' if rc == 0 else f'WORKER_EXIT_{rc}'


def grade(folder, gold, receipt):
    for manifest in receipt['files']:
        verify(manifest)
    if receipt['status'] != 'COMPLETE':
        return dict(status=receipt['status'])
    packet, moves, result = (read(folder/name) for name in ('packet.json', 'moves.json', 'summary.json'))
    used = 0.
    scores = 0
    selected = None
    depth = 0
    for attempt in result['attempts']:
        index = attempt['index']
        if attempt['status'] == 'CAP_NO_LAUNCH':
            assert EARLY_CONTINUATION_LAUNCH-used <= 10.
            continue
        trial = read(folder/f'offer-{index:02}'/'audit.json')
        assert abs(trial['allowance_cpu_s']-(EARLY_CONTINUATION_LAUNCH-used)) < 1e-8
        used += trial['measured_cpu_s']
        checked, _ = native_audit(trial, folder/f'offer-{index:02}', packet, [moves[index-1]])
        scores += checked
        depth = max(depth, max((row['depth'] for row in trial['judges']+trial['repairs']), default=0))
        if trial['legal_key']:
            selected = trial['legal_key']
    assert abs(used-result['continuation_cpu_s']) < 1e-8
    judged = any(a['index'] == 10 and a['judged'] for a in result['attempts'])
    row = result | dict(status='GRADED', generating_move_judged=judged, score_replays=scores,
                        best_depth=depth, selected=bool(selected), within_budget=used <= 540.)
    if selected:
        text = selected['plaintext']
        correct = sum(a == b for x,y in zip(text, gold['plain'], strict=True) for a,b in zip(x,y, strict=True))
        crib = pattern([body[:30] for body in text], 26)[0] == packet['crib']
        row.update(correct=correct, qualified=correct >= 1007 and crib and used <= 540.,
                   crib=crib, text=[''.join('abcdefghijklmnopqrstuvwxyz '[a] for a in b) for b in text])
    return row


def main():
    environment(WORK/'tmp')
    started = process_time()
    grades = read(RESULTS/'grades.json')['grades']
    answers = read(WORK/'reveal.json')['truth']
    primary_seal = read(RESULTS/'seal.json')['tickets']
    jobs = {}
    manifest = {}
    for ticket, row in grades.items():
        if not (row['arm'] == 'plant' and row['early']['qualified'] and row['batch']['proposed'] >= 10):
            continue
        ticket_root = WORK/'tickets'/ticket
        tape = ticket_root/'batch'/'events.jsonl'
        pin_from_seal = next(p for p in primary_seal[ticket]['batch']['files'] if p['path'].endswith('/events.jsonl'))
        verify(pin_from_seal, tape)
        true = gauged_move(answers[ticket]['key'])
        candidates = [move for move in json_lines(tape) if move['kind'] == 'move']
        real = next(move for move in candidates if move['move'] == true)
        others = [move for move in candidates if move['move'] != true][:9]
        assert len(others) == 9
        folder = WORK/'delay'/ticket
        folder.mkdir(parents=True)
        write(folder/'packet.json', read(ticket_root/'packet.json'))
        write(folder/'moves.json', [*others,real])
        jobs[ticket] = folder
        manifest[ticket] = dict(group=row['group'], packet=pin(folder/'packet.json'),
                                moves=pin(folder/'moves.json'), source_indices=[m['index'] for m in others]+[real['index']])
    write(RESULTS/'stress_freeze.json',
          dict(utc=utc(), protocol=pin(RESULTS/'stress_protocol.md'), inputs=manifest,
               independent_limit_cpu_s=540., launch_cpu_s=535.))
    elapsed = (datetime.fromisoformat(utc())-datetime.fromisoformat(START)).total_seconds()
    deadline = awake()+9900-elapsed
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {ticket:pool.submit(launch, folder, deadline) for ticket,folder in jobs.items()}
        statuses = {ticket:f.result() for ticket,f in futures.items()}
    seals = {ticket:dict(status=statuses[ticket],files=[pin(p) for p in sorted(folder.rglob('*')) if p.is_file()])
             for ticket,folder in jobs.items()}
    write(RESULTS/'stress_seal.json', dict(utc=utc(), cases=seals))
    results = {ticket:grade(folder, answers[ticket], seals[ticket]) | {'group':manifest[ticket]['group']}
               for ticket,folder in jobs.items()}
    write(RESULTS/'stress.json', dict(utc=utc(), cases=results, host_audit_cpu_s=process_time()-started))
    print(f'{utc()} delayed-move stress cases complete', flush=True)


if __name__ == '__main__':
    if len(sys.argv)>1:
        _, mode, directory, finish = sys.argv
        assert mode == 'worker'
        worker(Path(directory), float(finish))
    else:
        main()
