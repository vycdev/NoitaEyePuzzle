"""Release guessed pins and coupled letters using exact supplied puzzle paths."""
from collections import Counter
from time import process_time

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fs1795_reader import certify
from fs1811_bank import root_positions
from fs1811_repair import CardPaths, conflicts, prefix, read_key, reset_groups, selected_key, solve
from fs1813_conflicts import connect_returns, exact_full, set_phases
from ft1578_runtime import awake, write
from jl1778_outer import reset_contradiction
from sp1788_paths import observations, pairs
from wt1694_solver import solver_for


def release_units(groups, alphabet):
    groups = set(groups)
    singles = [(group,) for group in sorted(groups)]
    letters = [(letter, alphabet + letter) for letter in range(alphabet)
               if letter in groups and alphabet + letter in groups]
    return [*singles, *letters]


def short_scores(supplied, proposal, pins, max_equal_moves):
    """Count contradicted short relations that lose a dependency under each unit."""
    n, alphabet = len(proposal['T'][0]), supplied['a']
    scores = dict.fromkeys(release_units(pins, alphabet), 0)
    by_pin = {g: [unit for unit in scores if g in unit] for g in pins}
    traces = root_positions(supplied, proposal['T'])
    by_observation = {(m, t, x): int(traces[m, t][proposal['sites'][x]])
                      for m, t, x, _ in observations(supplied)}

    # Use the same observation order and path window as CardPaths.seed.
    from itertools import combinations
    from jl1778_signal import shared_depth
    from sp1788_paths import HORIZON

    depths = [[shared_depth(a, b) for b in supplied['crib']] for a in supplied['crib']]
    nearby = ((left, right) for left, right in combinations(observations(supplied), 2)
              if left[1] + right[1] - 2 * min(left[1], right[1], depths[left[0]][right[0]]) <= HORIZON)
    seen = set()
    for (x, y, t, u, equal, _, hops), (left, right) in zip(pairs(supplied), nearby, strict=True):
        if len(hops) > 1 and (not equal or len(hops) > max_equal_moves):
            continue
        relation = x, y, t % n, u % n, hops, equal
        if relation in seen:
            continue
        seen.add(relation)
        if (by_observation[left[:3]] == by_observation[right[:3]]) == equal:
            continue
        dependencies = {alphabet + x, alphabet + y, *(row for row, _, _ in hops)}
        units = {unit for group in dependencies & by_pin.keys() for unit in by_pin[group]}
        for unit in units:
            scores[unit] += 1
    return scores


def rank_units(scores):
    return sorted(scores, key=lambda unit: (-scores[unit], len(unit), unit))


def select_release(conflicts, tried, order, limit):
    """Find the fewest units whose union hits every exact conflict."""
    blocked = [frozenset(pins) for pins in tried]
    cores = [frozenset(core) for core in conflicts]
    covers = [frozenset(i for i, core in enumerate(cores) if not core.isdisjoint(unit))
              for unit in order]
    choices = [tuple(j for j, hit in enumerate(covers) if i in hit) for i in range(len(cores))]
    best = None
    visited = set()

    def visit(selected, released, remaining):
        nonlocal best
        if selected in visited or any(old <= released for old in blocked):
            return
        visited.add(selected)
        if not remaining:
            key = len(selected), tuple(sorted(selected))
            if best is None or key < best:
                best = key
            return
        if len(selected) >= min(limit, best[0] if best else limit):
            return
        for index in min((choices[i] for i in sorted(remaining)), key=len):
            visit(selected | {index}, released.union(order[index]), remaining - covers[index])

    visit(frozenset(), frozenset(), frozenset(range(len(cores))))
    return None if best is None else [order[index] for index in best[1]]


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

    scores = short_scores(supplied, proposal, pins_values, rule['max_equal_moves'])
    order = rank_units(scores)
    state['unit_scores'] = [dict(pins=unit, score=scores[unit]) for unit in order]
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
            units = select_release(known_conflicts, tried, order, rule['max_changes'])
            if units is None:
                break
            release = sorted({group for unit in units for group in unit})
            active = set(groups) - set(release)
            attempt = dict(released=release, units=units, active=sorted(active), verdict='RUNNING',
                           accumulated_conflicts=len(known_conflicts))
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
