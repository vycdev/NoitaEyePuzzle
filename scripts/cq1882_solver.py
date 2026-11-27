"""Exact L1249 search over the card paths that end in an observed read."""

from collections import Counter, defaultdict
from contextlib import contextmanager
import ctypes
from dataclasses import dataclass, field
from itertools import combinations, permutations
from time import process_time

from fm1577_common import decrypt, encrypt
from fs1808_paths import bit_match, conjunction
from sc1409_replay_sat import FALSE, TRUE, Formula, Permutation
from wt1694_solver import solver_for
from ft1578_runtime import awake
from sc1409_sat import FixedValues

FULL = ((), (1, 2, 0), (2, 0, 1), (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0))
TOUCH_HOPS = 12


def completion_templates():
    """Map observed shapes to all ways of filling their unobserved arrows."""
    templates = defaultdict(set)
    for full in FULL:
        for mask in range(1 << len(full)):
            observed = {i: j for i, j in enumerate(full) if mask & (1 << i)}
            vertices = sorted(set(observed) | set(observed.values()))
            local = {original: i for i, original in enumerate(vertices)}
            shape = tuple(local[observed[i]] if i in observed else -1 for i in vertices)
            slots = tuple(local.get(i, -1) for i in range(len(full)))
            templates[shape].add((full, slots))
    return {shape: tuple(sorted(variants)) for shape, variants in sorted(templates.items())}


TEMPLATES = completion_templates()
EXTRAS = {shape: min(slots.count(-1) for _, slots in templates)
          for shape, templates in TEMPLATES.items()}


def completed_row(n, shape, vertices, seen):
    """Complete the observed paths using fewest extra sites, then the smallest row."""
    identity = tuple(range(n))
    if not shape:
        return list(identity)
    free = sorted(set(identity) - seen - set(vertices))
    best = None
    count = EXTRAS[shape]
    for full, slots in TEMPLATES[shape]:
        if slots.count(-1) != count:
            continue
        for extras in permutations(free, count):
            unused = iter(extras)
            coordinates = [vertices[i] if i >= 0 else next(unused) for i in slots]
            partial = list(identity)
            for dest, source in enumerate(full):
                partial[coordinates[dest]] = coordinates[source]
            if best is None or partial < best:
                best = partial
    return best


def fixed_shape(row):
    vertices = tuple(i for i, value in enumerate(row) if value != i)
    shape = tuple(vertices.index(row[i]) for i in vertices)
    assert shape in FULL and sorted(row) == list(range(len(row)))
    return shape, vertices


def turns(packet):
    """A shared ciphertext prefix has one deck and one decoded text prefix."""
    by_prefix = {(): 0}
    nodes = [Node(0)]
    observations = []
    for glyphs, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        path = ()
        line = []
        for glyph, known in zip(glyphs, crib, strict=True):
            parent = nodes[by_prefix[path]]
            path += (glyph,)
            if path not in by_prefix:
                by_prefix[path] = len(nodes)
                nodes.append(Node(len(path)))
            child = by_prefix[path]
            edge = parent.edges.setdefault(glyph, Edge(child, glyph))
            if known is not None:
                edge.known.add(known)
            line.append(edge)
        observations.append(line)
    for node in reversed(nodes):
        for glyph, edge in node.edges.items():
            node.live.add(glyph)
            node.live.update(nodes[edge.child].live)
    return nodes, observations


@dataclass
class Edge:
    child: int
    glyph: int
    known: set = field(default_factory=set)
    choices: dict = field(default_factory=dict)


@dataclass
class Node:
    t: int
    edges: dict = field(default_factory=dict)
    live: set = field(default_factory=set)
    positions: dict = field(default_factory=dict)


