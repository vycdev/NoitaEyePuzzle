"""Run frozen single-thread Noita practice decoders and seal timed R2 selections."""
import argparse
import contextlib
import fcntl
import hashlib
import heapq
import json
import os
import signal
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from lb1394_common import (
    ASSETS, BULK, FLOOR, RECEIPTS, ROOT, TERMINAL, awake, evaluate_witness, free_disk,
    load, parse_packet, pin, render_runtime, rows, select_r2, setup_environment,
    utc, verify_pin, write,
)

JOB = ROOT / 'results/longbudget_1394/generated'
PLAN = RECEIPTS / 'PLAN.json'


def artifact(run, suffix):
    return run / ('native.json' + suffix)


def cutoff_metadata(path, cutoffs):
    """Rank by S with encounter-order ties; compare only native times."""
    tops = {cutoff: [] for cutoff in cutoffs}
    readable = dict.fromkeys(cutoffs, 0)
    counts = dict.fromkeys(cutoffs, 0)
    total = 0
    previous = -1
    for total, row in enumerate(rows(path), 1):
        rank, seconds = row['rank'], row['seconds']
        if rank != total or seconds < previous:
            raise ValueError('Certificate order is inconsistent')
        previous = seconds
        for cutoff, top in tops.items():
            if seconds > cutoff:
                continue
            counts[cutoff] += 1
            readable[cutoff] += row['old4'] >= FLOOR
            item = (row['S'], -rank, row)
            if len(top) < 20:
                heapq.heappush(top, item)
            elif item[:2] > top[0][:2]:
                heapq.heapreplace(top, item)
    return total, {
        cutoff: (counts[cutoff], readable[cutoff], [item[2] for item in sorted(top, reverse=True)])
        for cutoff, top in tops.items()
    }


def grade_cutoff(cutoff, summary, streams, packet, selected_path):
    count, readable, top = summary
    needed = {item['rank']: item for item in top}
    candidates = {}
    for stream in streams:
        for row in rows(stream):
            rank = row['rank']
            if rank in needed and rank not in candidates:
                meta = needed[rank]
                text = evaluate_witness(row['witness'], packet)
                if (hashlib.sha256(text).hexdigest() != meta['text_sha256'] or
                        row['witness']['S_unknown_mean'] != meta['S'] or row['seconds'] != meta['seconds']):
                    raise ValueError(f'Witness does not match certificate {rank}')
                candidates[rank] = (meta, text, row['witness'])
        if len(candidates) == len(needed):
            break
    missing = sorted(needed.keys() - candidates.keys())
    detail = dict(seconds=cutoff, certificates=count, readable_certificates=readable,
                  top_ranks=list(needed), missing_ranks=missing)
    if missing:
        return dict(detail, r2='needs_witness_replay')
    chosen = select_r2([(candidates[rank][0], candidates[rank][1]) for rank in needed])
    if chosen is None:
        return dict(detail, r2='abstain')
    write(selected_path, candidates[chosen['rank']][2])
    return dict(detail, r2='return', selected=chosen, witness=pin(selected_path))


@dataclass
class Active:
    case: dict
    directory: Path
    native: subprocess.Popen
    start: float
    captured: set = field(default_factory=set)

    def capture(self, cutoffs):
        elapsed = awake() - self.start
        if not any(abs(elapsed - cutoff) <= 20 for cutoff in cutoffs):
            return
        source = artifact(self.directory, '.texts.jsonl')
        try:
            info = source.stat()
        except FileNotFoundError:
            return
        version = info.st_ino, info.st_mtime_ns
        if version not in self.captured:
            target = self.directory / f'snapshot-{len(self.captured):02d}.jsonl'
            os.link(source, target)
            self.captured.add(version)


