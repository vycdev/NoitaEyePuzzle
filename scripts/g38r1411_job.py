"""Restartable long-job entry point for the frozen 1404 Noita puzzle gate."""
import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, suppress
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from threading import Condition, Event, Lock
import time

import gd1404_job as frozen
from gd1404_clock import ROOT, load, pin, write

JOB = ROOT / 'results/gate38_1411/generated'
SMOKE = ROOT / 'generated/g38r1411/smoke/run'
DEV_SPEC = ROOT / 'results/bankport3_1400_20261118/STAGE3_START.json'
HEARTBEAT = 900
SMOKE_SECONDS = 280
SMOKE_POOLS = (8,) * 6
SMOKE_BEAM = 4


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def free_disk():
    free = shutil.disk_usage(ROOT).free
    if free < frozen.DISK_FLOOR:
        raise OSError(f'Free disk {free} bytes is below 6 GiB')
    return free


def inside(root, relative):
    relative = Path(relative)
    path = root / relative
    if relative.is_absolute() or not path.resolve().is_relative_to(root):
        raise ValueError(f'Path escapes its permitted root: {path}')
    return path


def input_settings(smoke):
    seal, freeze, cutoffs, input_commit = frozen.settings()
    specs = [seal['generation_freeze'], freeze['selection'], freeze['thresholds'],
             *freeze['static_runtime'], *(row['packet'] for row in seal['rows'])]
    for spec in specs:
        inside(ROOT, spec['path'])
    cases = {row['case']: (row['packet'], freeze['pool_seeds'][row['case']]) for row in seal['rows']}
    if smoke:
        dev = load(DEV_SPEC)['input']
        frozen.match(dev, inside(ROOT, dev['path']))
        if any(dev['sha256'] == spec['sha256'] for spec, _ in cases.values()):
            raise ValueError('Smoke input must be distinct from every sealed packet')
        cases = {'dev0': (dev, list(range(141100, 141106))),
                 'dev1': (dev, list(range(141110, 141116)))}
    return freeze, cutoffs, input_commit, cases


def stage_assets(freeze):
    frozen.ASSETS.mkdir(parents=True, exist_ok=True)
    origin = frozen.DEFAULT_ORIGIN.resolve()
    for spec in freeze['static_runtime_assets']:
        source = frozen.match(spec, inside(origin, spec['path']))
        target = frozen.asset_path(spec)
        inside(ROOT, target.relative_to(ROOT))
        if not target.exists():
            free_disk()
            pending = target.with_suffix(target.suffix + '.copying')
            shutil.copy2(source, pending)
            frozen.match(spec, pending)
            pending.replace(target)
    frozen.init(origin, freeze)
    # Create the shared aliases before either case enters the frozen builder.
    for name in ('banks_tool', 'lm_en.bin', 'lm_fi.bin', 'S_en.bin', 'S_fi.bin'):
        alias = frozen.WORK / name
        target = frozen.ASSETS / name
        if not alias.is_symlink() and not alias.exists():
            alias.symlink_to(target)
        if alias.resolve() != target.resolve():
            raise ValueError(f'Unexpected builder alias {alias}')


class SerialExecutor:
    """Give each bank builder one slot while preserving its input and result order."""
    def __init__(self, max_workers):
        self.max_workers = max_workers

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def map(self, callback, values):
        return map(callback, values)


class Slots:
    """A case holds one slot, yielding it before a concurrent pair uses both."""
    def __init__(self, workers):
        self.idle = workers
        self.waiting = deque()
        self.ready = Condition()

    def acquire(self, count):
        ticket = object()
        with self.ready:
            self.waiting.append(ticket)
            self.ready.wait_for(lambda: self.waiting[0] is ticket and self.idle >= count)
            self.waiting.popleft()
            self.idle -= count
            self.ready.notify_all()

    def release(self, count):
        with self.ready:
            self.idle += count
            self.ready.notify_all()

    @contextmanager
    def reserve(self, count):
        self.acquire(count)
        try:
            yield
        finally:
            self.release(count)