class Move:
    """A partial pull permutation with at most four named vertices."""

    def __init__(self, fit, fixed):
        f, n = fit.f, fit.n
        self.fixed = fixed
        if fixed is not None:
            self.shape, self.vertices = fixed_shape(fixed)
            self.size = len(self.vertices)
            self.slots = [{p: TRUE} for p in self.vertices]
            self.out = self.active = [TRUE] * self.size
            self.flags = {self.shape: TRUE}
            self.targets = [{j: TRUE} for j in self.shape]
            return
        self.size = 4
        shapes = TEMPLATES if fit.class_mode else FULL
        self.flags = fit.select(shapes)
        self.slots = [fit.select(range(n)) for _ in range(self.size)]
        self.active, self.out, self.targets = [], [], []
        for i, choices in enumerate(self.slots):
            active = fit.either(lit for shape, lit in self.flags.items() if i < len(shape))
            self.active.append(active)
            f.add(active, choices[0])
            routes = {j: fit.either(lit for shape, lit in self.flags.items()
                                    if i < len(shape) and shape[i] == j)
                      for j in range(self.size) if i != j}
            self.targets.append(routes)
            self.out.append(fit.either(routes.values()))
            if i == 0:
                continue
            # If the slot is used, its predecessor has a smaller position.
            previous = self.slots[i - 1]
            lower = FALSE
            for p in range(n):
                f.add(-active, -choices[p], lower)
                lower = fit.either((lower, previous[p]))

    def chosen(self, selected):
        shape = next(shape for shape, lit in self.flags.items() if selected(lit))
        vertices = tuple(next(p for p, lit in choices.items() if selected(lit))
                         for choices in self.slots[:len(shape)])
        return shape, vertices


