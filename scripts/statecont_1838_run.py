"""Budget and audit the synthetic sites-withheld continuation controls."""
import os
import ctypes
from math import ceil
import signal
import subprocess
import sys
import time

from ft1578_runtime import GIB, LIBPROC, ROOT, awake, environment, free_disk, read, task_info, utc, write

WORK = ROOT / 'generated/statecont_1838'
OUT = ROOT / 'results/statecont_1838_20261126'
ASSETS = WORK / 'assets'


def receipt(name, **fields):
    start = read(OUT / 'START.json')
    write(OUT / f'{name}.json', dict(utc=utc(), awake_seconds=awake() - start['awake'],
                                    free_disk_bytes=free_disk(), **fields))


def run_worker(mode, case, name, end, budget, extra_env=None):
    free_disk()
    if awake() >= end:
        raise TimeoutError(mode)
    output = WORK / 'runs' / f'{name}.json'
    log = output.with_suffix('.log')
    watchdog = budget + (15 if mode == 'baseline' else 65)
    cmd = [str(ASSETS / 'sh1723_footprint'), str(5 * GIB), str(watchdog),
           sys.executable, '-B', str(ROOT / 'scripts/statecont_1838_worker.py'),
           mode, str(WORK / 'inputs' / f'{case}.json'), str(output), str(end), str(budget)]
    started = awake()
    env = dict(os.environ, **(extra_env or {}))
    if mode != 'baseline':
        env['DYLD_INSERT_LIBRARIES'] = str(ASSETS / 'statecont_1838_arena.dylib')
        env['PYTHONFAULTHANDLER'] = '1'
    with log.open('xb') as stream:
        child = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, env=env)
        peak_footprint = peak_threads = 0
        usage_data = (ctypes.c_uint64 * 48)()
        try:
            killed = False
            while True:
                pid, raw, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                if LIBPROC.proc_pid_rusage(child.pid, 4, usage_data) == 0:
                    peak_footprint = max(peak_footprint, usage_data[30])
                peak_threads = max(peak_threads, task_info(child.pid)[2])
                if mode == 'kept' and output.exists() and read(output)['status'] == 'CHECKPOINTED':
                    killed = True
                    child.kill()
                    _, raw, usage = os.wait4(child.pid, 0)
                    break
                if awake() >= end:
                    child.kill()
                    _, raw, usage = os.wait4(child.pid, 0)
                    break
                time.sleep(.35)
        except BaseException:
            child.kill()
            os.wait4(child.pid, 0)
            raise
    child.returncode = os.waitstatus_to_exitcode(raw)
    log_text = log.read_text(errors='replace')
    result = read(output)
    qualified = f'FOOTPRINT_ACTIVE {5 * GIB}' in log_text
    timing = dict(returncode=child.returncode, reaped=True, footprint_confirmed=qualified,
                  cpu_seconds=usage.ru_utime + usage.ru_stime, peak_rss_bytes=usage.ru_maxrss,
                  awake_seconds=awake() - started, killed_after_checkpoint=killed,
                  hard_cpu_watchdog_seconds=watchdog, peak_sampled_threads=peak_threads,
                  peak_sampled_footprint_bytes=peak_footprint)
    expected = -signal.SIGKILL if killed else 0
    write(output.with_suffix('.timing.json'), timing)
    if not qualified or child.returncode != expected or result is None:
        raise RuntimeError((timing, log_text[-2500:]))
    assert peak_threads <= 1
    return result, timing


def baseline():
    start = read(OUT / 'START.json')
    end = min(start['awake'] + start['limit_awake_seconds'], awake() + 2700)
    receipt('STAGE1_START', deadline_awake=end, case='sealed-en0', baseline_budget_cpu=450)
    result, timing = run_worker('baseline', 'sealed-en0', 'baseline', end, 450)
    from ft1578_runtime import pin

    output = WORK / 'runs' / 'baseline.json'
    frozen_key = read(WORK / 'archive/sealed-en0.witness.json')
    receipt('STAGE1_BASELINE', status=result['status'], timing=timing,
            reader_cpu_seconds=result['cpu_seconds'], trace=pin(output),
            replay=result.get('replay'), same_archived_key=result.get('key') == frozen_key,
            queries=result['queries'],
            full_cpu_seconds=[row.get('full_cpu_seconds') for row in result['candidates']])


