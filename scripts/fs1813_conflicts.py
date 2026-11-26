"""Find contradictory puzzle move pins and test candidate releases."""
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fs1795_reader import SiteReader, certify
from fs1811_repair import (CardPaths, conflicts, prefix, read_key, reset_groups,
                           route_of, selected_key, solve)
from ft1578_runtime import awake, write
from jl1778_outer import reset_contradiction
from pysat.examples.hitman import Hitman
from sc1409_replay_sat import TRUE
from sp1788_paths import observations
from wt1694_solver import solver_for


def connect_returns(paths, supplied, sample):
    """Tie all occurrences of a glyph through shortest card paths, then name the roots."""
    same = defaultdict(list)
    for obs in sample:
        same[obs[3]].append(obs)
    roots = {}
    for glyph, group in same.items():
        parents = list(range(len(group)))

        def component(index):
            while index != parents[index]:
                index = parents[index]
            return index

        edges = []
        for i, j in combinations(range(len(group)), 2):
            route = route_of(supplied, group[i], group[j])
            edges.append((len(route[-1]), i, j, route))
        for _, i, j, route in sorted(edges):
            a, b = component(i), component(j)
            if a != b:
                paths.add_pair(supplied, group[i], group[j], route)
                parents[b] = a
        m, clock, letter, _ = min(group, key=lambda row: (row[1], row))
        back = tuple((x, i + 1, -1) for i, x in reversed(list(enumerate(supplied['crib'][m][:clock]))) if x)
        roots[glyph] = paths.walk(letter, clock, back)

    for position, glyph in paths.pool.packet['names']:
        fixed = paths.pool.constant_endpoint(position).bits
        if glyph in roots:
            paths.formula.add(paths.matches(roots[glyph], fixed))
        roots[glyph] = fixed
    for left, right in combinations(roots.values(), 2):
        paths.formula.add(-paths.matches(left, right))


def set_phases(solver, pool, proposal, reset=None):
    pins = pool.site_pins(proposal['sites'])
    pins.extend(lit for x, row in enumerate(proposal['T']) for lit in pool.row_pins(x, row))
    if reset:
        pins.extend(pool.names.forward[i][glyph] for i, glyph in reset.items())
    solver.set_phases([lit for lit in dict.fromkeys(pins) if abs(lit) > 1])


def exact_full(packet, menus, pins, pins_values, hint, reset, end, stop, bridge):
    """Extend the exact physical reader through every latent suffix, keeping only active pins."""
    moves = dict(packet['moves'])
    active_menus = menus.copy()
    for group in pins:
        kind, letter, value = pins_values[group]
        if kind == 'move':
            moves[letter] = value
        else:
            active_menus[letter] = [value]
    source = packet | {'moves': sorted(moves.items())}
    with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        pool = SiteReader(formula, source, active_menus)
        set_phases(solver, pool, hint, reset)
        pool.extend(list(map(len, packet['crib'])))
        status = solve(solver, timer, [], end, stop)
        key = pool.model_key(solver.get_model(), full=True) if status is True else None
        return status, key, formula.counts()


def hitting_set(conflicts_found, tried):
    """Use the smallest new hitting set of known conflicts, in a fixed solver order."""
    with Hitman(bootstrap_with=conflicts_found, htype='sorted') as manager:
        for rejected in tried:
            manager.block(rejected)
        return manager.get()


