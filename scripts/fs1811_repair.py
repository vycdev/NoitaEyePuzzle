"""Repair shared move rows using exact single-card relations on supplied text."""
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fm1577_common import decrypt
from fs1795_reader import SiteReader, certify, move
from fs1808_paths import ShortPaths
from ft1578_runtime import awake, read, write
from jl1778_outer import reset_contradiction
from jl1778_signal import shared_depth
from sc1409_replay_sat import TRUE
from sp1788_paths import HORIZON, observations
from wt1694_solver import solver_for


def route_of(supplied, left, right):
    m, t, x, _ = left
    k, u, y, _ = right
    a, b = supplied['crib'][m], supplied['crib'][k]
    common = min(t, u, shared_depth(a, b))
    up = [(a[i], i+1, -1) for i in range(t-1, common-1, -1) if a[i]]
    down = [(b[i], i+1, 1) for i in range(common, u) if b[i]]
    return x, y, t, u, tuple(up + down)


def reset_groups(supplied, sample, sites, rows):
    from fs1811_bank import root_positions

    traces = root_positions(supplied, rows)
    by_glyph = defaultdict(lambda: defaultdict(list))
    by_position = defaultdict(lambda: defaultdict(list))
    for obs in sample:
        m, t, x, glyph = obs
        position = int(traces[m, t][sites[x]])
        by_glyph[glyph][position].append(obs)
        by_position[position][glyph].append(obs)
    return by_glyph, by_position


def conflicts(groups):
    return sum(len(a) * len(b) for group in groups.values()
               for a, b in combinations(group.values(), 2))


class CardPaths(ShortPaths):
    """Share shifted endpoints and the common starts of exact card paths."""

    def __init__(self, formula, packet, menus):
        self.formula = formula
        self.pool = SiteReader(formula, packet, menus)
        self.n = packet['n']
        self.width = self.pool.label_width
        self.site_bits = {}
        self.pivot_bits = {}
        self.walks = {}
        self.constraints = set()

    def site(self, letter, clock):
        key = letter, clock % self.n
        if key not in self.site_bits:
            self.site_bits[key] = self.bits(self.pool.sites[letter], key[1])
        return self.site_bits[key]

    def walk(self, letter, clock, hops):
        if not hops:
            return self.site(letter, clock)
        key = letter, clock % self.n, hops
        if key not in self.walks:
            row, at, direction = hops[-1]
            at %= self.n
            if (row, at) not in self.pivot_bits:
                self.pivot_bits[row, at] = [self.bits(ep.guards, at) for ep in self.pool.rows[row]]
            a, b, c, d = self.pivot_bits[row, at]
            first = self.walk(letter, clock, hops[:-1])
            if direction > 0:
                result = self.swap(self.swap(first, a, b), c, d)
            else:
                result = self.swap(self.swap(first, c, d), a, b)
            self.walks[key] = result
        return self.walks[key]

    def add_pair(self, supplied, left, right, route=None):
        x, y, t, u, hops = route if route is not None else route_of(supplied, left, right)
        equal = left[3] == right[3]
        key = x, y, t % self.n, u % self.n, hops, equal
        if key in self.constraints:
            return False
        self.constraints.add(key)
        # Walk both sides backward to the shared ancestor. The shorter halves
        # can be reused in constraints linking other occurrences of the glyph.
        mid = next((i for i, hop in enumerate(hops) if hop[2] > 0), len(hops))
        reverse = tuple((r, clock, -1) for r, clock, _ in reversed(hops[mid:]))
        match = self.matches(self.walk(x, t, hops[:mid]), self.walk(y, u, reverse))
        self.formula.add(match if equal else -match)
        return True

    def seed(self, supplied, sample, max_equal_moves):
        depths = [[shared_depth(a, b) for b in supplied['crib']] for a in supplied['crib']]
        for left, right in combinations(sample, 2):
            m, t, _, glyph = left
            k, u, _, other = right
            if t + u - 2 * min(t, u, depths[m][k]) > HORIZON:
                continue
            route = route_of(supplied, left, right)
            count = len(route[-1])
            if count <= 1 or (glyph == other and count <= max_equal_moves):
                self.add_pair(supplied, left, right, route)

    def refine(self, supplied, by_glyph, by_position):
        added = 0
        for groups in (*by_glyph.values(), *by_position.values()):
            for left_group, right_group in combinations(groups.values(), 2):
                def ranked_path(left, right):
                    path = route_of(supplied, left, right)
                    return len(path[-1]), left, right, path

                _, left, right, path = min(ranked_path(l, r) for l in left_group for r in right_group)
                added += self.add_pair(supplied, left, right, path)
        if any(len(x) > 1 for x in (*by_glyph.values(), *by_position.values())):
            assert added, 'The current SAT model violates an encoded exact path'
            return added, None
        fixed = {position: next(iter(glyphs)) for position, glyphs in by_position.items()}
        return 0, fixed