class Children:
    """Track the task-owned process groups that the frozen timer starts."""
    def __init__(self, lock_fd, stop):
        self.lock_fd = lock_fd
        self.stop = stop
        self.lock = Lock()
        self.active = set()

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def Popen(self, *args, **kwargs):
        with self.lock:
            if self.stop.is_set():
                raise InterruptedError('Interrupted before native launch')
            free_disk()
            self.active = {child for child in self.active if child.poll() is None}
            # A dead controller cannot let a restart overlap an orphaned timer.
            child = subprocess.Popen(*args, pass_fds=(self.lock_fd,), **kwargs)
            self.active.add(child)
            return child

    def cancel(self):
        self.stop.set()
        with self.lock:
            for child in self.active:
                if child.poll() is None:
                    with suppress(ProcessLookupError):
                        os.killpg(child.pid, signal.SIGKILL)


def smoke_pool(builder):
    """Give the development pool a short warm start despite its full-run reserve."""
    builder.POOL_CAPS = SMOKE_POOLS
    extract = builder.extract

    def reduced_extract(name, names, namespace):
        extract(name, names, namespace)
        if name == 'tt1298_child.py':
            prepare = namespace['prepare']
            namespace['prepare'] = lambda packet, stem, seconds, seed: prepare(packet, stem, .35, seed)

    builder.extract = reduced_extract


def configure(directory, freeze, workers, session_start, smoke, children, slots):
    frozen.WORK = directory / 'work'
    frozen.RECEIPTS = frozen.WORK / 'receipts'
    frozen.ASSETS = frozen.WORK / 'assets'
    stage_assets(freeze)
    budget = freeze['long_job_awake_plan']
    hard = budget['hard_seconds'] - budget['reserve_for_grade_and_closeout']
    write(frozen.RECEIPTS / 'START.json', dict(start_awake=session_start, launch_floor_bytes=frozen.DISK_FLOOR,
                                               hard_awake_seconds=hard))
    # The development test has its own much shorter outer wall; the frozen
    # builder still checks space for its full-run reservations before launch.
    port, builder = frozen.configure(frozen.RECEIPTS, frozen.ASSETS, hard)
    builder.__file__ = __file__
    builder.ThreadPoolExecutor = SerialExecutor
    port.subprocess = children
    frozen.guard.table = frozen.local_model
    original_pair = port.run_pair

    def pair(label, source, domains, seconds):
        if workers == 1:
            return [port.run_beam(beam, f'{label}_{beam}', source, domains, seconds) for beam in port.BEAMS]
        slots.release(1)
        try:
            with slots.reserve(2):
                return original_pair(label, source, domains, seconds)
        finally:
            slots.acquire(1)

    port.run_pair = pair
    if smoke:
        os.environ['G38R1411_SMOKE'] = '1'
        frozen.CAP = port.DECODE_CAP = SMOKE_BEAM
        builder.POOL_CAPS = SMOKE_POOLS
        timed = builder.timed

        def reduced_timed(args, label, seconds):
            if args[0] == port.BIN['original']:
                packet = Path(args[1])
                lines = packet.read_text().splitlines()
                header = lines[0].split()
                header[3] = str(min(2.0, float(header[3])))
                lines[0] = ' '.join(header)
                packet.write_text('\n'.join(lines) + '\n')
                seconds = min(seconds, 12)
            return timed(args, label, seconds)

        extract = builder.extract

        def reduced_extract(name, names, namespace):
            extract(name, names, namespace)
            if name == 'ng1381_run.py':
                probe = namespace['probe_bank']
                namespace['probe_bank'] = lambda tag, source, bank, budget: probe(tag, source, bank, 6)

        builder.timed = reduced_timed
        builder.extract = reduced_extract
    else:
        os.environ.pop('G38R1411_SMOKE', None)
    return port, builder, hard