def control(repair=False):
    stage = read(OUT / 'STAGE1_START.json')
    end = stage['deadline_awake']
    base = read(OUT / 'STAGE1_BASELINE.json')
    pins = read(OUT / 'STAGE0.json')
    write(WORK / 'runs/local-config.json', {'pysolvers': pins['pysolvers']})
    prefix = 'repair' if repair else 'control'
    option = {'STATECONT_DETERMINISTIC': str(int(repair))}
    reference, reference_timing = run_worker('continuous', 'sealed-en0', f'{prefix}-continuous', end, 450,
                                             option | {'STATECONT_CASE': f'{prefix}-continuous'})
    pieces = []
    quarter = ceil(reference['search_cpu_seconds'] / 4)
    for index in range(1, 5):
        row, timing = run_worker('kept', 'sealed-en0', f'{prefix}-chunk-{index}', end, quarter,
                                 option | {'STATECONT_CASE': prefix})
        if pieces:
            previous = pieces[-1]['result']
            assert row['before']['native_stats'] == previous['native_stats']
            assert row['before']['native_calls'] == previous['native_calls']
            assert row['before']['search_cpu_seconds'] == previous['search_cpu_seconds']
        pieces.append(dict(result={k: v for k, v in row.items() if k != 'key'}, timing=timing))
        receipt(f'STAGE1_{prefix.upper()}_PROGRESS', chunks=pieces)
        if row['status'] != 'CHECKPOINTED':
            break
    shuffle, shuffle_timing = run_worker('kept', 'sealed-shuffle', f'{prefix}-shuffle', end, quarter,
                                         option | {'STATECONT_CASE': f'{prefix}-shuffle'})
    from ft1578_runtime import pin

    stock = read(WORK / 'runs/baseline.json')
    same_key = reference['key'] is not None and reference['key'] == row['key']
    keys_match_stock = {kind: r['key'] is not None and r['key'] == stock['key']
                        for kind, r in [('continuous', reference), ('chunked', row)]}
    projected = 'cpu_finish_projection' if repair else 'cpu_finish_scope'
    forecasts = [p['result'][projected] for p in pieces[:2]]
    elapsed = row['search_cpu_seconds']
    calibrated = (len(forecasts) == 2 and all(value is not None and elapsed/3 <= value <= 3*elapsed
                                              for value in forecasts))
    passed = (reference['status'] == row['status'] == 'LEGAL_KEY' and same_key and calibrated and
              len(pieces) == 4 and all(p['timing']['killed_after_checkpoint'] for p in pieces[:3]) and
              shuffle['status'] in {'PROVED_KEYLESS', 'CHECKPOINTED'})
    receipt(f'STAGE1_{prefix.upper()}', status='PASS' if passed else 'FAIL',
            chunks=pieces, uninterrupted={k: v for k, v in reference.items() if k != 'key'},
            uninterrupted_timing=reference_timing, stock_cpu_seconds=base['reader_cpu_seconds'],
            same_exact_key=same_key, same_stock_key=keys_match_stock, projected_finish_cpu_seconds=forecasts,
            calibrated=calibrated, measure=projected, quarter_cpu_seconds=quarter,
            read_witness=pin(WORK / 'runs' / f'{prefix}-chunk-{len(pieces)}.json'),
            shuffle={k: v for k, v in shuffle.items() if k != 'key'}, shuffle_timing=shuffle_timing)


if __name__ == '__main__':
    environment(WORK / 'tmp')
    {'baseline': baseline, 'control': control, 'repair': lambda: control(True)}[sys.argv[1]]()
