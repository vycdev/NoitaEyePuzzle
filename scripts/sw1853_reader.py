"""Read practice decks with free letter sites and all moves of support at most four."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from time import process_time
from types import SimpleNamespace

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fm1577_common import decrypt, encrypt
from fs1808_paths import ShortPaths, conjunction
from fs1811_repair import prefix, route_of, solve
from ft1578_runtime import awake, write
from jl1778_outer import reset_contradiction
from sc1409_replay_sat import TRUE, FALSE, Permutation
from sc1409_sat import FixedValues
from sp1788_paths import observations, pairs
from sy1785_symbolic import strictly_ordered
from wt1694_solver import solver_for

# Each shape is the destination-to-source permutation on sorted moved sites.
SHAPES = tuple(shape for size in (0, 2, 3, 4) for shape in permutations(range(size))
               if all(i != old for i, old in enumerate(shape)))
START_HOPS = 10
EXTEND_COUNT = 64
HINT_CPU_SECONDS = 24
SNAPSHOT_CPU_SECONDS = 60


def move_shape(row):
    support = tuple(i for i, previous in enumerate(row) if i != previous)
    shape = tuple(support.index(row[i]) for i in support)
    assert shape in SHAPES
    return support, shape


def certify(packet, key):
    """Verify every read and reverse each physical deck update at the reset."""
    from collections import deque

    n, a = packet['n'], packet['a']
    sites, reset, rows, text = (key[x] for x in ('sites', 'q', 'T', 'plaintext'))
    assert len(sites) == len(set(sites)) == a == len(rows) and all(0 <= s < n for s in sites)
    assert not any((s + 1) % n in sites for s in sites)
    assert sorted(reset) == list(range(n)) and rows[0] == list(range(n))
    assert all(sorted(row) == list(range(n)) and sum(i != old for i, old in enumerate(row)) <= 4 for row in rows)
    assert all(reset[i] == glyph for i, glyph in packet['names'])
    assert all(rows[x] == row for x, row in packet['moves'])
    assert encrypt(text, reset, rows, sites) == packet['ciphertext']
    assert decrypt(packet['ciphertext'], reset, rows, sites) == text
    for crib, body, cipher in zip(packet['crib'], text, packet['ciphertext'], strict=True):
        deck = deque(reset)
        for known, x, glyph in zip(crib, body, cipher, strict=True):
            assert known is None or known == x
            assert deck[sites[x]] == glyph
            deck.rotate(-1)
            deck = deque(deck[i] for i in rows[x])
        for x, glyph in zip(reversed(body), reversed(cipher), strict=True):
            previous = [None] * n
            for dst, old in enumerate(rows[x]):
                previous[(old + 1) % n] = deck[dst]
            assert previous[sites[x]] == glyph
            deck = deque(previous)
        assert list(deck) == reset
    return dict(messages=len(text), letters=sum(map(len, text)), forward=True, reverse=True)


class Move:
    def __init__(self, pool, fixed):
        f = pool.formula
        self.fixed = fixed
        if fixed is not None:
            assert sorted(fixed) == list(range(pool.n))
            move_shape(fixed)
            self.shapes, self.support = {}, []
            return
        self.shapes = pool.select(SHAPES)
        self.support = [pool.select(range(pool.n)) for _ in range(4)]
        active = [f.fresh() for _ in self.support]
        for k, (marker, endpoints) in enumerate(zip(active, self.support, strict=True)):
            for shape, flag in self.shapes.items():
                f.add(-flag, marker if k < len(shape) else -marker)
            f.add(marker, endpoints[0])
        for k in range(1, 4):
            strictly_ordered(f, SimpleNamespace(guards=self.support[k - 1]),
                             SimpleNamespace(guards=self.support[k]), active[k])
        self.active = active
        self.routed = dict(forward=self.route_selectors(pool, True), inverse=self.route_selectors(pool, False))

    def route_selectors(self, pool, forward):
        f = pool.formula
        groups = [defaultdict(list) for _ in self.support]
        for shape, guard in self.shapes.items():
            for i in range(len(shape)):
                target = shape.index(i) if forward else shape[i]
                groups[i][target].append(guard)
        return [{index: -conjunction(f, [-lit for lit in guards]) for index, guards in group.items()}
                for group in groups]

    def chosen(self, pick, n):
        if self.fixed is not None:
            return self.fixed, []
        shape = pick(self.shapes)
        sites = tuple(pick(choices) for choices in self.support[:len(shape)])
        row = list(range(n))
        for dst, src in enumerate(shape):
            row[sites[dst]] = sites[src]
        return row, [self.shapes[shape], *(choices[i] for choices, i in zip(self.support, sites))]

    def route(self, pool, before, clock, direction):
        f = pool.formula
        pivots, exits, active = pool.endpoints(self, clock, direction)
        hits = [conjunction(f, (enabled, pool.matches(before, pivot)))
                for enabled, pivot in zip(active, pivots, strict=True)]
        after = [f.fresh() for _ in before]
        for offset, bit in enumerate(after):
            for hit, target in zip(hits, exits, strict=True):
                f.equality(hit, bit, target[offset])
            f.add(*hits, -bit, before[offset])
            f.add(*hits, bit, -before[offset])
        return after


class Paths(ShortPaths):
    """Exact site, move and reset variables with cached rotating card paths."""

    def __init__(self, formula, packet, menus):
        self.formula, self.packet = formula, packet
        self.n = packet['n']
        self.width = (self.n - 1).bit_length()
        assert len(menus) == packet['a']
        self.sites = [self.select(choices) for choices in menus]
        occupancy = [[] for _ in range(self.n)]
        for choices in self.sites:
            for site, guard in choices.items():
                occupancy[site].append(guard)
        for slot, guards in enumerate(occupancy):
            formula.amo(guards + occupancy[(slot + 1) % self.n])
        fixed = dict(packet['moves'])
        identity = list(range(self.n))
        assert fixed.setdefault(0, identity) == identity
        self.moves = [Move(self, fixed.get(x)) for x in range(packet['a'])]
        domains = [(1 << self.n) - 1] * self.n
        for site, glyph in packet['names']:
            domains[site] &= 1 << glyph
        self.names = Permutation(formula, domains)
        self.site_bits, self.walks, self.pivots = {}, {}, {}
        self.added = set()
        self.counters = Counter()

    def select(self, items):
        assert len(items) == len(set(items)) and items
        guards = {item: TRUE if len(items) == 1 else self.formula.fresh() for item in items}
        self.formula.exactly_one(list(guards.values()))
        return guards

    def endpoints(self, move, clock, direction):
        clock %= self.n
        key = move, clock, direction
        if key not in self.pivots:
            if move.fixed is not None:
                sites, shape = move_shape(move.fixed)
                target = [shape.index(i) for i in range(len(shape))] if direction > 0 else shape
                bits = [self.bits({site: TRUE}, clock) for site in sites]
                result = bits, [bits[j] for j in target], [TRUE] * len(sites)
            else:
                bits = [self.bits(choices, clock) for choices in move.support]
                exits = [[self.formula.fresh() for _ in range(self.width)] for _ in bits]
                routes = move.routed['forward' if direction > 0 else 'inverse']
                for target, choices in zip(exits, routes, strict=True):
                    for index, guard in choices.items():
                        for left, right in zip(target, bits[index], strict=True):
                            self.formula.equality(guard, left, right)
                result = bits, exits, move.active
            self.pivots[key] = result
        return self.pivots[key]

    def site(self, letter, clock):
        key = letter, clock % self.n
        if key not in self.site_bits:
            self.site_bits[key] = self.bits(self.sites[letter], key[1])
        return self.site_bits[key]

    def walk(self, letter, clock, hops):
        clock %= self.n
        if not hops:
            return self.site(letter, clock)
        key = letter, clock, hops
        if key not in self.walks:
            row, at, direction = hops[-1]
            self.walks[key] = self.moves[row].route(self, self.walk(letter, clock, hops[:-1]), at, direction)
        return self.walks[key]

    def relation(self, route, equal):
        x, y, t, u, hops = route
        tag = x, y, t % self.n, None if u is None else u % self.n, hops, equal
        if tag not in self.added:
            expected = self.names.bits(True, y) if u is None else self.site(y, u)
            match = self.matches(self.walk(x, t, hops), expected)
            self.formula.add(match if equal else -match)
            self.added.add(tag)
            self.counters['root' if u is None else 'pair'] += 1
            return True
        return False

    def key(self, model):
        selected = {TRUE, *model}

        def pick(choices):
            return next(choice for choice, guard in choices.items() if guard in selected)

        sites = [pick(choices) for choices in self.sites]
        reset = [pick(choices) for choices in self.names.forward]
        rows, literals = zip(*(move.chosen(pick, self.n) for move in self.moves), strict=True)
        signature = [*(choices[s] for choices, s in zip(self.sites, sites, strict=True)),
                     *(choices[g] for choices, g in zip(self.names.forward, reset, strict=True)),
                     *(lit for group in literals for lit in group)]
        return dict(sites=sites, q=reset, T=list(rows)), signature

    def witness_pins(self, key):
        """Map a physical key to its unique semantic variable choices."""
        pins = [choices[s] for choices, s in zip(self.sites, key['sites'], strict=True)]
        pins.extend(choices[g] for choices, g in zip(self.names.forward, key['q'], strict=True))
        for move, row in zip(self.moves, key['T'], strict=True):
            if move.fixed is not None:
                assert row == move.fixed
                continue
            support, shape = move_shape(row)
            pins.append(move.shapes[shape])
            pins.extend(choices[p] for choices, p in zip(move.support, support))
        return [lit for lit in pins if lit != TRUE]

    def settled(self, fixed):
        sites = sum(any(fixed(guard) > 0 for guard in choices.values()) for choices in self.sites)
        rows = 0
        for move in self.moves:
            if move.fixed is not None:
                rows += 1
                continue
            chosen = next((shape for shape, guard in move.shapes.items() if fixed(guard) > 0), None)
            if chosen is not None and all(any(fixed(guard) > 0 for guard in choices.values())
                                          for choices in move.support[:len(chosen)]):
                rows += 1
        return dict(sites=sites, rows=rows)


def requirements(supplied):
    """Join each glyph cohort by a shortest path tree and attach one reset path."""
    cohorts = defaultdict(list)
    for obs in observations(supplied):
        cohorts[obs[3]].append(obs)
    result = []
    for glyph, group in sorted(cohorts.items()):
        parent = list(range(len(group)))

        def root(index):
            while index != parent[index]:
                index = parent[index]
            return index

        edges = []
        for i, j in combinations(range(len(group)), 2):
            route = route_of(supplied, group[i], group[j])
            edges.append((len(route[-1]), i, j, route))
        for cost, i, j, route in sorted(edges):
            left, right = root(i), root(j)
            if left != right:
                result.append((cost, route, group[i][:2], group[j][:2], glyph))
                parent[right] = left
        m, clock, letter, _ = min(group, key=lambda entry: (entry[1], entry))
        hops = tuple((word, i + 1, -1) for i, word in reversed(list(enumerate(supplied['crib'][m][:clock])))
                     if word)
        result.append((len(hops), (letter, glyph, clock, None, hops), (m, clock), None, glyph))
    return sorted(result, key=lambda entry: entry[0])


def seed(paths, supplied, required, require_time=lambda: None):
    for index, (x, y, t, u, equal, _, hops) in enumerate(pairs(supplied)):
        if index % 1024 == 0:
            require_time()
        if len(hops) <= 1 or equal and len(hops) <= 3:
            paths.relation((x, y, t, u, hops), equal)
    for cost, route, *_ in required:
        if cost > START_HOPS:
            break
        paths.relation(route, True)


def discrepancies(paths, supplied, key, required):
    """Refine with only exact paths violated by this proposed physical key."""
    traces = encrypt(supplied['crib'], key['q'], key['T'], key['sites'])
    if traces == supplied['ciphertext']:
        return 0
    added = 0
    for _, route, left, right, glyph in required:
        m, pos = left
        expected = glyph if right is None else traces[right[0]][right[1]]
        if traces[m][pos] != expected:
            assert paths.relation(route, True), 'Encoded exact path violated by semantic model'
            added += 1
            if added == EXTEND_COUNT:
                break
    assert added, 'The exact requirements must cover every prefix observation'
    return added


def complete(packet, key):
    text = decrypt(packet['ciphertext'], key['q'], key['T'], key['sites'])
    if text is None:
        return None
    if any(given is not None and given != found
           for crib, body in zip(packet['crib'], text, strict=True)
           for given, found in zip(crib, body, strict=True)):
        return None
    return key | dict(plaintext=text)


def search(packet, output, end, budget, bridge):
    from jl1778_outer import fit

    started = process_time()
    stop = started + budget
    supplied = prefix(packet)
    counts = Counter(x for body in supplied['crib'] for x in body)
    anchor = min(counts, key=lambda x: (-counts[x], x))
    menus = [[0] if x == anchor else list(range(packet['n'])) for x in range(packet['a'])]
    assert not packet['names'] and all(row == list(range(packet['n'])) for _, row in packet['moves']), (
        'Rotation gauge requires rotation-invariant clues')
    progress = dict(guesses=[], rounds=[], anchor=anchor, candidates=0, suffix_rejections=0,
                    known_letters=counts.total())

    def save(status, **extra):
        write(output, dict(status=status, cpu_seconds=round(process_time() - started, 6), **progress, **extra))

    def require_time():
        if process_time() >= stop or awake() >= end:
            raise TimeoutError

    if proof := reset_contradiction(supplied):
        save('PROVED_KEYLESS', proof=proof, settled=None)
        return

    save('BUILDING')
    try:
        layout_fit = fit(supplied)
        assert layout_fit['anchor'] == anchor
        progress['guesses'] = layout_fit['candidates']
        require_time()
        with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
            formula = MeteredFormula(solver)
            paths = Paths(formula, packet, menus)
            required = requirements(supplied)
            progress['required_paths'] = len(required)
            seed(paths, supplied, required, require_time)
            fixed = FixedValues(solver)

            def snapshot():
                progress.update(stats=solver.accum_stats(), formula=formula.counts(), paths=dict(paths.counters),
                                settled=paths.settled(fixed))

            def hunt(label, assumptions, until):
                round_ = dict(label=label, pinned_sites=sum(abs(lit) > 1 for lit in assumptions),
                              calls=0, models=0, refinements=0, verdict='CAP')
                progress['rounds'].append(round_)
                began = process_time()
                while process_time() < until and awake() < end:
                    round_['calls'] += 1
                    status = solve(solver, timer, assumptions, end, min(until, process_time() + SNAPSHOT_CPU_SECONDS))
                    if status is None:
                        snapshot()
                        save('SEARCHING')
                        continue
                    if status is False:
                        round_['verdict'] = 'UNSAT'
                        round_['core_sites'] = len(solver.get_core() or [])
                        break
                    key, signature = paths.key(solver.get_model())
                    progress['candidates'] += 1
                    round_['models'] += 1
                    added = discrepancies(paths, supplied, key, required)
                    if added:
                        round_['refinements'] += added
                        continue
                    if found := complete(packet, key):
                        round_.update(verdict='LEGAL_KEY', cpu_seconds=round(process_time() - began, 6))
                        snapshot()
                        save('LEGAL_KEY', key=found, replay=certify(packet, found))
                        return 'LEGAL_KEY'
                    # This complete site/row/reset tuple cannot read the latent suffix.
                    progress['suffix_rejections'] += 1
                    formula.add(*(-lit for lit in signature))
                snapshot()
                round_['cpu_seconds'] = round(process_time() - began, 6)
                save('SEARCHING')
                return round_['verdict']

            snapshot()
            save('SEARCHING')
            for guess in progress['guesses']:
                pins = [choices[s] for choices, s in zip(paths.sites, guess['sites'], strict=True)
                        if choices[s] != TRUE]
                solver.set_phases(pins)
                if hunt(f'proposed-layout-{guess["rank"]}', pins, min(stop, process_time() + HINT_CPU_SECONDS)) == 'LEGAL_KEY':
                    return
            result = hunt('unrestricted', [], stop)
            if result == 'LEGAL_KEY':
                return
            if result == 'UNSAT':
                save('PROVED_KEYLESS', proof='Unrestricted exact card-path search exhausted')
                return
    except TimeoutError:
        pass
    save('AWAKE_LIMIT' if awake() >= end else 'CPU_CAP')