class Paths:
    def __init__(self, packet, solver, class_mode, check):
        self.packet, self.class_mode = packet, class_mode
        self.n, self.a, self.sites = (packet[field] for field in ("n", "a", "sites"))
        self.f = Formula(solver)
        self.w = (self.n - 1).bit_length()
        self.nodes, self.observations = turns(packet)
        self.routes, self.witnesses = {}, defaultdict(list)
        self.transports = self.touch_clauses = 0
        self.phases = []
        fixed = dict(packet["moves"])
        assert fixed.setdefault(0, list(range(self.n))) == list(range(self.n))
        assert len(set(self.sites)) == self.a
        self.moves = [Move(self, fixed.get(x)) for x in range(self.a)]
        for move in self.moves:
            if move.fixed is None:
                self.phases.append(move.flags[()])
        domains = [(1 << self.n) - 1] * self.n
        for site, glyph in packet["names"]:
            domains[site] &= 1 << glyph
        for glyph, edge in self.nodes[0].edges.items():
            if edge.known:
                domains[self.sites[min(edge.known)]] &= 1 << glyph
        if any(not mask for mask in domains):
            self.f.add()
            # Keep a well-formed permutation object even for a contradictory packet.
            domains = [(1 << self.n) - 1] * self.n
        self.reset = Permutation(self.f, domains)
        root = self.nodes[0]
        root.positions = {g: self.reset.bits(True, g) for g in sorted(root.live)}
        self.build(check)
        self.short_touches(check)

    def either(self, literals):
        return -conjunction(self.f, (-lit for lit in literals))

    def select(self, objects):
        flags = {item: self.f.fresh() for item in objects}
        self.f.exactly_one(list(flags.values()))
        return flags

    def position(self):
        return [self.f.fresh() for _ in range(self.w)]

    def constant(self, value):
        return [TRUE if (value >> i) & 1 else FALSE for i in range(self.w)]

    def matches(self, first, second):
        return conjunction(self.f, [bit_match(self.f, a, b) for a, b in zip(first, second, strict=True)])

    def guarded_bits(self, guard, output, bits):
        for a, b in zip(output, bits, strict=True):
            self.f.equality(guard, a, b)

    def build(self, check):
        f, n = self.f, self.n
        for node in self.nodes[1:]:
            known = {glyph: (self.sites[min(edge.known)] + node.t) % n
                     for glyph, edge in node.edges.items() if edge.known}
            node.positions = {g: self.constant(known[g]) if g in known else self.position()
                              for g in sorted(node.live)}
        for index, node in enumerate(self.nodes):
            if index % 8 == 0:
                check()
            for glyph, edge in node.edges.items():
                if len(edge.known) > 1:
                    f.add()
                before = node.positions[glyph]
                if edge.known:
                    letter = min(edge.known)
                    edge.choices = {letter: TRUE}
                    site = self.constant((self.sites[letter] + node.t) % n)
                    self.guarded_bits(TRUE, before, site)
                else:
                    edge.choices = self.select(range(self.a))
                    for x, guard in edge.choices.items():
                        site = self.constant((self.sites[x] + node.t) % n)
                        self.guarded_bits(guard, before, site)
                child = self.nodes[edge.child]
                if child.live:
                    self.transport(node, edge, child)
        if self.class_mode:
            for x, move in enumerate(self.moves):
                if move.fixed is None:
                    for slot, out in enumerate(move.out):
                        f.add(-out, *self.witnesses[x, slot])
        self.f.solver.set_phases(self.phases)

    def endpoints(self, letter, clock):
        """Pivots and exits in the frame that absorbs the cyclic advance."""
        key = letter, clock % self.n
        if key not in self.routes:
            move = self.moves[letter]
            pivots = [self.f.bits({(p + clock) % self.n: flag for p, flag in group.items()}, self.w)
                      for group in move.slots]
            exits = []
            for targets in move.targets:
                if len(targets) == 1:
                    exits.append(pivots[next(iter(targets))])
                else:
                    bits = self.position()
                    for i, guard in targets.items():
                        self.guarded_bits(guard, bits, pivots[i])
                    exits.append(bits)
            self.routes[key] = [(pivot, exit_bits, active, out) for pivot, exit_bits, active, out
                                in zip(pivots, exits, move.active, move.out, strict=True)]
        return self.routes[key]

    def multiplex(self, edge, clock):
        if len(edge.choices) == 1:
            return self.endpoints(next(iter(edge.choices)), clock)
        by_letter = [(guard, self.endpoints(x, clock)) for x, guard in edge.choices.items()]
        mixed = []
        for k in range(4):
            available = [(guard, routes[k]) for guard, routes in by_letter if k < len(routes)]
            if not available:
                break
            pivot, exit_bits = self.position(), self.position()
            active, out = self.f.fresh(), self.f.fresh()
            for guard, routes in by_letter:
                if k >= len(routes):
                    self.f.add(-guard, -active)
                    self.f.add(-guard, -out)
                    continue
                p, q, a, o = routes[k]
                self.guarded_bits(guard, pivot, p)
                self.guarded_bits(guard, exit_bits, q)
                self.f.equality(guard, active, a)
                self.f.equality(guard, out, o)
            mixed.append((pivot, exit_bits, active, out))
        return mixed

    def transport(self, node, edge, child):
        f = self.f
        routes = self.multiplex(edge, child.t)
        if not routes:
            for glyph, after in child.positions.items():
                self.guarded_bits(TRUE, node.positions[glyph], after)
            return
        hits_by_slot = [[] for _ in routes]
        for glyph, after in child.positions.items():
            before = node.positions[glyph]
            hits = []
            for k, (pivot, exit_bits, active, out) in enumerate(routes):
                hit = conjunction(f, (active, self.matches(after, pivot)))
                hits.append(hit)
                if self.class_mode:
                    f.add(-hit, out)
                    if hit != FALSE:
                        hits_by_slot[k].append(hit)
                self.guarded_bits(hit, before, exit_bits)
            for prev, following in zip(before, after, strict=True):
                if prev != following:
                    f.add(*hits, -prev, following)
                    f.add(*hits, prev, -following)
            self.transports += 1
        if self.class_mode:
            for k, hits in enumerate(hits_by_slot):
                if not hits:
                    continue
                used = self.either(hits)
                for x, guard in edge.choices.items():
                    if self.moves[x].fixed is None:
                        self.witnesses[x, k].append(conjunction(f, (used, guard)))

    def short_touches(self, check):
        """Known short repeats must leave and enter their pure-advance positions."""
        processed = set()
        for glyphs, letters in zip(self.packet["ciphertext"], self.packet["crib"], strict=True):
            previous = {}
            for t, (glyph, x) in enumerate(zip(glyphs, letters, strict=True)):
                if t % 64 == 0:
                    check()
                if x is None:
                    previous.clear()
                    continue
                if glyph in previous:
                    left = previous[glyph]
                    start = (self.sites[letters[left]] + left) % self.n
                    finish = (self.sites[x] + t) % self.n
                    hops = tuple((letters[i], (i + 1) % self.n) for i in range(left, t)
                                 if letters[i] != 0)
                    if start != finish and len(hops) <= TOUCH_HOPS:
                        for value in (start, finish):
                            tag = (value, hops)
                            if tag in processed:
                                continue
                            processed.add(tag)
                            guards = set()
                            for row, clock in hops:
                                move = self.moves[row]
                                p = (value - clock) % self.n
                                for active, group in zip(move.active, move.slots, strict=True):
                                    guards.add(conjunction(self.f, (active, group.get(p, FALSE))))
                            self.f.add(*sorted(guards))
                previous[glyph] = t
        self.touch_clauses = len(processed)

    def bits_value(self, selected, bits):
        return sum(1 << i for i, bit in enumerate(bits) if selected(bit))

    def model(self, model):
        selected = lambda lit: lit == TRUE or lit != FALSE and model[abs(lit) - 1] == lit
        q = [next(g for g, lit in choices.items() if selected(lit)) for choices in self.reset.forward]
        text = [[next(x for x, lit in edge.choices.items() if selected(lit)) for edge in line]
                for line in self.observations]
        chosen = [move.chosen(selected) for move in self.moves]
        watched = defaultdict(dict)
        if self.class_mode and any(EXTRAS[shape] for shape, _ in chosen):
            needed = {x for x, (shape, _) in enumerate(chosen)
                      if self.moves[x].fixed is None and EXTRAS[shape]}
            for node in self.nodes:
                for edge in node.edges.values():
                    x = next(x for x, guard in edge.choices.items() if selected(guard))
                    if x not in needed:
                        continue
                    child = self.nodes[edge.child]
                    for bits in child.positions.values():
                        site = (self.bits_value(selected, bits) - child.t) % self.n
                        watched[x].setdefault(site, (edge.choices[x], bits))
        rows = []
        for x, (move, (shape, vertices)) in enumerate(zip(self.moves, chosen, strict=True)):
            if move.fixed is not None:
                rows.append(move.fixed)
                continue
            if not self.class_mode:
                row = list(range(self.n))
                for site, source in zip(vertices, shape, strict=True):
                    row[site] = vertices[source]
                rows.append(row)
                continue
            row = completed_row(self.n, shape, vertices, watched[x].keys())
            if row is None:
                # Any completion needs EXTRAS[shape] free sites outside the named
                # vertices. Keep just enough witnessed visits to refute that.
                seen = sorted(set(watched[x]) - set(vertices))
                count = self.n - len(vertices) - EXTRAS[shape] + 1
                assert len(seen) >= count
                guard = [move.flags[shape], *(choices[p] for choices, p
                                             in zip(move.slots, vertices))]
                for p in seen[:count]:
                    letter, bits = watched[x][p]
                    guard.append(letter)
                    guard.extend(bit if selected(bit) else -bit for bit in bits)
                self.f.add(*sorted({-lit for lit in guard}))
                return None
            rows.append(row)
        return dict(q=q, T=rows, plaintext=text)

    def block_class(self, key):
        """Remove exactly one (reset deck, decoded text) class from this packet."""
        reset = [choices[g] for g, choices in zip(key["q"], self.reset.forward, strict=True)]
        words = {edge.choices[x] for line, text in zip(self.observations, key["plaintext"], strict=True)
                 for edge, x in zip(line, text, strict=True)}
        self.f.add(*[-lit for lit in reset], *sorted(-lit for lit in words))

    def stats(self):
        return self.f.counts() | dict(tries=len(self.nodes), transports=self.transports,
                                      short_touch_requirements=self.touch_clauses)


