"""Read practice decks with one shared site and one shared L1249 move per letter."""
from collections import Counter
from time import process_time

from cg1426_pool import MeteredFormula, ThinPool
from cw1656_worker import timed_solver
from dc1483_lean import CompactTransport, Endpoint
from fm1577_common import decrypt, encrypt
from ft1578_runtime import awake, read, write
from sc1409_replay_sat import FALSE, TRUE, Permutation
from sc1409_sat import Deck
from sd1786_rule import shape
from sp1788_paths import pairs
from sy1785_symbolic import strictly_ordered
from wt1694_solver import solver_for


def corners(row):
    reduced = list(row)
    changed = [i for i, old in enumerate(reduced) if i != old]
    if not changed:
        return 0, 0, 0, 0
    d = changed[-1]
    c = reduced.index(d)
    reduced[c], reduced[d] = reduced[d], reduced[c]
    a, b = (i for i, old in enumerate(reduced) if i != old)
    assert a < b < d and c < d
    return a, b, c, d


def move(n, endpoints):
    a, b, c, d = endpoints
    row = list(range(n))
    row[a], row[b] = row[b], row[a]
    row[c], row[d] = row[d], row[c]
    return row


def separated(sites, n):
    occupied = set(sites)
    return len(occupied) == len(sites) and all((x + 1) % n not in occupied for x in sites)


