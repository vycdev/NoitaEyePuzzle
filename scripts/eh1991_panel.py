"""Run and grade the frozen synthetic panel for step 1991."""

from collections import Counter, deque
from hashlib import sha256
import json
import math
import os
from statistics import mean, median
import subprocess
import time

from eh1991_prepare import (CONFIG, OUT, PLAN, ROOT, WORK, checkpoint, command,
                            draw, file_pin, start_stage)
from eh1991_run import atomic, awake, encode_json, hash_fields, read, require, utc


def rows(trial):
    journal = WORK / trial / 'VERDICTS.jsonl'
    if not journal.exists():
        return []
    return [json.loads(line) for line in journal.read_bytes().splitlines(keepends=True)
            if line.endswith(b'\n')]


def trials(panel, limit=None):
    inputs = WORK / 'practice'
    queue = {}
    for trial in ('en', 'fi', 'en_shuffle', 'fi_shuffle', 'w4'):
        parent = panel['matched_streams'].get(trial, trial)
        source = inputs / f'{parent}.json'
        queue[trial] = dict(packet_path=inputs / f'{trial}.json', prior=panel['priors'][parent],
                            depth=panel['depth'], limit=panel['guesses'], cap=panel['cpu_cap'],
                            insert=inputs / f'{parent}_insert.json',
                            rank_packet=source if parent != trial else None)
    if limit is not None:
        queue['fi_replay'] = dict(queue['fi'], limit=limit)
    return queue


def stop(process):
    if process.poll() is None:
        process.terminate()
    try:
        process.wait(timeout=4)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def execute(panel, end):
    kill_path = OUT / 'KILL_EVENT.json'
    killed = read(kill_path) if kill_path.exists() else None
    queue = trials(panel, killed['replay_prefix'] if killed else None)
    pending = deque(trial for trial in queue if not (WORK / trial / 'RESULT.json').is_file())
    active, errors = {}, {}
    journal_path = WORK / 'panel-live.json'
    kill_trial = panel['kill_trial']
    fi_start = None
    env = dict(os.environ, LONGJOB_WORKERS='1')
    next_tick = 0
    try:
        while (pending or active) and awake() < end:
            while pending and len(active) < 2:
                trial = pending.popleft()
                argv = command(trial, end=end, **queue[trial])
                with (WORK / f'{trial}.log').open('ab') as log:
                    active[trial] = subprocess.Popen(argv, cwd=ROOT, env=env,
                                                     stdout=log, stderr=subprocess.STDOUT)
                if trial == kill_trial and killed is None:
                    fi_start = awake()
                print(f'{utc()} starting {trial}', flush=True)
            if kill_trial in active and killed is None and fi_start is not None and                     awake() - fi_start >= panel['kill_awake_seconds']:
                child = active[kill_trial]
                if child.poll() is None:
                    child.kill()
                    child.wait()
                    del active[kill_trial]
                    finished = rows(kill_trial)
                    count = len(finished)
                    killed = dict(trial=kill_trial, utc=utc(), elapsed_awake_seconds=awake() - fi_start,
                                  signal_exit=child.returncode, committed_at_kill=count,
                                  committed_prefix_sha256=stream_hash(finished),
                                  replay_prefix=min(queue[kill_trial]['limit'], count + 1))
                    atomic(kill_path, killed)
                    queue['fi_replay'] = trials(panel, killed['replay_prefix'])['fi_replay']
                    pending.appendleft(kill_trial)
                    pending.append('fi_replay')
                    print(f'{utc()} killed {kill_trial} with {count} committed ranks', flush=True)
            for trial, process in list(active.items()):
                status = process.poll()
                if status is not None:
                    if status:
                        errors[trial] = status
                    print(f'{utc()} {trial} exited {status}', flush=True)
                    del active[trial]
            if awake() >= next_tick:
                atomic(journal_path, dict(utc=utc(), pending=list(pending), active=list(active),
                                         errors=errors, committed={name: len(rows(name)) for name in queue}))
                next_tick = awake() + 60
            if pending or active:
                time.sleep(0.5)
        return queue, errors
    finally:
        for process in active.values():
            stop(process)


def stream_hash(journal):
    return sha256(b''.join(encode_json(hash_fields(row)) for row in journal)).hexdigest()


def grades(answer, key):
    from scipy.optimize import linear_sum_assignment

    match = [[0] * 26 for _ in range(26)]
    actual = expected = space_matches = named_correct = 0
    for true, recovered in zip(answer['plaintext'], key['plaintext'], strict=True):
        for x, y in zip(true, recovered, strict=True):
            expected += 1
            named_correct += x == y
            space_matches += x == y == 26
            if x < 26 and y < 26:
                match[y][x] += 1
            actual += y == 26
    proposed, planted = linear_sum_assignment(match, maximize=True)
    aligned = space_matches + sum(match[y][x] for y, x in zip(proposed, planted, strict=True))
    return dict(named_correct=named_correct, aligned_correct=aligned, total=expected,
                emitted_spaces=actual, matched_spaces=space_matches, reencrypted_bodies=9)


def cpu_summary(items):
    seconds = sorted(row['cpu_seconds'] for row in items if row['cpu_seconds'] is not None)
    caps = sum(row['verdict'] == 'capped' for row in items)
    if not seconds:
        return None
    return dict(n=len(items), n_measured=len(seconds), median=median(seconds),
                p90=seconds[math.ceil(0.90 * len(seconds)) - 1], mean=mean(seconds),
                total=sum(seconds), capped=caps, capped_fraction=caps / len(items))