def identity(key):
    return tuple(key["q"]), tuple(tuple(line) for line in key["plaintext"])


def replay(packet, key):
    q, rows, text = (key[name] for name in ("q", "T", "plaintext"))
    assert sorted(q) == list(range(packet["n"]))
    for row in rows:
        fixed_shape(row)
    assert rows[0] == list(range(packet["n"]))
    assert all(q[i] == glyph for i, glyph in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    assert all(known is None or known == x for crib, line in zip(packet["crib"], text, strict=True)
               for known, x in zip(crib, line, strict=True))
    assert encrypt(text, q, rows, packet["sites"]) == packet["ciphertext"]
    assert decrypt(packet["ciphertext"], q, rows, packet["sites"]) == text


def trace_signature(packet, key):
    """Independently trace the post-move positions that reach future reads."""
    n, sites = packet["n"], packet["sites"]
    seen = [dict() for _ in sites]
    for line, glyphs in zip(key["plaintext"], packet["ciphertext"], strict=True):
        deck = key["q"][:]
        remaining = Counter(glyphs)
        for x, g in zip(line, glyphs, strict=True):
            assert deck[sites[x]] == g
            remaining[g] -= 1
            row = key["T"][x]
            deck = [deck[(old + 1) % n] for old in row]
            seen[x].update((p, row[p]) for p, card in enumerate(deck) if remaining[card])
    return tuple(tuple(sorted(row.items())) for row in seen)



@contextmanager
def bounded(solver, bridge, cpu_end, wall_end):
    native = FixedValues(solver)
    pointer = ctypes.c_void_p
    connect = getattr(native.library, "_ZN10CaDiCaL3006Solver18connect_terminatorEPNS_10TerminatorE")
    disconnect = getattr(native.library, "_ZN10CaDiCaL3006Solver21disconnect_terminatorEv")
    connect.argtypes, connect.restype = [pointer, pointer], None
    disconnect.argtypes, disconnect.restype = [pointer], None
    library = ctypes.CDLL(str(bridge))
    make = library.cq1882_connect
    make.argtypes, make.restype = [ctypes.c_double, ctypes.c_double], pointer
    delete = library.cq1882_delete
    delete.argtypes, delete.restype = [pointer], None
    timer = make(cpu_end, wall_end)
    connect(native.pointer, timer)
    try:
        yield
    finally:
        disconnect(native.pointer)
        delete(timer)

def search(packet, class_mode, cpu_end, wall_end, bridge, visit=None):
    """Find a key or enumerate its distinct reset-and-text classes."""
    start = process_time()
    encoding = None
    counts = Counter()

    def check():
        if process_time() >= cpu_end or awake() >= wall_end:
            raise TimeoutError

    def stats():
        return dict(counts) | dict(sat=solver.accum_stats(), formula=encoding.stats() if encoding else None,
                                   cpu_seconds=round(process_time() - start, 6))

    with solver_for("stock") as solver, bounded(solver, bridge, cpu_end, wall_end):
        try:
            encoding = Paths(packet, solver, class_mode, check)
            counts["build_cpu_seconds"] = round(process_time() - start, 6)
            while True:
                phase = solver.solve_limited()
                counts["solve_calls"] += 1
                check()
                if phase is False:
                    return "complete" if visit else "proved keyless", None, stats()
                if phase is None:
                    raise TimeoutError
                counts["sat_models"] += 1
                key = encoding.model(solver.get_model())
                check()
                if key is None:
                    counts["completion_cuts"] += 1
                    continue
                replay(packet, key)
                check()
                if visit is None:
                    return "key found", key, stats()
                visit(key)
                encoding.block_class(key)
        except TimeoutError:
            return "capped", None, stats()


def canonical(packet, key, cpu_end, wall_end, bridge):
    """Use a fresh fixed-order solve of the class and deterministically fill its rows."""
    conditioned = dict(packet, crib=key["plaintext"], names=list(enumerate(key["q"])))
    return search(conditioned, True, cpu_end, wall_end, bridge)
