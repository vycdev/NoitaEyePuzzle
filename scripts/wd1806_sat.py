"""Exact reset-first SAT using ordered sparse transfers and clean-path clauses."""

from collections import Counter
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


def clean_requirements(packet, horizon=24):
    """Necessary support clauses from sighted glyphs along a clean trajectory."""
    n, sites = packet["n"], packet["sites"]
    hard = set()
    roots = []
    for text, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        literals = [(sites[x] + t) % n for t, x in enumerate(text)]

        def segment(phase, start, end):
            return frozenset((text[t], (phase - t - 1) % n)
                             for t in range(start, end) if text[t])

        for end, (right, glyph) in enumerate(zip(literals, cipher, strict=True)):
            if end <= horizon:
                roots.append((right, glyph, segment(right, 0, end)))
            for start in range(max(0, end - horizon), end):
                left, other = literals[start], cipher[start]
                if left != right and other != glyph:
                    continue
                first = segment(left, start, end)
                if left != right:
                    hard.add((first, frozenset()))
                    hard.add((segment(right, start, end), frozenset()))
                elif glyph != other:
                    hard.add((first, frozenset()))
                else:
                    # A single possible event on the clean trajectory cannot
                    # leave and return unless that event occurs twice.
                    visits = Counter((text[t], (left - t - 1) % n)
                                     for t in range(start, end) if text[t])
                    for cell, count in visits.items():
                        if count == 1:
                            hard.add((first - {cell}, frozenset((cell,))))
    return sorted((tuple(sorted(yes)), tuple(sorted(no))) for yes, no in hard), sorted(
        (site, glyph, tuple(sorted(cells))) for site, glyph, cells in set(roots))


