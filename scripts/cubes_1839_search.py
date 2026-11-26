"""Disjoint physical reader-site branches on the pinned synthetic puzzles."""
from collections import Counter
import os
from pathlib import Path
import resource
import signal
import sys
import time

from cubes_1839_precheck import CONTROL, OUT, SHUFFLE, WORK
from ft1578_runtime import GIB, ROOT, awake, environment, read, task_info, verify, write

HARD_MEMORY = 5 * GIB


def site_domain(data, letter=None):
    """Use only the public crib and the fixed-site menu to choose a branch variable."""
    packet, menus = data['packet'], data['menus']
    n, a = packet['n'], packet['a']
    assert (n, a) == (83, 27)
    fixed = [(x, menu[0]) for x, menu in enumerate(menus) if len(menu) == 1]
    assert fixed == [(26, 0)]
    assert all(set(menu) == set(range(n)) for menu in menus[:26])
    if letter is None:
        counts = Counter(x for body in packet['crib'] for x in body if x is not None)
        letter = min(range(26), key=lambda x: (-counts[x], x))
    assert 0 <= letter < 26
    return letter, tuple(range(2, n - 1))


def decode_or_block(packet, supplied, observations, key, pool):
    """Exact lazy suffix check, with a nogood on precisely the rows fixed in replay."""
    from fs1811_repair import reset_groups

    _, positions = reset_groups(supplied, observations, key['sites'], key['T'])
    n = packet['n']
    assert len(positions) == n and all(len(glyphs) == 1 for glyphs in positions.values())
    q = [next(iter(positions[i])) for i in range(n)]
    assert sorted(q) == list(range(n))
    readers = {site: letter for letter, site in enumerate(key['sites'])}
    actions = [[(old + 1) % n for old in row] for row in key['T']]
    # Fix all rows used to infer the reset deck, even in other messages.
    root_rows = {letter for body in supplied['crib'] for letter in body[:-1]}
    plaintext = []
    for crib, glyphs in zip(packet['crib'], packet['ciphertext'], strict=True):
        deck = q
        used = root_rows.copy()
        body = []
        for given, glyph in zip(crib, glyphs, strict=True):
            letter = readers.get(deck.index(glyph))
            if given is not None:
                assert given == letter, 'Exact prefix solver disagreed with direct replay'
            if letter is None:
                pins = set(pool.site_pins(key['sites']))
                pins.update(lit for x in used for lit in pool.row_pins(x, key['T'][x]))
                return None, [-lit for lit in sorted(pins) if abs(lit) > 1]
            body.append(letter)
            used.add(letter)
            deck = [deck[old] for old in actions[letter]]
        plaintext.append(body)
    return key | {'plaintext': plaintext, 'q': q}, None


def branch(data, supplied, observations, paths, solver, stock, letter, site, bridge, end, cap):
    from cw1656_worker import timed_solver
    from fs1795_reader import certify
    from fs1811_repair import selected_key, solve

    began = time.process_time()
    pool = paths.pool
    unit = pool.sites[letter][site]
    assert unit > 1
    paths.formula.raw([unit])
    fields = dict(site=site, split_letter=letter, unit_literal=unit, rejected_prefix_models=0)
    if stock is not None and stock['sites'][letter] == site:
        fields.update(status='SAT', approach='frozen reader witness certified in branch',
                      replay=certify(data['packet'], stock), key=stock)
    else:
        with timed_solver(solver, bridge) as (timer, _):
            while True:
                answer = solve(solver, timer, [], end, began + cap)
                if answer is not True:
                    fields.update(status='UNSAT' if answer is False else 'CAPPED',
                                  approach='exact prefix with physical suffix replay',
                                  native=solver.accum_stats())
                    break
                selected = selected_key(pool, solver.get_model())
                assert selected['sites'][letter] == site
                key, blocker = decode_or_block(data['packet'], supplied, observations, selected, pool)
                if key is not None:
                    fields.update(status='SAT', approach='exact prefix with physical suffix replay',
                                  replay=certify(data['packet'], key), key=key, native=solver.accum_stats())
                    break
                paths.formula.add(*blocker)
                fields['rejected_prefix_models'] += 1
    fields['branch_cpu_seconds'] = time.process_time() - began
    return fields