def launch(case, budget, directory):
    free_disk()
    source = ROOT / case['input']['path']
    verify_pin(case['input'])
    directory.mkdir()
    packet = directory / 'input.txt'
    render_runtime(source, packet, budget, case['language'])
    start = awake()
    with (directory / 'solver.log').open('w') as log:
        child = subprocess.Popen([ASSETS / 'refill', packet, artifact(directory, '')],
                                 cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    print(f'launch {case["case"]} pid={child.pid} cap={budget}', flush=True)
    return Active(case, directory, child, start)


def finish(active, budget, cutoffs):
    directory, child = active.directory, active.native
    reason = None
    if child.poll() is None:
        reason = 'WATCHDOG'
        child.kill()
    child.wait()
    elapsed = awake() - active.start
    outcome = dict(case=active.case['case'], attempt=str(directory.relative_to(ROOT)),
                   cap_seconds=budget, awake_seconds=elapsed, pid=child.pid, returncode=child.returncode,
                   stop_reason=reason, utc=utc(), evaluations=[])
    if child.returncode == 0:
        native = load(artifact(directory, ''))
        if native['status'] not in TERMINAL:
            raise ValueError(f'Unexpected native terminal status {native["status"]}')
        cert = artifact(directory, '.certificates.jsonl')
        total, metadata = cutoff_metadata(cert, cutoffs)
        if total != native['distinct_texts']:
            raise ValueError(f'Expected {native["distinct_texts"]} certificates, found {total}')
        packet = parse_packet(ROOT / active.case['input']['path'])
        streams = [artifact(directory, '.texts.jsonl'), *sorted(directory.glob('snapshot-*.jsonl'))]
        for cutoff, summary in metadata.items():
            detail = grade_cutoff(cutoff, summary, streams, packet, directory / f'R2_{cutoff}.json')
            outcome['evaluations'].append(detail)
        outcome.update(native_status=native['status'], native_seconds=native['elapsed_seconds'],
                       certificates=total, expanded=native['expanded'],
                       peak_rss_bytes=native['peak_rss_bytes'])
    else:
        outcome.update(native_status='ERROR', certificates=None)
    outcome['files'] = [pin(path) for path in sorted(directory.iterdir()) if path.is_file()]
    write(directory / 'SEALED.json', outcome)
    print(f'complete {outcome["case"]} {outcome["native_status"]} certs={outcome["certificates"]}', flush=True)
    return outcome


def progress(directory, completed, active, order, budget):
    running = {}
    for case, item in active.items():
        native = artifact(item.directory, '')
        current = load(native) if native.exists() else {}
        best = next(rows(artifact(item.directory, '.texts.jsonl')), None)
        running[case] = dict(awake_seconds=awake() - item.start,
                             native_seconds=current.get('elapsed_seconds'),
                             expanded=current.get('expanded'),
                             certificates=current.get('distinct_texts'),
                             first_certificate_seconds=current.get('first_certificate_seconds'),
                             best_retained_S=best['witness']['S_unknown_mean'] if best else None)
    snapshot = dict(utc=utc(), budget_seconds=budget, finished=list(completed.values()),
                    running=running, remaining=[case for case in order if case not in completed and case not in active])
    write(directory / 'PROGRESS.json', snapshot)
    return snapshot


def append_checkpoint(path, entries):
    # Replace an atomically written logical append, so an interrupted write cannot
    # leave a torn line or mark an unfinished attempt complete.
    temporary = path.with_suffix('.tmp')
    with temporary.open('w') as stream:
        for entry in entries:
            stream.write(json.dumps(entry, sort_keys=True) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def interrupt(signum, _frame):
    raise SystemExit(128 + signum)


def run(directory, plan, workers, test=False):
    check = directory / 'CHECKPOINT.jsonl'
    completed = {}
    for entry in rows(check):
        seal = load(ROOT / entry['attempt'] / 'SEALED.json')
        if entry != seal or entry['case'] in completed:
            raise ValueError('Unmatched or duplicate completed-case seal')
        completed[entry['case']] = entry
        print(f'skip finished {entry["case"]}', flush=True)
    cases = {case['case']: case for case in plan['cases']}
    groups, budget = plan['order'], plan['budget_seconds']
    if test:
        groups, budget = [groups[0]], 60
    order = [case for group in groups for case in group]
    if not completed.keys() <= set(order):
        raise ValueError('Checkpoint case is outside the frozen order')
    cutoffs = sorted({x for x in plan['cutoffs_seconds'] if x < budget} | {budget})
    active = {}
    last_progress = awake()
    progress(directory, completed, active, order, budget)
    try:
        for group in groups:
            pending = [case for case in group if case not in completed]
            while pending or active:
                while pending and len(active) < workers:
                    case = pending.pop(0)
                    attempts = directory / 'attempts'
                    attempts.mkdir(exist_ok=True)
                    attempt = attempts / f'{case}-{time.time_ns()}'
                    # Register a spawned child before allowing a stop signal to
                    # unwind this supervisor.
                    stop_signals = {signal.SIGTERM, signal.SIGINT}
                    signal.pthread_sigmask(signal.SIG_BLOCK, stop_signals)
                    try:
                        active[case] = launch(cases[case], budget, attempt)
                    finally:
                        signal.pthread_sigmask(signal.SIG_UNBLOCK, stop_signals)
                    progress(directory, completed, active, order, budget)
                for case, item in list(active.items()):
                    item.capture(cutoffs[:-1])
                    if item.native.poll() is not None or awake() - item.start >= budget + 25:
                        outcome = finish(item, budget, cutoffs)
                        completed[case] = outcome
                        append_checkpoint(check, completed.values())
                        del active[case]
                        progress(directory, completed, active, order, budget)
                        last_progress = awake()
                if awake() - last_progress >= 900:
                    progress(directory, completed, active, order, budget)
                    last_progress = awake()
                if active:
                    time.sleep(1)
    finally:
        # Children share the runner's process group. On ordinary interruption,
        # reap them here before the runner restarts from the durable checkpoint.
        for item in active.values():
            if item.native.poll() is None:
                with contextlib.suppress(ProcessLookupError):
                    item.native.kill()
        for item in active.values():
            item.native.wait()
            print(f'reaped interrupted {item.case["case"]} pid={item.native.pid}', flush=True)
    result = progress(directory, completed, active, order, budget)
    write(directory / 'RESULT.json', dict(result, status='complete'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='use two isolated 60-second test cases')
    parser.add_argument('--test-plan', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.test_plan and not args.test:
        parser.error('--test-plan requires --test')
    workers = int(os.environ.get('LONGJOB_WORKERS', '2'))
    if not 1 <= workers <= 2:
        parser.error('LONGJOB_WORKERS must be 1 or 2')
    setup_environment()
    directory = BULK / 'resume_test' if args.test else JOB
    directory.mkdir(parents=True, exist_ok=True)
    plan = load(BULK / args.test_plan) if args.test_plan else load(PLAN)
    with (directory / 'LOCK').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for entry in plan['assets']:
            verify_pin(entry)
        signal.signal(signal.SIGTERM, interrupt)
        signal.signal(signal.SIGINT, interrupt)
        run(directory, plan, workers, args.test)


if __name__ == '__main__':
    main()
