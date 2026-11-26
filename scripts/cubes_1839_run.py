"""Freeze, measure and grade the practice-reader branch census and pilot."""
from collections import Counter
import os
import random
import signal
from statistics import mean, stdev
import subprocess
import sys
import time

from cubes_1839_precheck import CONTROL, OUT, PILOT, SHUFFLE, WORK
from cubes_1839_search import HARD_MEMORY, site_domain
from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write

CAP = 24
SAMPLE = 12
STOCK_CAP = 188
PREFIX_CAP = 100
STAGE1_CPU = 2400


def checkpoint(label, **row):
    start = read(OUT / 'START.json')
    elapsed = awake() - start['awake']
    write(OUT / f'{label}.json', dict(utc=utc(), awake_seconds=elapsed, **row))


def begin(stage):
    start = read(OUT / 'START.json')
    deadline = min(start['awake'] + start['hard_awake_seconds'],
                   awake() + start['stage_limits_awake_seconds'][stage])
    if awake() >= deadline:
        raise TimeoutError('Step deadline expired')
    free_disk()
    original = read(OUT / f'STAGE{stage}_START.json')
    if original is not None and 'deadline_awake' in original:
        deadline = min(deadline, original['deadline_awake'])
    if awake() >= deadline:
        raise TimeoutError(f'Stage {stage} deadline expired')
    if original is None:
        checkpoint(f'STAGE{stage}_START', deadline_awake=deadline)
    return deadline


def freeze():
    assert not (OUT / 'PROTOCOL.json').exists()
    pins = read(OUT / 'STAGE0.json')
    packet = read(ROOT / pins['inputs'][CONTROL]['path'])
    letter, domain = site_domain(packet)
    # For each site of the selected letter, the independent tail domain is
    # one allowed layout of 25 further labelled sites or more. A deterministic
    # extension demonstrates that every 2..81 choice really occurs in the domain.
    n = packet['packet']['n']
    for site in domain:
        placed = {0, site}
        for candidate in range(2, n-1):
            if candidate not in placed and {(candidate-1) % n, (candidate+1) % n}.isdisjoint(placed):
                placed.add(candidate)
        assert len(placed) >= 27
    sample_seeds = {label: 18390200 + i for i, label in enumerate((SHUFFLE, *PILOT))}
    spec = dict(
        step=1839, reader=pins['revision'], split_letter=letter, sites=domain, branches=len(domain),
        partition='Site for the most frequent withheld letter in the 840 control, breaking ties by symbol index. '
                  'For fixed space at 0, positions 82, 0, 1 are prohibited. Each other site is legal before '
                  'message constraints. A key assigns exactly one site. The projection has one domain, '
                  'whose cardinality is the product 80. Each branch adds one positive unit clause.',
        branches_disjoint_exhaustive=True, independent_fresh_branch_states=True, sample_size=SAMPLE,
        awake_limits=read(OUT / 'START.json')['stage_limits_awake_seconds'], control_cpu_budget_seconds=STAGE1_CPU,
        branch_search_cpu_cap_seconds=CAP, branch_cpu_watchdog_seconds=CAP + 0.7,
        stock_search_cpu_cap_seconds=STOCK_CAP, stock_cpu_watchdog_seconds=STOCK_CAP + 6,
        prefix_build_cpu_cap_seconds=PREFIX_CAP, max_workers=2, hard_worker_memory_bytes=HARD_MEMORY,
        request_peak_limit_bytes=4*GIB, sample_seeds=sample_seeds,
        sampled_sites={k: random.Random(seed).sample(domain, SAMPLE) for k, seed in sample_seeds.items()},
        control_order_seed=18390100, control_order=random.Random(18390100).sample(domain, len(domain)),
        calibration_seeds=list(range(18390101, 18390121)),
        calibration_samples=[random.Random(seed).sample(domain, SAMPLE) for seed in range(18390101, 18390121)],
        solver='One common prepass with the pinned letter-unit reader for a replayable witness. '
               'Then the frozen CardPaths seed and connect_returns with guessed holds open are built once. '
               'Each fork starts from that same unsolved formula, adds its site unit, and checks all '
               'nine messages. A stock witness counts only in its physical branch. Rejected prefix models '
               'learn sound suffix nogoods on sites, rows that determine the complete reset deck, and '
               'rows used up to the first unreadable glyph. This is exhaustive if it terminates.',
        time_accounting='Branch CPU is wait4 user+system including its fork overhead, except for the '
                        'shuffle reset proof which uses its per-branch process CPU time. '
                        'The stock prepass and shared prefix build are fixed overhead, reported separately.',
        estimate='N * arithmetic mean of the uniformly drawn branch CPU measurements. '
                 'If some are right-censored, report the same projection using spent CPU as a '
                 'censored estimate, and the sampled spent CPU sum as a deterministic lower bound. '
                 'Calibrate against the uncensored branch census total, inclusive factor three in at '
                 'least 16 of 20 samples. A capped census cannot calibrate.',
        upper='For an entirely closed sample, one-sided Student t at 80% with finite population '
              'correction sqrt(1-m/N). Approximate under skew or rare hard branches.',
        decision='A 720 case requires an entirely closed sample, N times upper mean of at most '
                 '80 CPU h, and peak worker RSS strictly below 4 GiB. '
                 'Use at most 96 CPU h total (48 h at two workers), with 855 work first only if its '
                 'planned total upper budget is within 9.6 CPU h and total work fits. '
                 'Run each chosen deck in the frozen random order until the first text-reading legal replay.',
        job_order_seeds={label: 18390300+i for i, label in enumerate(PILOT)},
        pinned_precheck=pin(OUT / 'STAGE0.json'),
        files=[pin(ROOT / 'scripts' / f'cubes_1839_{part}.py') for part in ('precheck', 'search', 'run')],
    )
    assert len(domain) * (CAP + .7) + spec['stock_cpu_watchdog_seconds'] + PREFIX_CAP < STAGE1_CPU
    checkpoint('PROTOCOL', **spec)