def certify(packet, key):
    """Check every emission directly and replay the resulting key in reverse."""
    from collections import deque

    n, a = packet["n"], packet["a"]
    sites, q, rows, text = (key[x] for x in ("sites", "q", "T", "plaintext"))
    assert len(sites) == a == len(rows) and all(0 <= x < n for x in sites)
    assert separated(sites, n)
    assert sorted(q) == list(range(n))
    assert all(shape(row, x, n) for x, row in enumerate(rows))
    assert all(q[i] == glyph for i, glyph in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    assert encrypt(text, q, rows, sites) == packet["ciphertext"]
    assert decrypt(packet["ciphertext"], q, rows, sites) == text
    for crib, body, glyphs in zip(packet["crib"], text, packet["ciphertext"], strict=True):
        deck = deque(q)
        for given, x, glyph in zip(crib, body, glyphs, strict=True):
            assert given is None or given == x
            assert deck[sites[x]] == glyph
            deck.rotate(-1)
            deck = deque(deck[old] for old in rows[x])
        for x, glyph in zip(reversed(body), reversed(glyphs), strict=True):
            previous = [None] * n
            for target, old in enumerate(rows[x]):
                previous[(old + 1) % n] = deck[target]
            assert previous[sites[x]] == glyph
            deck = deque(previous)
        assert list(deck) == q
    return dict(messages=len(text), letters=sum(map(len, text)), forward=True, reverse=True)


class SiteReader(CompactTransport):
    """Extend v4w bit-deck transport with global reader-site selectors."""

    route_guards = ThinPool.route_guards

    def __init__(self, formula, packet, menus):
        self.formula, self.packet = formula, packet
        self.n, self.a = packet["n"], packet["a"]
        self.topology = Counter()
        assert len(menus) == self.a and all(len(row) == len(set(row)) for row in menus)
        assert all(0 <= site < self.n for row in menus for site in row)
        self.sites = [self.select(menu) for menu in menus]
        occupancy = [[] for _ in range(self.n)]
        for choices in self.sites:
            for site, lit in choices.items():
                occupancy[site].append(lit)
        for i, here in enumerate(occupancy):
            formula.amo(here + occupancy[(i + 1) % self.n])

        name_domains = [(1 << self.n) - 1] * self.n
        for site, glyph in packet["names"]:
            name_domains[site] &= 1 << glyph
        self.names = Permutation(formula, name_domains)
        self.root = Deck(formula, self.n, self.names)
        fixed = dict(packet["moves"])
        fixed.setdefault(0, list(range(self.n)))
        self.rows = [self.symbolic_row(x, fixed.get(x)) for x in range(self.a)]
        self.decks = {(): self.root}
        self.emissions = {}
        self.paths = [[] for _ in packet["crib"]]
        self.nodes = [() for _ in packet["crib"]]

    def select(self, items):
        items = tuple(items)
        choices = {i: TRUE if len(items) == 1 else self.formula.fresh() for i in items}
        self.formula.exactly_one(list(choices.values()))
        return choices

    def symbolic_row(self, letter, fixed):
        if fixed is not None:
            assert shape(fixed, letter, self.n)
            return [self.constant_endpoint(i) for i in corners(fixed)]
        f = self.formula
        active = f.fresh()
        factors = []
        for _ in range(4):
            guards = self.select(range(self.n))
            f.add(active, guards[0])
            factors.append(Endpoint(guards, f.bits(guards, self.label_width)))
        for left, right in ((0, 1), (2, 3), (1, 3)):
            strictly_ordered(f, factors[left], factors[right], active)
        return factors

    def observe(self, source, glyph, known):
        f = self.formula
        # A fixed reader at the reset can rule a letter out before bit routing.
        values = source.positions_for(glyph) if source.permutation is not None else None
        letters = [known] if known is not None else [
            x for x, sites in enumerate(self.sites) if values is None or sites.keys() & values.keys()
        ]
        choices = self.select(letters)
        for x, letter in choices.items():
            for s, site in self.sites[x].items():
                if values is not None:
                    f.add(-letter, -site, values.get(s, FALSE))
                else:
                    for index, bit in enumerate(source.bits(s)):
                        f.add(-letter, -site, bit if glyph & (1 << index) else -bit)
        return choices

    def select_rows(self, choices):
        if len(choices) == 1:
            return self.rows[next(iter(choices))]
        f = self.formula
        factors = []
        for index in range(4):
            endpoints = [self.rows[x][index] for x in choices]
            bits = []
            for column in zip(*(e.bits for e in endpoints), strict=True):
                if len(set(column)) == 1:
                    bits.append(column[0])
                else:
                    bit = f.fresh()
                    for selected, value in zip(choices.values(), column, strict=True):
                        f.equality(selected, bit, value)
                    bits.append(bit)
            sites = sorted(set().union(*(e.guards for e in endpoints)))
            factors.append(Endpoint(dict(self.route_guards(bits, sites, TRUE, len(bits) - 1)), bits))
        return factors

    def advance(self, source, choices):
        f = self.formula
        if not choices:
            return source  # The empty emission already contradicted the formula.
        factors = self.select_rows(choices)
        if all(len(e.guards) == 1 for e in factors):
            pivots = [next(iter(e.guards)) for e in factors]
            self.topology["constant_transports"] += 1
            return source.permuted([(old + 1) % self.n for old in move(self.n, pivots)])
        slots = [[f.fresh() for _ in range(self.label_width)] for _ in range(self.n)]
        self.transfer(self.rotated(source), slots, factors)
        self.topology["symbolic_transports"] += 1
        return Deck(f, self.n, bits=slots)

    def extend(self, limits):
        for m, (crib, cipher, limit) in enumerate(zip(self.packet["crib"], self.packet["ciphertext"],
                                                       limits, strict=True)):
            node = self.nodes[m]
            for i in range(len(self.paths[m]), limit):
                source = self.decks[node]
                known, glyph = crib[i], cipher[i]
                edge = node + ((known, glyph),)
                if edge not in self.emissions:
                    self.emissions[edge] = self.observe(source, glyph, known)
                choices = self.emissions[edge]
                self.paths[m].append(choices)
                if i + 1 < len(crib) and edge not in self.decks:
                    # Independent of when suffix extension is requested.
                    # The candidate next read may differ in another message
                    # sharing this edge, so keep target wires general.
                    self.decks[edge] = self.advance(source, choices)
                node = edge
            self.nodes[m] = node
        self.topology["emissions"] = len(self.emissions)

    def link_short_paths(self, limits):
        """Connect observation pairs separated by zero or one nonidentity row."""
        f, n = self.formula, self.n
        prefix = {key: [line[:cut] for line, cut in zip(self.packet[key], limits, strict=True)]
                  for key in ("crib", "ciphertext")}
        arcs, seen = {}, set()
        coordinates = [self.constant_endpoint(i).bits for i in range(n)]
        for x, y, t, u, equal, _, hops in pairs(prefix):
            if len(hops) > 1:
                continue
            for a, left in self.sites[x].items():
                for b, right in self.sites[y].items():
                    if x == y and a != b:
                        continue
                    start, end = (a + t) % n, (b + u) % n
                    guards = tuple(sorted({left, right} - {TRUE}))
                    if not hops:
                        if equal != (start == end):
                            f.add(*(-lit for lit in guards))
                        continue
                    row, clock, direction = hops[0]
                    first, last = (start - clock) % n, (end - clock) % n
                    src, dst = (first, last) if direction == 1 else (last, first)
                    edge = guards, row, src, dst, equal
                    if edge in seen:
                        continue
                    seen.add(edge)
                    if row not in arcs:
                        e = self.rows[row]
                        arcs[row] = self.swap(self.swap(coordinates, e[0], e[1]), e[2], e[3])
                    branch = tuple(-lit for lit in guards)
                    match = tuple(bit if src & (1 << i) else -bit
                                  for i, bit in enumerate(arcs[row][dst]))
                    if equal:
                        for bit in match:
                            f.add(*branch, bit)
                    else:
                        f.add(*branch, *(-bit for bit in match))
        self.topology["one_move_links"] = len(seen)

    def site_pins(self, sites):
        return [choices.get(site, FALSE) for choices, site in zip(self.sites, sites, strict=True)]

    def reset_pins(self, reset):
        return [choices.get(glyph, FALSE) for choices, glyph in zip(self.names.forward, reset, strict=True)]

    def row_pins(self, x, row):
        return [ep.guards.get(site, FALSE) for ep, site in zip(self.rows[x], corners(row), strict=True)]

    def text_pins(self, text):
        return [choices.get(x, FALSE) for path, body in zip(self.paths, text, strict=True)
                for choices, x in zip(path, body[:len(path)], strict=True)]

    def model_key(self, literals, *, full):
        selected = set(literals)
        selected.add(TRUE)

        def pick(choices):
            return next(index for index, lit in choices.items() if lit in selected)

        key = dict(sites=list(map(pick, self.sites)), q=list(map(pick, self.names.forward)),
                   T=[move(self.n, [pick(ep.guards) for ep in row]) for row in self.rows])
        if full:
            key["plaintext"] = [[pick(choices) for choices in path] for path in self.paths]
        else:
            key["plaintext"] = decrypt(self.packet["ciphertext"], key["q"], key["T"], key["sites"])
            if key["plaintext"] is None:
                return None
        return key


def model_assumptions(pool, key):
    return (pool.site_pins(key["sites"]) + pool.reset_pins(key["q"])
            + [lit for x, row in enumerate(key["T"]) for lit in pool.row_pins(x, row)]
            + pool.text_pins(key["plaintext"]))


def search(packet, menus, proposal, output, end, budget, bridge):
    from pysat.examples.hitman import Hitman

    started = process_time()
    stop = started + budget
    full_lengths = list(map(len, packet["crib"]))
    crib_lengths = [next((i for i, x in enumerate(body) if x is None), len(body)) for body in packet["crib"]]
    trials = Counter()
    with solver_for("stock") as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        pool = SiteReader(formula, packet, menus)

        def save(status, **extra):
            write(output, dict(status=status, cpu_seconds=process_time() - started,
                               topology=dict(pool.topology), stats=solver.accum_stats(),
                               formula=formula.counts(), trials=dict(trials), **extra))

        def verdict(pins, until):
            while (cpu_left := until - process_time()) > 0 and awake() < end:
                timer(min(end, awake() + max(0.01, min(20.0, cpu_left))))
                trials["sat_calls"] += 1
                result = solver.solve_limited(assumptions=pins)
                trials[str(result)] += 1
                if result is not None:
                    return result
            return None

        def candidate(full):
            key = pool.model_key(solver.get_model(), full=full)
            if key is None:
                return False
            if any(given is not None and given != x
                   for crib, body in zip(packet["crib"], key["plaintext"], strict=True)
                   for given, x in zip(crib, body, strict=True)):
                return False
            replay = certify(packet, key)
            save("LEGAL_KEY", key=key, replay=replay)
            return True

        def phases(rows, guess):
            hints = pool.site_pins(guess["sites"]) + pool.reset_pins(guess["q"]) + rows
            preferred = {abs(lit): lit for lit in hints if abs(lit) > 1}
            solver.set_phases(list(preferred.values()))

        save("BUILDING_PREFIX")
        pool.extend(crib_lengths)
        pool.link_short_paths(crib_lengths)
        guards = {}
        if proposal:
            guess = proposal
            for x, row in enumerate(guess["T"]):
                literals = [lit for lit in pool.row_pins(x, row) if lit != TRUE]
                if literals and FALSE not in literals:
                    guard = formula.fresh()
                    for lit in literals:
                        formula.add(-guard, lit)
                    guards[guard] = x, literals
            phases([lit for _, literals in guards.values() for lit in literals], guess)
        save("PREFIX_READY")
        full = full_lengths == crib_lengths
        free = set()
        # Fixed-budget v4w-style repair starts with proposal rows, releases a
        # minimum hitting set of failed row assumptions, then drops all pins.
        with Hitman(solver="m22") as repair:
            for _ in range(32 if guards else 0):
                if process_time() >= started + 0.62 * budget or awake() >= end:
                    break
                active = [lit for lit in guards if lit not in free]
                save("REPAIR", rows_released=len(free), full=full)
                result = verdict(active, min(stop, started + 0.62 * budget, process_time() + 34))
                if result is True:
                    if candidate(full):
                        return
                    trials["prefix_sat_suffix_fail"] += 1
                    pool.extend(full_lengths)
                    full = True
                    continue
                if result is None:
                    break
                core = solver.get_core()
                if not core:
                    save("PROVED_KEYLESS", full=full)
                    return
                repair.hit(core)
                free = set(repair.get())

        if not full:
            save("BUILDING_SUFFIX")
            pool.extend(full_lengths)
        save("UNRESTRICTED")
        if process_time() < stop and awake() < end:
            result = verdict([], stop)
            if result is True and candidate(True):
                return
            if result is False:
                save("PROVED_KEYLESS", full=True)
                return
        save("AWAKE_LIMIT" if awake() >= end else "SEARCH_CAP")


def worker(phase, source, output, *args):
    source = read(source)
    if phase == "soundness":
        from fs1795_checks import soundness

        soundness(source, output)
        return
    end, budget, bridge = args
    search(source["packet"], source["menus"], source.get("proposal"), output,
           float(end), float(budget), bridge)