def check_finished(row, directory):
    prefix = directory / 'work'
    pins = [row[field] for field in ('source', 'domains', 'final_bank', 'expanded_bank', 'selected')]
    for run in row['runs']:
        pins.extend(run[field] for field in ('input', 'output', 'stream'))
    for spec in filter(None, pins):
        path = ROOT / spec['path']
        if not path.is_relative_to(prefix) or not path.resolve().is_relative_to(prefix):
            raise ValueError(f'Checkpoint artifact escapes the job tree: {path}')
        frozen.match(spec, path)


def stages(tag):
    phases = (f'POOLS_{tag}', f'BANK_{tag}', f'REPAIR_{tag}', f'PROBE_SEAL_{tag}_PROBE', f'BUILD_{tag}')
    seen = [phase for phase in phases if (frozen.RECEIPTS / f'{phase}.json').is_file()]
    pools = sum((frozen.RECEIPTS / f'POOL_{tag}_{i}.json').is_file() for i in range(6))
    return dict(completed_stages=seen, pool_restarts_finished=pools)


def run(directory, settings, workers, smoke, lock_fd, stop):
    freeze, cutoffs, input_commit, cases = settings
    progress_path = directory / 'PROGRESS.json'
    result_path = directory / 'RESULT.json'
    seal_path = directory / 'JOB_SEALED_OUTPUTS.json'
    identity_path = directory / 'JOB_START.json'
    endpoints = directory / 'completed'
    endpoints.mkdir(exist_ok=True)
    identity = dict(input_commit=input_commit, smoke=smoke, workers=workers,
                    inputs={case: spec['sha256'] for case, (spec, _) in cases.items()})
    if not identity_path.exists():
        write(identity_path, dict(identity=identity, utc=utc(), wall=time.time(), raw=awake()))
    started = load(identity_path)
    if started['identity'] != identity:
        raise ValueError('Resume identity differs from the original job')
    raw_elapsed = awake() - started['raw']
    wall_elapsed = time.time() - started['wall']
    elapsed = raw_elapsed if abs(raw_elapsed - wall_elapsed) < 120 else max(0, wall_elapsed)
    session_start = awake() - elapsed
    smoke_deadline = awake() + SMOKE_SECONDS
    slots = Slots(workers)
    children = Children(lock_fd, stop)
    port, builder, hard = configure(directory, freeze, workers, session_start, smoke, children, slots)
    finished, active = {}, {}
    for case in cases:
        saved = endpoints / f'{case}.json'
        if saved.is_file():
            receipt = load(saved)
            if receipt['case'] != case or receipt['input_sha256'] != identity['inputs'][case]:
                raise ValueError(f'Mismatched case checkpoint {saved}')
            check_finished(receipt, directory)
            finished[case] = receipt
            print(f'skip finished {case}', flush=True)
    pending = deque(case for case in cases if case not in finished)

    def progress(status, **extra):
        running = {case: dict(attempt=tag, **stages(tag)) for case, (tag, _) in active.items()}
        snapshot = dict(status=status, utc=utc(), awake_seconds=awake() - session_start, workers=workers,
                        finished=[dict(case=case, endpoint_complete=row['endpoint_complete'],
                                       certificates=row['certificates'], guarded_return=bool(row['selected']),
                                       selected_text_sha256=row['selected_text_sha256'])
                                  for case, row in finished.items()],
                        running=running, remaining=list(pending), **extra)
        write(progress_path, snapshot)
        return running

    def solve(case, tag):
        spec, seeds = cases[case]
        with slots.reserve(1):
            if stop.is_set():
                raise InterruptedError('Interrupted before case start')
            port.clock('case ' + tag, launch=True)
            packet = load(frozen.match(spec, inside(ROOT, spec['path'])))
            began = awake()
            row = frozen.run_case(port, builder, packet, tag, seeds, cutoffs)
            row.update(case=case, attempt=tag, input_sha256=spec['sha256'],
                       awake_seconds=awake() - began, completed_awake_seconds=awake() - session_start)
            check_finished(row, directory)
            return row

    last = awake()
    previous = progress('running')
    pool = ThreadPoolExecutor(max_workers=workers)
    try:
        while pending or active:
            if stop.is_set():
                raise InterruptedError('Stop signal received')
            if awake() - session_start >= hard or (smoke and awake() >= smoke_deadline):
                raise TimeoutError('Outer awake limit reached')
            free_disk()
            changed = False
            while pending and len(active) < workers:
                case = pending.popleft()
                tag = f'{case}_a{time.time_ns():x}'
                active[case] = tag, pool.submit(solve, case, tag)
                print(f'launch {case} {tag}', flush=True)
                changed = True
            for case, (_, future) in list(active.items()):
                if future.done():
                    row = future.result()
                    write(endpoints / f'{case}.json', row)
                    finished[case] = row
                    del active[case]
                    print(f'complete {case}', flush=True)
                    changed = True
            now = awake()
            current = {case: dict(attempt=tag, **stages(tag)) for case, (tag, _) in active.items()}
            if changed or current != previous or now - last >= HEARTBEAT:
                previous = progress('running')
                last = now
            if pending or active:
                stop.wait(.5)
    except InterruptedError as error:
        progress('interrupted', detail=str(error))
        return 143
    except Exception as error:
        progress('failed', detail=str(error))
        write(result_path, load(progress_path))
        raise
    finally:
        children.cancel()
        pool.shutdown(wait=True, cancel_futures=True)

    output = dict(status='DEVELOPMENT' if smoke else 'SEALED', input_commit=input_commit,
                  cases=[finished[case] for case in cases],
                  awake_seconds=max(row['completed_awake_seconds'] for row in finished.values()))
    if seal_path.is_file() and load(seal_path) != output:
        raise ValueError('Existing output seal differs from completed case checkpoints')
    if not seal_path.is_file():
        write(seal_path, output)
    progress('complete', output_seal=pin(seal_path))
    write(result_path, load(progress_path))
    return 0