def run_child(mode, label, folder, deadline, internal_cap, watchdog, workers, stop_at_read=False):
    free_disk()
    if awake() >= deadline:
        return dict(status='STAGE_LIMIT', cpu_seconds=0)
    assets = read(OUT / 'STAGE0.json')['assets']
    launcher = ROOT / assets['sh1723_footprint']['path']
    args = [str(launcher), str(HARD_MEMORY), str(watchdog), sys.executable, '-B',
            str(ROOT / 'scripts/cubes_1839_search.py'), mode, label, str(folder), str(deadline),
            str(internal_cap), str(workers), str(int(stop_at_read))]
    started = awake()
    stop = None
    max_threads = 0
    with (folder / f'{mode}.log').open('ab') as stream:
        child = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, exit_status, use = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                max_threads = max(max_threads, task_info(child.pid)[2])
                if stop is None and awake() >= deadline:
                    stop = 'STAGE_LIMIT'
                    child.terminate()
                if stop and awake() >= deadline + 8:
                    child.kill()
                time.sleep(.25)
        except BaseException:
            child.terminate()
            _, exit_status, _ = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(exit_status)
            raise
        child.returncode = os.waitstatus_to_exitcode(exit_status)
    log = (folder / f'{mode}.log').read_text()
    assert max_threads <= 1, (mode, max_threads)
    result = dict(status=stop or ('FINISHED' if child.returncode == 0 else 'INCOMPLETE'),
                  returncode=child.returncode, reaped=True, cpu_seconds=use.ru_utime + use.ru_stime,
                  awake_seconds=awake() - started, peak_rss_bytes=use.ru_maxrss,
                  peak_threads=max_threads, footprint_confirmed=f'FOOTPRINT_ACTIVE {HARD_MEMORY}' in log)
    if not result['footprint_confirmed']:
        raise RuntimeError(log[-2000:])
    return result


def manifest(label, sites, deadline, spec, workers=2, top=WORK, stop_at_read=False):
    folder = top / label
    folder.mkdir(exist_ok=True, parents=True)
    order = folder / 'ORDER.json'
    if order.exists():
        assert read(order) == sites
    else:
        write(order, sites)
    stock_time = folder / 'stock-timing.json'
    if label != SHUFFLE and not stock_time.exists():
        timing = run_child('stock', label, folder, deadline, STOCK_CAP, STOCK_CAP + 6, 1)
        row = read(folder / 'stock.json')
        timing['reader_status'] = row['status'] if row else None
        write(stock_time, timing)
    sweep_time = folder / 'sweep-timing.json'
    previous = read(sweep_time)
    if not (previous and previous['status'] == 'FINISHED'
            and all((folder / 'branches' / f'{site:02}.json').exists() for site in sites)):
        timing = run_child('sweep', label, folder, deadline, CAP, PREFIX_CAP + 15, workers, stop_at_read)
        write(sweep_time, timing)
    return folder