def selected_key(pool, model):
    model = set(model)
    model.add(TRUE)

    def selected(row):
        return next(i for i, lit in row.items() if lit in model)

    return dict(sites=[selected(row) for row in pool.sites],
                T=[move(pool.n, [selected(e.guards) for e in row]) for row in pool.rows])


def read_key(packet, key, prefix_override=None):
    from fs1811_bank import root_positions

    if prefix_override is None:
        supplied = prefix(packet)
        traces = root_positions(supplied, key['T'])
        fixed = {int(traces[m, t][key['sites'][x]]): glyph
                 for m, t, x, glyph in observations(supplied)}
    else:
        fixed = prefix_override.copy()
    for site, glyph in packet['names']:
        if site in fixed and fixed[site] != glyph:
            return None
        fixed[site] = glyph
    if len(set(fixed.values())) != len(fixed):
        return None
    unused = iter(sorted(set(range(packet['n'])) - set(fixed.values())))
    q = [fixed[i] if i in fixed else next(unused) for i in range(packet['n'])]
    text = decrypt(packet['ciphertext'], q, key['T'], key['sites'])
    if text is None:
        return None
    if any(x is not None and x != y for crib, body in zip(packet['crib'], text, strict=True)
           for x, y in zip(crib, body, strict=True)):
        return None
    return key | dict(q=q, plaintext=text)


def prefix(packet):
    lengths = [next((i for i, x in enumerate(body) if x is None), len(body)) for body in packet['crib']]
    return dict(a=packet['a'], **{name: [body[:cut] for body, cut in
                zip(packet[name], lengths, strict=True)] for name in ('crib', 'ciphertext')})


def solve(solver, timer, assumptions, end, cpu_end):
    while (left := cpu_end - process_time()) > 0 and awake() < end:
        timer(min(end, awake() + min(12, max(0.01, left))))
        answer = solver.solve_limited(assumptions=assumptions)
        if answer is not None:
            return answer
    return None


def exact_branch(packet, menus, rows, fixed_letters, end, cpu_end, bridge, reset=None):
    """Read the complete deck in a branch with some move rows hard-fixed."""
    fixed = dict(packet['moves'])
    fixed.update((x, rows[x]) for x in fixed_letters if x not in fixed)
    named = dict(packet['names'])
    if reset is not None:
        assert all(reset.get(i, glyph) == glyph for i, glyph in named.items())
        named.update(reset)
    source = packet | {'moves': sorted(fixed.items()), 'names': sorted(named.items())}
    supplied = prefix(packet)
    with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        pool = SiteReader(formula, source, menus)
        pool.extend(list(map(len, supplied['crib'])))
        verdict = solve(solver, timer, [], end, cpu_end)
        key = None
        if verdict is True:
            key = pool.model_key(solver.get_model(), full=False)
            if key is None or any(x is not None and x != y
                                  for crib, body in zip(packet['crib'], key['plaintext'], strict=True)
                                  for x, y in zip(crib, body, strict=True)):
                pool.extend(list(map(len, packet['crib'])))
                verdict = solve(solver, timer, [], end, cpu_end)
                key = pool.model_key(solver.get_model(), full=True) if verdict is True else None
        if key:
            certify(packet, key)
        return key, dict(verdict=verdict, formula=formula.counts(), topology=dict(pool.topology))