class DeckSAT:
    def __init__(self, packet, width, reset=None):
        self.packet = packet
        self.n = packet["n"]
        self.width = width
        self.bits = (self.n - 1).bit_length()
        self.sat = Solver(name="cadical195")
        self.ids = IDPool()
        self.false = self.ids.id()
        self.sat.add_clause([-self.false])
        self.nodes = {(): self.board(reset)}
        self.reads = set()
        self.rows = {}
        self.fixed = dict(packet["moves"])
        self.used = sorted({x for text in packet["crib"] for x in text[:-1]} - self.fixed.keys())
        self.supports = {}
        self.clauses = 1
        for x in self.used:
            self.make_row(x)
        for slot, glyph in packet["names"]:
            self.assign(self.nodes[()][slot], glyph)

        # One common permutation of the deck names at reset.
        if reset is None:
            root = self.nodes[()]
            self.names = []
            for cell in root:
                choices = self.fresh(self.n)
                self.one(choices)
                for glyph, lit in enumerate(choices):
                    self.assign(cell, glyph, [-lit])
                self.names.append(choices)
            for column in zip(*self.names, strict=True):
                self.one(list(column))
        else:
            self.names = None
        hard, roots = clean_requirements(packet)
        for yes, no in hard:
            self.add([self.support(x, pos) for x, pos in yes]
                     + [-self.support(x, pos) for x, pos in no])
        for site, glyph, touches in roots:
            self.assign(self.nodes[()][site], glyph, [self.support(x, pos) for x, pos in touches])
        self.root_clauses = len(hard) + len(roots)

    def fresh(self, count):
        return [self.ids.id() for _ in range(count)]

    def board(self, deck=None):
        if deck is None:
            return [self.fresh(self.bits) for _ in range(self.n)]
        return [[-self.false if glyph & (1 << i) else self.false for i in range(self.bits)]
                for glyph in deck]

    def add(self, clause):
        compact = list(dict.fromkeys(lit for lit in clause if lit != self.false))
        if -self.false not in compact:
            self.sat.add_clause(compact)
            self.clauses += 1

    def one(self, choices):
        self.add(choices)
        encoded = CardEnc.atmost(choices, 1, vpool=self.ids, encoding=EncType.seqcounter)
        self.sat.append_formula(encoded)
        self.clauses += len(encoded.clauses)

    def assign(self, bits, glyph, guard=()):
        for i, bit in enumerate(bits):
            self.add([*guard, bit if glyph & (1 << i) else -bit])

    def equate(self, left, right, guard):
        for a, b in zip(left, right, strict=True):
            if a != b:
                self.add([*guard, -a, b])
                self.add([*guard, a, -b])

    def make_row(self, x):
        # Each factor chooses an increasing moved site or the inactive
        # sentinel. A shared permutation maps its source buffer to its target.
        select = [self.fresh(self.n + 1) for _ in range(self.width)]
        routes = [self.fresh(self.width) for _ in range(self.width)]
        support = self.fresh(self.n)
        prev = None
        for j, choices in enumerate(select):
            self.one(choices)
            self.one(routes[j])
            self.add([-choices[-1], routes[j][j]])
            self.add([-routes[j][j], choices[-1]])
            for i, lit in enumerate(choices[:-1]):
                self.add([-lit, support[i]])
                if prev:
                    self.add([-lit, *prev[:i]])
            prev = choices
        for col in zip(*routes, strict=True):
            self.one(list(col))
        for i, lit in enumerate(support):
            self.add([-lit, *(choices[i] for choices in select)])
        self.rows[x] = (select, routes)
        self.supports[x] = support

    def support(self, x, site):
        if x in self.fixed:
            return self.false if self.fixed[x][site] == site else -self.false
        return self.supports[x][site]

    def transition(self, node, x):
        before = self.nodes[node]
        rotated = before[1:] + before[:1]
        child = (*node, x)
        if child in self.nodes:
            return child
        if x in self.fixed:
            self.nodes[child] = [rotated[i] for i in self.fixed[x]]
            return child
        after = self.board()
        self.nodes[child] = after
        select, routes = self.rows[x]
        support = self.supports[x]
        inp = [self.fresh(self.bits) for _ in select]
        out = [self.fresh(self.bits) for _ in select]
        for j, choices in enumerate(select):
            for i, selected in enumerate(choices[:-1]):
                self.equate(rotated[i], inp[j], [-selected])
                self.equate(after[i], out[j], [-selected])
            for k, route in enumerate(routes[j]):
                if k != j:
                    self.equate(out[j], inp[k], [-route])
        for i, active in enumerate(support):
            self.equate(rotated[i], after[i], [active])
        return child

    def extend(self, depth):
        sites = self.packet["sites"]
        for text, cipher in zip(self.packet["crib"], self.packet["ciphertext"], strict=True):
            node = ()
            for t, (x, g) in enumerate(zip(text[:depth], cipher, strict=False)):
                if (node, x, g) not in self.reads:
                    self.assign(self.nodes[node][sites[x]], g)
                    self.reads.add((node, x, g))
                if t + 1 < min(len(text), depth):
                    node = self.transition(node, x)

    def extract(self):
        yes = set(lit for lit in self.sat.get_model() if lit > 0)
        selected = lambda lit: (lit > 0) == (abs(lit) in yes)
        q = [sum(1 << i for i, bit in enumerate(cell) if selected(bit)) for cell in self.nodes[()]]
        table = [self.fixed.get(x, list(range(self.n))).copy() for x in range(self.packet["a"])]
        for x, (select, routes) in self.rows.items():
            sites = [next(i for i, lit in enumerate(choices) if selected(lit)) for choices in select]
            for j, options in enumerate(routes):
                if sites[j] < self.n:
                    k = next(k for k, lit in enumerate(options) if selected(lit))
                    table[x][sites[j]] = sites[k]
        return dict(q=q, T=table, plaintext=self.packet["crib"])

    def diagnose(self, key):
        from ms1705_moves import prefix_assignment
        from wd1806_data import legal
        assert sorted(key["q"]) == list(range(self.n))
        assert all(legal(row, x, self.n, self.width) for x, row in enumerate(key["T"]))
        raw = 0
        for text, cipher in zip(self.packet["crib"], self.packet["ciphertext"], strict=True):
            deck = key["q"]
            for letter, glyph in zip(text, cipher, strict=True):
                raw += deck[self.packet["sites"][letter]] == glyph
                deck = [deck[(i + 1) % self.n] for i in key["T"][letter]]
        names, hits = prefix_assignment(self.packet, self.packet["sites"], key["T"])
        return raw, hits, names.tolist()