def measure(label, sites, folder, spec, reference=None):
    decisions, grade = [], {}
    for site in sites:
        raw = read(folder / 'branches' / f'{site:02}.json')
        if not raw:
            continue
        cpu = raw.pop('process_cpu_seconds', raw['branch_cpu_seconds'])
        key = raw.pop('key', None)
        if key is not None:
            from fs1795_reader import certify

            packet = read(ROOT / read(OUT / 'STAGE0.json')['inputs'][label]['path'])['packet']
            assert key['sites'][spec['split_letter']] == site
            assert certify(packet, key) == raw['replay']
            if reference is not None:
                matched = sum(a == b for line, truth in zip(key['plaintext'], reference['plaintext'], strict=True)
                              for a, b in zip(line, truth, strict=True))
                grade[site] = dict(correct_letters=matched, sites_match=key['sites'] == reference['sites'],
                                   reset_matches=key['q'] == reference['q'], exact_text=matched == 1027)
            raw['witness_file'] = pin(folder / 'branches' / f'{site:02}.json')
            raw['letters_read'] = raw['replay']['letters']
        decisions.append(dict(cpu_seconds=cpu, **raw))
    counts = Counter(row['status'] for row in decisions)
    counts['MISSING'] = len(sites) - len(decisions)
    closed = [row['cpu_seconds'] for row in decisions if row['status'] in ('SAT', 'UNSAT')]
    all_closed = len(closed) == len(sites)
    measured_cpu = sum(row['cpu_seconds'] for row in decisions)
    projection = spec['branches'] * measured_cpu / len(sites) if len(decisions) == len(sites) else None
    stock = read(folder / 'stock-timing.json') or {}
    sweep_timing = read(folder / 'sweep-timing.json') or {}
    prefix = read(folder / 'prefix.json') or {}
    # Darwin wait4 includes reaped descendants. Only bill that work once.
    overhead = stock.get('cpu_seconds', 0) + max(0, sweep_timing.get('cpu_seconds', 0) - measured_cpu)
    rss = max(stock.get('peak_rss_bytes', 0), sweep_timing.get('peak_rss_bytes', 0),
              *(row.get('peak_rss_bytes', 0) for row in decisions), 0)
    return dict(case=label, statuses=dict(counts), all_closed=all_closed, closed=len(closed),
                branches=decisions, exact_grades=grade, sampled_cpu_seconds=measured_cpu,
                mean_closed_cpu_seconds=mean(closed) if closed else None,
                max_closed_cpu_seconds=max(closed) if closed else None,
                estimate_cpu_seconds=projection if all_closed else None,
                censored_projection_cpu_seconds=projection if not all_closed else None,
                sample_only_lower_bound_cpu_seconds=measured_cpu,
                peak_rss_bytes=rss, shared_cpu_seconds=overhead, inclusive_cpu_seconds=measured_cpu+overhead,
                stock=stock, prefix=prefix, sweep_timing=sweep_timing)


def control(spec):
    deadline = begin(1)
    control_start = manifest(SHUFFLE, spec['sampled_sites'][SHUFFLE], deadline, spec)
    shuffle = measure(SHUFFLE, spec['sampled_sites'][SHUFFLE], control_start, spec)
    shuffle_pass = shuffle['statuses'].get('UNSAT', 0) == SAMPLE and shuffle['all_closed']
    checkpoint('CONTROL_B', status='PASS' if shuffle_pass else 'FAIL', **shuffle)
    order = spec['control_order']
    folder = manifest(CONTROL, order, deadline, spec)
    pins = read(OUT / 'STAGE0.json')
    reference = read(ROOT / verify(pins['known_key'])['path'])
    sweep = measure(CONTROL, order, folder, spec, reference)
    census = sweep['sampled_cpu_seconds'] if sweep['all_closed'] else None
    expected_site = reference['sites'][spec['split_letter']]
    grades = sweep['exact_grades']
    read_control = expected_site in grades and grades[expected_site]['exact_text']
    equivalent = all(row['exact_text'] for row in grades.values())
    ratio_rows = []
    if census is not None:
        times = {row['site']: row['cpu_seconds'] for row in sweep['branches']}
        for selection in spec['calibration_samples']:
            total = len(order) * mean(times[site] for site in selection)
            ratio_rows.append(dict(estimate_cpu_seconds=total, ratio=total/census,
                                   hit=census/3 <= total <= 3*census))
    hits = sum(row['hit'] for row in ratio_rows) if ratio_rows else None
    a_pass = read_control and equivalent and sweep['all_closed'] and sweep['inclusive_cpu_seconds'] <= STAGE1_CPU
    a_pass &= sweep['sweep_timing']['status'] == 'FINISHED'
    passed = a_pass and hits is not None and hits >= 16 and shuffle_pass
    checkpoint('STAGE1', status='PASS' if passed else 'CONTROL_STOP', true_sweep_cpu_seconds=census,
               control_a_pass=a_pass, control_b_pass=shuffle_pass, reference_site=expected_site,
               read_control=read_control, equivalent_keys_only=equivalent, calibration_hits=hits,
               calibration=ratio_rows, calibration_samples=20, **sweep)