def grade(queue, errors):
    panel = read(PLAN)
    observed = {trial: rows(trial) for trial in queue}
    seal = {}
    for trial, journal in observed.items():
        work = WORK / trial
        seal[trial] = dict(calls=len(journal), verdict_stream_sha256=stream_hash(journal),
                           files={name: file_pin(work / name) for name in (
                               'VERDICTS.jsonl', 'ATTEMPTS.jsonl', 'CANDIDATES.json', 'RESULT.json')
                                  if (work / name).exists()})
        if (work / 'RESULT.json').exists():
            require(read(work / 'RESULT.json')['verdict_stream_sha256'] == stream_hash(journal),
                    'Runner stream hash differs from independent recount')
    checkpoint('OUTPUT_SEAL', status='SEALED_BEFORE_ANSWER_GRADING', streams=seal)
    receipts = {}
    for trial, journal in observed.items():
        counts = Counter(row['verdict'] for row in journal)
        row = dict(expected_calls=queue[trial]['limit'], finished=len(journal), verdicts=dict(counts),
                   cpu_seconds=cpu_summary(journal),
                   readable=sum(item.get('readability', {}).get('accepted', False) for item in journal))
        if trial in panel['insert_at']:
            rank = panel['insert_at'][trial]
            planted = next((item for item in journal if item['rank'] == rank), None)
            row['planted_rank'] = rank
            row['planted_verdict'] = planted['verdict'] if planted else 'unrun'
            if planted and planted['verdict'] == 'read':
                row['planted_readability'] = planted['readability']
                answer = read(WORK / 'answers' / f'{trial}.json')
                row['answer_grade'] = grades(answer, planted['key'])
        if trial in panel['matched_streams']:
            parent = observed[panel['matched_streams'][trial]]
            common = min(len(parent), len(journal))
            row['same_guess_stream'] = all(a['guess_sha256'] == b['guess_sha256']
                                           for a, b in zip(parent[:common], journal[:common], strict=True))
            require(row['same_guess_stream'], f'Matched control has a different stream: {trial}')
        receipts[trial] = row

    path = OUT / 'KILL_EVENT.json'
    kill = dict(passed=False, reason='No running test controller reached the five-minute interruption')
    if path.exists():
        kill = read(path)
        completed, replay = observed['fi'], observed['fi_replay']
        n = kill['replay_prefix']
        before = kill['committed_at_kill']
        attempts = [json.loads(line) for line in (WORK / 'fi' / 'ATTEMPTS.jsonl').read_bytes().splitlines()]
        duplicates = sorted(rank for rank, count in Counter(a['rank'] for a in attempts).items()
                            if rank <= before and count > 1)
        resumed = stream_hash(completed[:n])
        same = len(completed) >= n == len(replay) and resumed == stream_hash(replay)
        preserved = stream_hash(completed[:before]) == kill['committed_prefix_sha256']
        kill.update(passed=same and preserved and before > 0 and not duplicates,
                    committed_prefix_preserved=preserved, finished_ranks_relaunched=duplicates,
                    resumed_prefix_sha256=resumed, uninterrupted_prefix_sha256=stream_hash(replay),
                    replay_finished=len(replay), hash_match=same,
                    launched_ranks_after_restart=[rank for rank, count in Counter(a['rank'] for a in attempts).items()
                                                   if rank > before and count > 1])

    wrong = [row for trial in panel['insert_at'] for row in observed[trial]
             if row['rank'] != panel['insert_at'][trial]]
    measured = cpu_summary(wrong)
    ceiling = {}
    if measured is not None:
        ceiling = {str(n): dict(projected_cpu_hours=n * measured['mean'] / 3600,
                               all_at_cap_cpu_hours=n * panel['cpu_cap'] / 3600)
                   for n in (3621, 44559)}
    true_reads = sum(receipts[trial]['planted_verdict'] == 'read' for trial in panel['insert_at'])
    control_reads = sum(receipts[trial]['verdicts'].get('read', 0)
                        for trial in panel['matched_streams'])
    complete = all(item['finished'] == item['expected_calls'] for item in receipts.values())
    checkpoint('STAGE2', status=('PASS' if complete and true_reads == 2 and not control_reads
                                 and kill['passed'] else 'FAIL' if complete else 'INCOMPLETE'),
               trials=receipts, errors=errors, planted_verified_reads=true_reads,
               control_verified_reads=control_reads, kill_test=kill, wrong_guess_cpu=measured,
               finnish_k12_cost=ceiling,
               cost_basis='A supplied-move ceiling only. Extrapolates K18 practice CPU to K12 list sizes.')
    print(read(OUT / 'STAGE2.json')['status'], flush=True)


def main():
    env = dict(os.environ)
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
        env[key] = '1'
    os.environ.update(env)
    require(read(OUT / 'STAGE1.json')['status'] == 'PASS', 'Stage 1 has not passed')
    end = start_stage('STAGE2', reserve=180)
    if not (OUT / 'PRACTICE_INPUTS.json').exists():
        draw()
    queue, errors = execute(read(PLAN), end)
    grade(queue, errors)


if __name__ == '__main__':
    main()