def sweep(data, letter, sites, folder, stock, bridge, end, cap, workers, prefix_budget, stop_at_read):
    from cg1426_pool import MeteredFormula
    from fs1795_reader import certify
    from fs1811_repair import CardPaths, prefix
    from fs1813_conflicts import connect_returns, set_phases
    from jl1778_outer import reset_contradiction
    from sp1788_paths import observations
    from wt1694_solver import solver_for

    supplied = prefix(data['packet'])
    _, domain = site_domain(data, letter)
    assert len(sites) == len(set(sites)) and set(sites) <= set(domain)
    proof = reset_contradiction(supplied)
    decisions = folder / 'branches'
    decisions.mkdir(exist_ok=True, parents=True)
    if proof:
        for site in sites:
            started = time.process_time()
            assert reset_contradiction(supplied) == proof
            write(decisions / f'{site:02}.json', dict(site=site, split_letter=letter, status='UNSAT',
                  approach='common reset contradiction', proof=proof,
                  branch_cpu_seconds=time.process_time() - started, peak_rss_bytes=resource.getrusage(
                      resource.RUSAGE_SELF).ru_maxrss, reaped=True))
        write(folder / 'prefix.json', dict(status='RESET_CONTRADICTION', proof=proof, prefix_cpu_seconds=0))
        return

    if stock is not None:
        certify(data['packet'], stock)
    sample = observations(supplied)
    assert len({obs[3] for obs in sample}) == data['packet']['n'], 'Incomplete reset coverage'
    with solver_for('stock') as solver:
        began = time.process_time()
        signal.setitimer(signal.ITIMER_PROF, prefix_budget)
        formula = MeteredFormula(solver)
        paths = CardPaths(formula, data['packet'], data['menus'])
        paths.seed(supplied, sample, data['rule']['max_equal_moves'])
        connect_returns(paths, supplied, sample)
        set_phases(solver, paths.pool, data['proposal'])
        signal.setitimer(signal.ITIMER_PROF, 0)
        assert task_info(os.getpid())[2] == 1, 'Fork requires a single-threaded prefix builder'
        write(folder / 'prefix.json', dict(status='READY', formula=formula.counts(), split_letter=letter,
                                           prefix_cpu_seconds=time.process_time() - began,
                                           peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        queue = [site for site in sites if not (decisions / f'{site:02}.json').exists()]
        active = {}
        found = stop_at_read and any(read(decisions / f'{site:02}.json')['status'] == 'SAT'
                                     for site in sites if site not in queue)
        try:
            while (queue or active) and (not found or active) and awake() < end:
                while queue and not found and len(active) < workers and awake() < end:
                    site = queue.pop(0)
                    raw = folder / f'raw-{site:02}.json'
                    pid = os.fork()
                    if pid == 0:
                        try:
                            signal.signal(signal.SIGTERM, signal.SIG_DFL)
                            signal.signal(signal.SIGPROF, signal.SIG_DFL)
                            signal.setitimer(signal.ITIMER_PROF, cap + 0.7)
                            write(raw, branch(data, supplied, sample, paths, solver, stock,
                                              letter, site, bridge, end, cap))
                            os._exit(0)
                        except BaseException:
                            import traceback
                            traceback.print_exc()
                            os._exit(1)
                    active[pid] = site, raw, None
                for pid, (site, raw, watching) in list(active.items()):
                    complete, raw_status, usage = os.wait4(pid, os.WNOHANG)
                    if not complete:
                        rss, _, threads = task_info(pid)
                        if (rss >= HARD_MEMORY or threads > 1) and not watching:
                            os.kill(pid, signal.SIGKILL)
                            active[pid] = site, raw, 'MEMORY_CAP' if rss >= HARD_MEMORY else 'THREAD_LIMIT'
                        continue
                    del active[pid]
                    exit_code = os.waitstatus_to_exitcode(raw_status)
                    result = read(raw) if exit_code == 0 else None
                    cpu = usage.ru_utime + usage.ru_stime
                    if result is None:
                        status = watching or ('CAPPED' if exit_code == -signal.SIGPROF else 'ERROR')
                        result = dict(site=site, split_letter=letter, status=status, branch_cpu_seconds=cpu)
                    result.update(process_cpu_seconds=cpu, peak_rss_bytes=usage.ru_maxrss, reaped=True,
                                  returncode=exit_code)
                    write(decisions / f'{site:02}.json', result)
                    raw.unlink(missing_ok=True)
                    found |= stop_at_read and result['status'] == 'SAT'
                if active:
                    time.sleep(0.20)
        finally:
            for pid in active:
                os.kill(pid, signal.SIGKILL)
                os.wait4(pid, 0)


def worker(mode, label, folder, end, cap, workers, stop_at_read):
    environment(WORK / 'tmp')
    folder, end, cap, workers = Path(folder), float(end), float(cap), int(workers)
    spec, pins = read(OUT / 'PROTOCOL.json'), read(OUT / 'STAGE0.json')
    data = read(ROOT / verify(pins['inputs'][label])['path'])
    if label == SHUFFLE:
        control = read(ROOT / verify(pins['inputs'][CONTROL])['path'])
        assert data['packet']['ciphertext'] == control['packet']['ciphertext']
        assert not data['packet']['names']
        # The shuffle is reset-keyless independently of the coordinate gauge.
        # Use the control's space-at-zero frame to test exactly its 80 branches.
        data = data | {'menus': control['menus']}
    assets = pins['assets']
    bridge = ROOT / verify(assets['deadline.dylib'])['path']
    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = (ROOT / verify(assets['sh1723_footprint.dylib'])['path']).parent
    guard.check_limit(HARD_MEMORY)
    if mode == 'stock':
        from fs1817_reader import search

        search(data, folder / 'stock.json', end, cap, bridge)
    else:
        sites = read(folder / 'ORDER.json')
        row = read(folder / 'stock.json')
        stock = row['key'] if row is not None and row['status'] == 'LEGAL_KEY' else None
        sweep(data, spec['split_letter'], sites, folder, stock, bridge, end, cap, workers,
              spec['prefix_build_cpu_cap_seconds'], stop_at_read == '1')


if __name__ == '__main__':
    def interrupt(signum, _frame):
        raise InterruptedError(f'Received signal {signum}')

    signal.signal(signal.SIGTERM, interrupt)
    worker(*sys.argv[1:])