def worker(phase, data, output, end, budget, bridge):
    packet, menus, proposal, rule = (data[key] for key in ('packet', 'menus', 'proposal', 'rule'))
    alternative = data.get('alternative') or proposal
    supplied = prefix(packet)
    counts = Counter(x for body in supplied['crib'] for x in body)
    fixed = set(dict(packet['moves']))
    guessed = [x for x in range(packet['a']) if x not in fixed]
    started = process_time()
    stop = started + budget
    rounds = []
    state = {}
    sample = observations(supplied)
    best = None

    def remember(candidate, origin):
        nonlocal best
        groups = reset_groups(supplied, sample, candidate['sites'], candidate['T'])
        count = sum(map(conflicts, groups))
        if best is None or count < best:
            best = count
            state['best_prefix'] = dict(contradictions=count, origin=origin, key=candidate)
        return groups

    def save(status, **fields):
        write(output, dict(status=status, cpu_seconds=round(process_time() - started, 6),
                           rounds=rounds, **state, **fields))

    def step(name, released, **fields):
        rounds.append(dict(phase=name, released=sorted(released),
                           cpu_seconds=round(process_time() - started, 6), **fields))
        save('RUNNING')

    def finish(key):
        save('LEGAL_KEY', key=key, replay=certify(packet, key))

    proof = reset_contradiction(supplied)
    if proof:
        save('PROVED_KEYLESS', proof=proof)
        return

    if alternative:
        rows = alternative['T']
        if all(site in menu for site, menu in zip(alternative['sites'], menus, strict=True)):
            remember(alternative, 'reproposal')
        released = {x for x in guessed if rows[x] != proposal['T'][x]}
        step('reproposal', released)
        if all(site in menu for site, menu in zip(alternative['sites'], menus, strict=True)):
            key = read_key(packet, alternative)
            if key:
                finish(key)
                return
        high = [x for x in guessed if counts[x] >= rule['frequent_emissions']]
        if high and process_time() < stop and awake() < end:
            released.update(set(guessed) - set(high))
            step('frequent-reproposal-start', released, fixed=high)
            key, stats = exact_branch(packet, menus, rows, high, end,
                                      min(stop, process_time() + rule['early_cpu']), bridge)
            step('frequent-reproposal-end', released, **stats)
            if key:
                finish(key)
                return

    if awake() >= end or process_time() >= stop:
        save('SEARCH_CAP')
        return
    with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        paths = CardPaths(formula, packet, menus)
        pool = paths.pool
        paths.seed(supplied, sample, rule['max_equal_moves'])
        assumptions = {}
        if proposal:
            for x in guessed:
                pins = pool.row_pins(x, proposal['T'][x])
                selector = formula.fresh()
                for lit in pins:
                    formula.add(-selector, lit)
                assumptions[selector] = x
            hint = pool.site_pins(alternative['sites'])
            hint += [lit for x in guessed for lit in pool.row_pins(x, alternative['T'][x])]
            solver.set_phases([lit for lit in hint if abs(lit) > 1])
        preferred_drop = sorted(guessed, key=lambda x: (
            alternative is None or proposal['T'][x] == alternative['T'][x], counts[x], x))
        priority = {x: p for p, x in enumerate(preferred_drop)}
        release = set()
        suffix_attempts = 0

        while awake() < end and process_time() < stop:
            state.update(paths=len(paths.constraints), formula=formula.counts())
            active = [guard for guard, x in assumptions.items() if x not in release]
            step('path-solve', release)
            slice_end = min(stop, process_time() + rule['slice_cpu']) if active else stop
            verdict = solve(solver, timer, active, end, slice_end)
            if verdict is None:
                drop = [assumptions[guard] for guard in active]
                if not drop:
                    break
                picked = set(sorted(drop, key=priority.__getitem__)[:rule['on_cap_release']])
                release.update(picked)
                step('cap-release', release, dropped=sorted(picked))
                continue
            if verdict is False:
                core = [assumptions[guard] for guard in (solver.get_core() or [])]
                if not core:
                    if state.get('heuristic_prefix_blocks'):
                        save('SEARCH_EXHAUSTED_AFTER_HEURISTIC_BLOCKS')
                        return
                    save('PROVED_KEYLESS', proof='Exact supplied card-path constraints are unsatisfiable')
                    return
                x = min(core, key=priority.__getitem__)
                release.add(x)
                step('core-release', release, dropped=[x], core=sorted(core))
                continue

            candidate = selected_key(pool, solver.get_model())
            groups = remember(candidate, 'path-repair')
            added, reset = paths.refine(supplied, *groups)
            if added:
                step('path-refine', release, added=added)
                continue

            key = read_key(packet, candidate, reset)
            if key:
                finish(key)
                return

            if suffix_attempts < rule['suffix_attempts']:
                suffix_attempts += 1
                singleton_sites = [[site] for site in candidate['sites']]
                high = [x for x in guessed if counts[x] >= rule['frequent_emissions']]
                loosened = release | (set(guessed) - set(high))
                step('suffix-branch-start', loosened, fixed=high)
                key, stats = exact_branch(packet, singleton_sites, candidate['T'], high, end,
                                          min(stop, process_time() + rule['suffix_cpu']), bridge)
                step('suffix-branch-end', loosened, **stats)
                if key:
                    finish(key)
                    return
            # A failed branch may have capped. Exclude this exact prefix
            # configuration from the heuristic queue, and never turn that
            # exclusion into an unrestricted keylessness claim.
            active_key = pool.site_pins(candidate['sites']) + [
                lit for x in guessed for lit in pool.row_pins(x, candidate['T'][x])]
            formula.add(*(-lit for lit in set(active_key) if lit != TRUE))
            state['heuristic_prefix_blocks'] = state.get('heuristic_prefix_blocks', 0) + 1

    save('AWAKE_LIMIT' if awake() >= end else 'SEARCH_CAP')