def run(packet, width, update, *, reset=None, depths=(8, 14, 22, 32, 48, 72, 106, 136)):
    """Keep one exact model per successful prefix, then extend the same proof."""
    from wd1806_data import replay
    started = process_time()
    deck = DeckSAT(packet, width, reset)
    best = None
    try:
        for depth in depths:
            deck.extend(depth)
            update(dict(status="SEARCHING", depth=depth, stats=deck.sat.accum_stats(),
                        nodes=len(deck.nodes), vars=deck.ids.top, clauses=deck.clauses,
                        root_support_clauses=deck.root_clauses, best=best,
                        cpu_seconds=process_time() - started))
            if not deck.sat.solve():
                return dict(status="UNSAT", depth=depth, best=best,
                            stats=deck.sat.accum_stats(), cpu_seconds=process_time() - started)
            key = deck.extract()
            raw, hits, names = deck.diagnose(key)
            if reset is not None:
                assert key["q"] == reset
            best = dict(depth=depth, raw_hits=raw, best_reset_hits=hits, key=key,
                        cpu_seconds=process_time() - started)
            update(dict(status="PREFIX_WITNESS", depth=depth, best=best,
                        stats=deck.sat.accum_stats(), cpu_seconds=process_time() - started))
            if raw == sum(map(len, packet["crib"])) or (reset is None and hits == sum(map(len, packet["crib"]))):
                if raw != hits:
                    key = dict(key, q=names)
                checked = replay(packet, key, width)
                return dict(status="CERTIFIED", key=key, replay=checked, depth=depth,
                            stats=deck.sat.accum_stats(), cpu_seconds=process_time() - started)
        return dict(status="DEPTH_LIMIT", best=best, cpu_seconds=process_time() - started)
    finally:
        deck.sat.delete()


def finite_checks():
    """Compare exact SAT answers with literal width-two keys on tiny decks."""
    from itertools import permutations, product
    from random import Random
    from fm1577_common import encrypt
    from wd1806_data import legal

    n, a, width = 5, 3, 2
    identity = list(range(n))
    row_choices = [list(row) for row in permutations(range(n)) if legal(row, 1, n, width)]
    rng = Random(18060003)
    checks = 0
    for _ in range(4):
        q = rng.sample(range(n), n)
        rows = [identity, *rng.choices(row_choices, k=a - 1)]
        text = [rng.choices(range(a), k=7) for _ in range(2)]
        sites = rng.sample(range(n), a)
        cipher = encrypt(text, q, rows, sites)
        altered = [r.copy() for r in cipher]
        altered[1][3] = (altered[1][3] + 1) % n
        for ct, fixed_reset in product((cipher, altered), (q, None)):
            packet = dict(n=n, a=a, sites=sites, crib=text, ciphertext=ct, names=[], moves=[[0, identity]])
            valid = any(encrypt(text, list(names), [identity, *move], sites) == ct
                        for names in ([q] if fixed_reset else permutations(range(n)))
                        for move in product(row_choices, repeat=a - 1))
            model = DeckSAT(packet, width, fixed_reset)
            try:
                model.extend(7)
                assert model.sat.solve() == valid
                if valid:
                    key = model.extract()
                    assert sorted(key["q"]) == identity
                    assert all(legal(row, x, n, width) for x, row in enumerate(key["T"]))
                    assert encrypt(text, key["q"], key["T"], sites) == ct
            finally:
                model.sat.delete()
            checks += 1
    return checks


def pinned_prefix(packet, key, width, depth=14):
    """Audit the exact transfer formula on a supplied full key."""
    deck = DeckSAT(packet, width, key["q"])
    try:
        deck.extend(depth)
        pins = []
        for x, (select, routes) in deck.rows.items():
            row = key["T"][x]
            moved = [i for i, src in enumerate(row) if i != src]
            padded = moved + [deck.n] * (width - len(moved))
            for j, site in enumerate(padded):
                pins.append(select[j][site])
                pins.append(routes[j][moved.index(row[site]) if site < deck.n else j])
        assert deck.sat.solve(assumptions=pins)
        extracted = deck.extract()
        assert extracted["q"] == key["q"]
        assert all(extracted["T"][x] == key["T"][x] for x in deck.used)
        return dict(depth=depth, variables=deck.ids.top, clauses=deck.clauses,
                    supported_trace_clauses=deck.root_clauses)
    finally:
        deck.sat.delete()