def study(spec):
    stage1 = read(OUT / 'STAGE1.json')
    if stage1['status'] != 'PASS':
        checkpoint('STAGE2_START', status='GATED')
        checkpoint('STAGE2', status='GATED', reason='Control or calibration did not pass',
                   cases={label: {'status': 'NOT_RUN'} for label in PILOT})
        return
    from scipy.stats import t

    deadline = begin(2)
    cases = {}
    for label in PILOT:
        sites = spec['sampled_sites'][label]
        folder = manifest(label, sites, deadline, spec)
        estimate = measure(label, sites, folder, spec)
        if estimate['all_closed']:
            costs = [branch['cpu_seconds'] for branch in estimate['branches']]
            correction = (1 - SAMPLE / spec['branches']) ** .5
            bound = mean(costs) + t.ppf(.8, SAMPLE - 1) * stdev(costs) * correction / SAMPLE**.5
            estimate['upper_80_cpu_seconds'] = bound * spec['branches']
        cases[label] = estimate
        checkpoint('STAGE2', status='RUNNING', cases=cases)
    checkpoint('STAGE2', status='COMPLETE', cases=cases)


def decide(spec):
    begin(3)
    pilot = read(OUT / 'STAGE2.json')
    candidates = {}
    for label, row in pilot['cases'].items():
        upper = row.get('upper_80_cpu_seconds')
        qualifies = upper is not None and upper <= 80*3600 and row['peak_rss_bytes'] < 4*GIB
        candidates[label] = dict(qualifies=qualifies, upper_80_cpu_seconds=upper,
                                 peak_rss_bytes=row.get('peak_rss_bytes'),
                                 estimate_cpu_seconds=row.get('estimate_cpu_seconds'),
                                 censored_projection_cpu_seconds=row.get('censored_projection_cpu_seconds'))
    selected = [label for label in PILOT if label.endswith('720') and candidates[label]['qualifies']]
    selected.sort(key=lambda label: candidates[label]['upper_80_cpu_seconds'])
    def total(label):
        return candidates[label]['upper_80_cpu_seconds'] + pilot['cases'][label]['shared_cpu_seconds']
    if len(selected) == 2 and sum(map(total, selected)) > 96*3600:
        selected.pop()
    early = [label for label in PILOT if label.endswith('855') and candidates[label]['qualifies']]
    if sum(map(total, early)) > 9.6*3600 or sum(map(total, early + selected)) > 96*3600:
        early = []
    decks = early + selected if selected else []
    checkpoint('DECISION', status='QUALIFIES_PENDING_RESUME_TEST' if decks else 'NO_REQUEST',
               candidates=candidates, job_decks=decks, request_written=False,
               reason='Stage 1 did not pass' if pilot['status'] == 'GATED' else
               '720 qualification and memory checks applied',
               job_orders={label: random.Random(spec['job_order_seeds'][label]).sample(
                   spec['sites'], spec['branches']) for label in decks})


def main(mode):
    environment(WORK / 'tmp')
    if mode == 'freeze':
        freeze()
        return
    spec = read(OUT / 'PROTOCOL.json')
    verify(spec['pinned_precheck'])
    updated = {}
    for name in ('LAUNCH_REPAIR', 'SHUFFLE_FRAME_REPAIR'):
        repair = read(OUT / f'{name}.json')
        if repair:
            verify(repair['protocol'])
            updated.update({item['path']: item for item in repair['files']})
    for item in spec['files']:
        verify(updated.get(item['path'], item))
    if mode == 'control':
        control(spec)
    elif mode == 'pilot':
        study(spec)
    elif mode == 'decide':
        decide(spec)


if __name__ == '__main__':
    def interrupt(signum, _frame):
        raise InterruptedError(f'Received signal {signum}')

    signal.signal(signal.SIGTERM, interrupt)
    main(*sys.argv[1:])
