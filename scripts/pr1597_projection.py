"""Exact incremental W4 prefix relation and reader-only projection."""
from collections import Counter, defaultdict
from itertools import permutations
from math import perm

from cg1426_pool import ProjectedModel
from fm1577_common import awake
from lf1591_paths import route_lanes
from pysat.card import CardEnc, EncType
from rf1594_domains import anchor_letter
from sc1409_replay_sat import Formula, Permutation
from sc1409_sat import Deck, FixedValues


class Prefix:
    def __init__(self, solver, packet):
        assert packet["sites"] is None and not packet["names"]
        self.solver, self.packet = solver, packet
        self.formula = formula = Formula(solver)
        self.n, self.a = packet["n"], packet["a"]
        self.anchor = anchor_letter(packet)
        self.advance = list(range(1, self.n)) + [0]
        self.known = dict(packet["moves"])
        self.readers = [[formula.fresh() for _ in range(self.n)] for _ in range(self.a)]
        for row in self.readers:
            formula.exactly_one(row)
        for column in zip(*self.readers, strict=True):
            formula.amo(column)
        formula.add(self.readers[self.anchor][0])
        self.reset = Permutation(formula, [(1 << self.n)-1] * self.n)
        self.decks = {(): Deck(formula, self.n, self.reset)}
        self.moves, self.lanes, self.emissions = {}, {}, {}
        self.depth = 0
        self.inconsistent = False
        self.seen = set()
        self.order = []
        self.values = ProjectedModel(FixedValues(solver))

    def move(self, letter):
        if letter not in self.moves:
            formula = self.formula
            route = Permutation(formula, [(1 << self.n)-1] * self.n)
            diagonal = [row[src] for src, row in zip(self.advance, route.inverse, strict=True)]
            if self.n > 4:
                limit = CardEnc.atmost([-lit for lit in diagonal], bound=4,
                                       top_id=formula.variables, encoding=EncType.seqcounter)
                formula.variables = limit.nv
                for clause in limit.clauses:
                    formula.add(*clause)
            self.solver.set_phases(diagonal)
            self.moves[letter] = route
            self.lanes[letter] = route_lanes(formula, route, self.advance)
        return self.moves[letter]

    def transport(self, parent, letter):
        if letter in self.known:
            return parent.permuted([self.advance[src] for src in self.known[letter]])
        self.move(letter)
        formula = self.formula
        diagonal, inputs, outputs = self.lanes[letter]
        child = Deck(formula, self.n)
        before = [parent.bits(src) for src in self.advance]
        after = [child.bits(site) for site in range(self.n)]
        for guard, left, right in zip(diagonal, before, after, strict=True):
            for source, destination in zip(left, right, strict=True):
                formula.equality(guard, source, destination)
        for source, target in zip(inputs, outputs, strict=True):
            lane = [formula.fresh() for _ in before[0]]
            for choices, deck in ((source, before), (target, after)):
                for guard, bits in zip(choices, deck, strict=True):
                    for observation, bit in zip(bits, lane, strict=True):
                        formula.equality(guard, observation, bit)
        return child

    def extend(self):
        """Retain the earlier relation and add one emission per active message."""
        at = self.depth
        self.depth += 1
        for body, line in zip(self.packet["crib"], self.packet["ciphertext"], strict=True):
            if at >= len(body):
                continue
            letter, glyph = body[at], line[at]
            if letter not in self.seen:
                self.seen.add(letter)
                self.order.append(letter)
            history = tuple(body[:at])
            if history not in self.decks:
                self.decks[history] = self.transport(self.decks[history[:-1]], history[-1])
            emission = history + (letter,)
            if emission not in self.emissions:
                self.emissions[emission] = glyph
                for site, guard in enumerate(self.readers[letter]):
                    self.decks[history].observe(site, glyph, guard)
            elif self.emissions[emission] != glyph:
                self.inconsistent = True
                self.formula.add()
        return tuple(self.order)

    def assumptions(self, key):
        pins = [self.readers[x][site] for x, site in enumerate(key["readers"])]
        pins.extend(self.reset.forward[site][glyph] for site, glyph in enumerate(key["q"]))
        for letter, move in self.moves.items():
            pins.extend(move.inverse[dest][self.advance[src]] for dest, src in enumerate(key["T"][letter]))
        return pins

    def signature(self, letters):
        return bytes(next(site for site, lit in enumerate(self.readers[x]) if lit in self.values)
                     for x in letters)

    def universe(self, letters):
        return perm(self.n-1, len(letters) - (self.anchor in letters))