def search(data, output, end, budget, bridge):
    started = process_time()
    stop = started + budget
    packet, menus, proposal, rule = (data[k] for k in ('packet', 'menus', 'proposal', 'rule'))
    supplied = prefix(packet)
    sample = observations(supplied)
    counts = Counter(x for body in supplied['crib'] for x in body)
    fixed = set(dict(packet['moves'])) | {0}
    pins_values = {x: ('move', x, proposal['T'][x]) for x in range(packet['a'])
                   if x not in fixed and counts[x] >= rule['frequent_emissions']}
    pins_values.update({packet['a'] + x: ('site', x, site) for x, site in data.get('settled', [])})
    groups = sorted(pins_values)
    rare = sorted(set(range(packet['a'])) - fixed - pins_values.keys())
    queries, cores, candidates = [], [], []
    best = None
    state = {}

    def save(status, **extra):
        write(output, dict(status=status, cpu_seconds=round(process_time() - started, 6),
                           groups=[dict(id=g, kind=pins_values[g][0], letter=pins_values[g][1],
                                        emissions=counts[pins_values[g][1]]) for g in groups],
                           initially_open_rows=rare, queries=queries, conflicts=cores,
                           candidates=candidates, best_prefix=best, **state, **extra))

    def finish(key):
        save('LEGAL_KEY', key=key, replay=certify(packet, key))

    proof = reset_contradiction(supplied)
    if proof:
        save('PROVED_KEYLESS', proof=proof)
        return

    with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        paths = CardPaths(formula, packet, menus)
        paths.seed(supplied, sample, rule['max_equal_moves'])
        connect_returns(paths, supplied, sample)
        pool = paths.pool
        state.update(prefix_formula=formula.counts(), exact_pair_paths=len(paths.constraints))
        selectors = {}
        for group in groups:
            kind, letter, value = pins_values[group]
            terms = pool.row_pins(letter, value) if kind == 'move' else [pool.sites[letter][value]]
            selector = formula.fresh()
            for term in terms:
                formula.add(-selector, term)
            selectors[group] = selector
        inverse = {selector: group for group, selector in selectors.items()}
        set_phases(solver, pool, proposal)
        save('RUNNING')

        def call(active, phase, seconds):
            began = process_time()
            status = solve(solver, timer, [selectors[g] for g in sorted(active)],
                           end, min(stop, began + seconds))
            query = len(queries)
            native_core = sorted(inverse[lit] for lit in (solver.get_core() or [])) if status is False else None
            queries.append(dict(id=query, phase=phase, active=sorted(active), verdict=status,
                                core=native_core, cpu_seconds=round(process_time() - began, 6)))
            save('RUNNING')
            return status, native_core, query

        def shrink(core):
            initial = core.copy()
            deletions = {}
            for group in reversed(initial):
                if group not in core:
                    continue
                status, smaller, query = call(set(core) - {group}, 'deletion', rule['delete_cpu_seconds'])
                if status is False:
                    core = smaller
                else:
                    deletions[group] = query
            full_check = {group: deletions[group] for group in core}
            minimal = all(queries[q]['verdict'] is True for q in full_check.values())
            cores.append(dict(initial=initial, groups=core, deletion_queries=full_check,
                              prefix_minimal=minimal))
            save('RUNNING')
            return core

        def remember(candidate, label):
            nonlocal best
            by_glyph, by_position = reset_groups(supplied, sample, candidate['sites'], candidate['T'])
            error = conflicts(by_glyph) + conflicts(by_position)
            if best is None or error < best['contradictions']:
                best = dict(key=candidate, origin=label, contradictions=error)
            return {position: next(iter(glyphs)) for position, glyphs in by_position.items()}, error

        remember(proposal, 'proposal')
        known_conflicts, tried, pending = [], [], []
        for _ in range(rule['max_candidates']):
            if awake() >= end or process_time() >= stop:
                break
            release = hitting_set(known_conflicts, tried)
            if release is None:
                break
            active = set(groups) - set(release)
            attempt = dict(released=sorted(release), active=sorted(active), verdict='RUNNING')
            candidates.append(attempt)
            save('RUNNING')
            verdict, core, query = call(active, 'hitting-set', rule['candidate_prefix_cpu_seconds'])
            attempt.update(verdict=verdict, prefix_query=query)
            if verdict is False:
                core = shrink(core)
                if not core:
                    save('PROVED_KEYLESS', proof='Exact supplied-prefix contradiction with every guessed pin open')
                    return
                known_conflicts.append(core)
                continue

            hint, reset = proposal, None
            if verdict is True:
                hint = selected_key(pool, solver.get_model())
                reset, error = remember(hint, 'exact-prefix')
                assert error == 0, 'Exact prefix model disagrees with physical card replay'
                key = read_key(packet, hint, reset)
                if key:
                    finish(key)
                    return

            attempted = process_time()
            if verdict is True:
                chosen_rows = {x for body in supplied['crib'] for x in body[:-1]}
                names = dict(packet['names']) | reset
                moves = dict(packet['moves']) | {x: hint['T'][x] for x in chosen_rows}
                suffix_packet = packet | {'names': sorted(names.items()), 'moves': sorted(moves.items())}
                suffix_menus = [[site] if counts[x] else menus[x] for x, site in enumerate(hint['sites'])]
                suffix_start = process_time()
                suffix_verdict, key, stats = exact_full(
                    suffix_packet, suffix_menus, active, pins_values, hint, reset, end,
                    min(stop, suffix_start + rule['fixed_prefix_cpu_seconds']), bridge)
                attempt.update(fixed_prefix_verdict=suffix_verdict, fixed_prefix_formula=stats,
                               fixed_prefix_cpu_seconds=round(process_time() - suffix_start, 6))
                save('RUNNING')
                if key:
                    finish(key)
                    return
            if process_time() >= stop or awake() >= end:
                pending.append((active, hint, reset, attempt))
                break
            status, key, stats = exact_full(packet, menus, active, pins_values, hint, reset, end,
                                            min(stop, attempted + rule['candidate_full_cpu_seconds']), bridge)
            attempt.update(full_verdict=status, full_formula=stats,
                           full_cpu_seconds=round(process_time() - attempted, 6))
            if key:
                finish(key)
                return
            tried.append(release)
            if status is None:
                pending.append((active, hint, reset, attempt))
            if status is False and not active:
                save('PROVED_KEYLESS', proof='Exact full reader with every guessed pin open')
                return
            save('RUNNING')

        if pending and awake() < end and process_time() + 10 < stop:
            active, hint, reset, attempt = pending[0]
            attempt['continued'] = True
            save('RUNNING')
            attempted = process_time()
            status, key, stats = exact_full(packet, menus, active, pins_values, hint, reset, end, stop, bridge)
            attempt.update(continued_verdict=status, continued_formula=stats,
                           continued_cpu_seconds=round(process_time() - attempted, 6))
            if key:
                finish(key)
                return
            if status is False and not active:
                save('PROVED_KEYLESS', proof='Exact full reader with every guessed pin open')
                return

    save('AWAKE_LIMIT' if awake() >= end else 'SEARCH_CAP' if pending or process_time() >= stop
         else 'CANDIDATES_EXHAUSTED')