def pool_command(args):
    tag, index, seed, assets, receipts, cap = args
    assets, receipts = Path(assets), Path(receipts)
    for path in (assets, receipts):
        if not path.resolve().is_relative_to(ROOT):
            raise ValueError(f'Pool path escapes the job copy: {path}')
    _, builder = frozen.configure(receipts, assets, int(cap))
    if os.environ.get('G38R1411_SMOKE') == '1':
        if not receipts.is_relative_to(SMOKE):
            raise ValueError('Development budgets require the smoke tree')
        smoke_pool(builder)
    builder.pool_worker(tag, int(index), int(seed), assets)


def main():
    if sys.argv[1:2] == ['pool']:
        pool_command(sys.argv[2:])
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--audit', action='store_true', help='check production paths without starting a case')
    args = parser.parse_args()
    if args.smoke and args.audit:
        parser.error('--smoke and --audit are separate')
    if sys.flags.optimize:
        parser.error('Frozen puzzle checks require Python assertions')
    settings = input_settings(args.smoke)
    if args.audit:
        freeze, _, commit, cases = settings
        for spec in freeze['static_runtime_assets']:
            root = frozen.DEFAULT_ORIGIN.resolve()
            frozen.match(spec, inside(root, spec['path']))
        for variable in ('JOB', 'SMOKE'):
            inside(ROOT, globals()[variable].relative_to(ROOT))
        print(f'PASS: {len(cases)} packet paths, frozen solver sources and ten read-only assets; seal {commit}')
        return 0
    workers = int(os.environ.get('LONGJOB_WORKERS', '2'))
    if not 1 <= workers <= 2:
        parser.error('LONGJOB_WORKERS must be 1 or 2')
    if not args.smoke and workers != settings[0]['workers']:
        parser.error('The production seal freezes two workers and concurrent beams')
    directory = SMOKE if args.smoke else JOB
    inside(ROOT, directory.relative_to(ROOT))
    free_disk()
    directory.mkdir(parents=True, exist_ok=True)
    stop = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    with (directory / 'LOCK').open('a') as lock:
        while not stop.is_set():
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                stop.wait(5)
        if stop.is_set():
            return 143
        return run(directory, settings, workers, args.smoke, lock.fileno(), stop)


if __name__ == '__main__':
    raise SystemExit(main())