def limited(solver, assumptions, deadline):
    """Finish a query or return UNKNOWN with no proof at the awake cutoff."""
    while awake() < deadline:
        solver.conf_budget(500)
        solver.dec_budget(35_000)
        status = solver.solve_limited(assumptions=assumptions)
        if status is not None:
            return status
    return None


def enumerate_readers(engine, letters, deadline, cap, seeds=(), progress=lambda *_: None):
    """Block each reader tuple only for this projection, leaving the key relation intact."""
    formula, solver = engine.formula, engine.solver
    switch = formula.fresh()
    # Materialize the assumption even when no map has yet been blocked.
    formula.add(switch, -switch)
    maps = set(seeds)

    def block(sites):
        formula.add(-switch, *(-engine.readers[x][site] for x, site in zip(letters, sites, strict=True)))

    for sites in maps:
        block(sites)
    status = "TIME"
    universe = engine.universe(letters)
    while awake() < deadline:
        if len(maps) == universe:
            status = "EXACT"
            break
        if len(maps) > cap:
            status = "WIDE"
            break
        found = limited(solver, [switch], deadline)
        if found is False:
            status = "EXACT"
            break
        if found is None:
            break
        sites = engine.signature(letters)
        assert sites not in maps
        maps.add(sites)
        block(sites)
        if len(maps) % 512 == 0:
            progress(maps, status)
    formula.add(-switch)
    return status, maps


def terminal_factor(engine, letters):
    """Find reader choices that can be lifted independently by unused terminal moves.

    A unique, final use of an unfixed W4 row can implement up to two distinct
    desired sources at distinct destinations: complete the partial bijection
    inside their union (at most four sites). Strip such leaf observations until
    no more qualify. Each removed row can be completed again from root to leaf
    after choosing the omitted readers and the reset deck.
    """
    if engine.inconsistent:
        return letters, (), 0
    observations = defaultdict(dict)
    for emission, glyph in engine.emissions.items():
        observations[emission[:-1]][emission[-1]] = glyph
    children = Counter(path[:-1] for path in engine.decks if path)
    uses = Counter(path[-1] for path in engine.decks if path)
    removed = set()
    for path in sorted(observations, key=lambda p: (-len(p), p)):
        if not path or children[path] or path[-1] in engine.known or uses[path[-1]] != 1:
            continue
        outputs = observations[path]
        if len(outputs) <= 2 and len(set(outputs.values())) == len(outputs):
            removed.add(path)
            children[path[:-1]] -= 1
            # A removed row had exactly one use. It cannot affect an unstripped leaf.
    constrained = {x for path, outputs in observations.items() if path not in removed for x in outputs}
    core = tuple(x for x in letters if x in constrained or x == engine.anchor)
    free = tuple(x for x in letters if x not in core)
    return core, free, len(removed)


def lift(engine, letters, core, free, core_maps):
    """Materialize a small exact projection from its factored support."""
    for sites in sorted(core_maps):
        occupied = dict(zip(core, sites, strict=True))
        vacancies = set(range(1, engine.n)) - set(sites)
        for extension in permutations(sorted(vacancies), len(free)):
            mapping = occupied | dict(zip(free, extension, strict=True))
            yield bytes(mapping[x] for x in letters)


def projection(engine, letters, deadline, cap, progress=lambda *_: None):
    core, free, stripped = terminal_factor(engine, letters)
    multiplier = engine.universe(letters) // engine.universe(core)
    core_cap = min(cap, max(1_000, cap // multiplier))
    status, maps = enumerate_readers(engine, core, deadline, core_cap,
                                     progress=lambda seen, _: progress(len(seen)*multiplier))
    lower = len(maps)*multiplier
    upper = lower if status == "EXACT" else engine.universe(letters)
    return dict(letters=letters, core_letters=core, factored_letters=free, stripped_leaf_states=stripped,
                extension_multiplier=multiplier, lower=lower, upper=upper,
                exact=status == "EXACT", core_status=status, core_maps=maps)
