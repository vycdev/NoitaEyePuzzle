"""Exact sparse physical SAT reader for the Noita shared W4 move palette."""

from dataclasses import dataclass, field
from itertools import combinations, permutations
from time import process_time
from pysat.solvers import Cadical195

TRUE = 1
FALSE = -TRUE
PORTS = 4
# Forward permutations of the occupied ports. Unoccupied ports are fixed.
SHAPES = tuple((k, shape) for k in range(PORTS + 1)
               for shape in permutations(range(PORTS))
               if all((i != j) == (i < k) for i, j in enumerate(shape)))


@dataclass(eq=False)
class Node:
    parent: object = None
    depth: int = 0
    edges: dict = field(default_factory=dict)
    fixed: dict = field(default_factory=dict)
    cards: list = field(default_factory=list)


@dataclass(eq=False)
class Edge:
    start: Node
    end: Node
    glyph: int
    supplied: int | None = None
    letters: list = field(default_factory=list)
    choice: list = field(default_factory=list)
    touched: list = field(default_factory=list)


class Formula:
    def __init__(self):
        self.sat = Cadical195()
        self.add = self.sat.add_clause
        self.last = 1
        self.add([TRUE])

    def fresh(self, number=1):
        start = self.last + 1
        self.last += number
        return list(range(start, start + number))

    def bit(self):
        return self.fresh()[0]

    def one(self, values, require=True):
        if require:
            self.add(values)
        if len(values) <= 10:
            for a, b in combinations(values, 2):
                self.add([-a, -b])
        else:
            markers = self.fresh(len(values) - 1)
            self.add([-values[0], markers[0]])
            for a, p, q in zip(values[1:-1], markers[:-1], markers[1:], strict=True):
                self.add([-a, q])
                self.add([-p, q])
                self.add([-a, -p])
            self.add([-values[-1], -markers[-1]])

    def selector(self, number):
        values = self.fresh(number)
        self.one(values)
        return values

    def equal(self, gate, a, b):
        # Bit vectors may include TRUE/FALSE for observations fixed by a crib.
        add = self.add
        for p, q in zip(a, b, strict=True):
            if p == q:
                continue
            if p != FALSE and q != TRUE:
                add([gate, -p, q] if p != TRUE and q != FALSE else
                    [gate, q] if p == TRUE and q != FALSE else
                    [gate, -p] if p != TRUE else [gate])
            if q != FALSE and p != TRUE:
                add([gate, p, -q] if q != TRUE and p != FALSE else
                    [gate, p] if q == TRUE and p != FALSE else
                    [gate, -q] if q != TRUE else [gate])

    def different(self, left, right):
        witnesses = self.fresh(len(left))
        self.add(witnesses)
        for w, x, y in zip(witnesses, left, right, strict=True):
            self.add([-w, x, y])
            self.add([-w, -x, -y])


def pull_moves(n, positions, shape):
    result = list(range(n))
    for i, j in enumerate(shape):
        if i != j:
            result[positions[j]] = positions[i]
    return result


class Reader:
    def __init__(self, packet):
        self.packet = packet
        self.n = n = packet["n"]
        self.a = a = packet["a"]
        self.r = r = packet["groups"]
        self.sites = packet["readers"]
        assert 1 <= r <= a <= n
        if self.sites is not None:
            assert len(self.sites) == a and len(set(self.sites)) == a
            assert all(0 <= s < n and (s + 1) % n not in self.sites for s in self.sites)
        self.width = (n - 1).bit_length()
        self.f = f = Formula()
        self.root = Node()
        self.paths = []
        self.edges = []
        self.root.cards = [f.fresh(self.width) for _ in range(n)]
        for card in self.root.cards:
            for value in range(n, 1 << self.width):
                f.add([-b if value >> i & 1 else b for i, b in enumerate(card)])
        for x, y in combinations(self.root.cards, 2):
            f.different(x, y)
        self.assign = [f.selector(r) for _ in range(a)]
        for g in range(r):
            f.add([line[g] for line in self.assign])
            if g:
                for x, line in enumerate(self.assign):
                    f.add([-line[g], *(prior[g-1] for prior in self.assign[:x])])
        self.locations = [[f.selector(n + 1) for _ in range(PORTS)] for _ in range(r)]
        self.shapes = [f.selector(len(SHAPES)) for _ in range(r)]
        self.wiring = []
        self.define_rows()
        self.names = self.define_sites()
        self.no_double()
        self.read_graph()
        self.defined = set()
        self.clean_count = 0
        self.letter_routes = {}

    def define_rows(self):
        f, n = self.f, self.n
        for ports, shapes in zip(self.locations, self.shapes, strict=True):
            for i, port in enumerate(ports):
                f.add([port[n], *(s for s, (k, _) in zip(shapes, SHAPES, strict=True) if i < k)])
                f.add([-port[n], *(s for s, (k, _) in zip(shapes, SHAPES, strict=True) if i >= k)])
            for left, right in zip(ports, ports[1:]):
                # If the right port is occupied, the preceding occupied site is smaller.
                for site in range(n):
                    f.add([-right[site], *left[:site]])
            wiring = {}
            for i in range(PORTS):
                for j in range(PORTS):
                    supporting = [s for s, (k, p) in zip(shapes, SHAPES, strict=True) if i < k and p[i] == j]
                    if supporting:
                        arc = f.bit()
                        for s in supporting:
                            f.add([-s, arc])
                        f.add([-arc, *supporting])
                        wiring[i, j] = arc
            self.wiring.append(wiring)
        for g, h in combinations(range(self.r), 2):
            witnesses = f.fresh(PORTS + 1)
            f.add(witnesses)
            for w, l, r in zip(witnesses, [*self.locations[g], self.shapes[g]],
                               [*self.locations[h], self.shapes[h]], strict=True):
                for x, y in zip(l, r, strict=True):
                    f.add([-w, -x, -y])

    def define_sites(self):
        if self.sites is not None:
            return None
        f, n = self.f, self.n
        names = [f.selector(n) for _ in range(self.a)]
        self.bank = f.fresh(n)
        for s in range(n):
            choices = [line[s] for line in names]
            f.one(choices, require=False)
            for choice in choices:
                f.add([-choice, self.bank[s]])
            f.add([-self.bank[s], *choices])
            f.add([-self.bank[s], -self.bank[(s + 1) % n]])
        return names

    def no_double(self):
        f, n = self.f, self.n
        for g, ports in enumerate(self.locations):
            candidates = self.wiring[g]
            if self.sites is not None:
                for x, reader in enumerate(self.sites):
                    for (i, j), arc in candidates.items():
                        for dest in self.sites:
                            f.add([-self.assign[x][g], -arc, -ports[i][(reader - 1) % n], -ports[j][dest]])
            else:
                in_bank = f.fresh(PORTS)
                for j, port in enumerate(ports):
                    for dest in range(n):
                        f.add([-port[dest], -self.bank[dest], in_bank[j]])
                        f.add([-port[dest], self.bank[dest], -in_bank[j]])
                    f.add([-port[n], -in_bank[j]])
                for x, named in enumerate(self.names):
                    for (i, j), arc in candidates.items():
                        for source in range(n):
                            f.add([-self.assign[x][g], -arc, -ports[i][source],
                                   -named[(source + 1) % n], -in_bank[j]])

    def read_graph(self):
        f = self.f
        for row, crib in zip(self.packet["rows"], self.packet["crib"], strict=True):
            assert len(row) == len(crib)
            node = self.root
            path = []
            for glyph, letter in zip(row, crib, strict=True):
                assert 0 <= glyph < self.n
                if glyph not in node.edges:
                    edge = Edge(node, Node(node, node.depth + 1), glyph)
                    node.edges[glyph] = edge
                    self.edges.append(edge)
                edge = node.edges[glyph]
                if letter is not None:
                    assert 0 <= letter < self.a
                    if edge.supplied not in (None, letter):
                        f.add([])
                    edge.supplied = letter
                    if self.sites is not None and node is not self.root:
                        site = self.sites[letter]
                        if node.fixed.get(site, glyph) != glyph:
                            f.add([])
                        node.fixed[site] = glyph
                path.append(edge)
                node = edge.end
            self.paths.append(path)

    def bits(self, glyph):
        return [TRUE if glyph >> i & 1 else FALSE for i in range(self.width)]

    def cards(self, node):
        if not node.cards:
            node.cards = [self.bits(node.fixed[s]) if s in node.fixed else self.f.fresh(self.width)
                          for s in range(self.n)]
        return node.cards

    def observe(self, edge):
        if edge.letters:
            return
        f = self.f
        s = edge.supplied
        deck = self.cards(edge.start)
        value = self.bits(edge.glyph)
        edge.letters = f.selector(self.a) if s is None else [TRUE if s == x else FALSE for x in range(self.a)]
        if self.sites is not None:
            for x in range(self.a) if s is None else [s]:
                f.equal(-edge.letters[x], deck[self.sites[x]], value)
        else:
            location = f.selector(self.n)
            for x in range(self.a) if s is None else [s]:
                for named, loc in zip(self.names[x], location, strict=True):
                    f.add([-edge.letters[x], -named, loc])
            for loc, card in zip(location, deck, strict=True):
                f.equal(-loc, card, value)

    def update(self, edge):
        f, n = self.f, self.n
        if edge.supplied is None:
            edge.choice = f.selector(self.r)
            for x, lit in enumerate(edge.letters):
                for row, option in zip(self.assign[x], edge.choice, strict=True):
                    f.add([-lit, -row, option])
        else:
            edge.choice = self.assign[edge.supplied]
        before = self.cards(edge.start)
        after = self.cards(edge.end)
        incoming = [f.fresh(self.width) for _ in range(PORTS)]
        outgoing = [f.fresh(self.width) for _ in range(PORTS)]
        if edge.supplied not in self.letter_routes:
            route = self.selected_route(edge.choice)
            if edge.supplied is not None:
                self.letter_routes[edge.supplied] = route
        else:
            route = self.letter_routes[edge.supplied]
        active, wiring, edge.touched = route
        for (i, j), arc in wiring.items():
            f.equal(-arc, incoming[i], outgoing[j])
        for s, (ports, touched) in enumerate(zip(zip(*active), edge.touched, strict=True)):
            origin, dest = before[(s + 1) % n], after[s]
            for p, entry, exit in zip(ports, incoming, outgoing, strict=True):
                f.equal(-p, origin, entry)
                f.equal(-p, dest, exit)
            f.equal(touched, origin, dest)

    def selected_route(self, choices):
        f, n = self.f, self.n
        active = [f.fresh(n) for _ in range(PORTS)]
        routes = {ij: f.bit() for ij in self.wiring[0]}
        for g, use in enumerate(choices):
            for global_port, port in zip(self.locations[g], active, strict=True):
                for p, local in zip(global_port[:n], port, strict=True):
                    f.add([-use, -p, local])
                    f.add([-use, p, -local])
            for ij, local in routes.items():
                arc = self.wiring[g][ij]
                f.add([-use, -arc, local])
                f.add([-use, arc, -local])
        touched = f.fresh(n)
        for slots, marker in zip(zip(*active), touched, strict=True):
            f.add([-marker, *slots])
            for p in slots:
                f.add([-p, marker])
        return active, routes, touched

    def expand(self, prefix=False):
        observed = set()
        propagated = set()
        for path in self.paths:
            end = len(path)
            if prefix:
                end = max((i + 1 for i, edge in enumerate(path) if edge.supplied is not None), default=0)
            observed.update(path[:end])
            propagated.update(path[:max(0, end - 1)])
        for edge in self.edges:
            if edge in observed:
                self.observe(edge)
            if edge in propagated and not edge.touched:
                self.update(edge)
        new = observed - self.defined
        if self.sites is not None:
            self.clean_arcs(observed, new)
        self.defined.update(new)
        return len(observed), len(propagated)

    def clean_arcs(self, observed, new):
        """Require a disturbed path when the no-move phase conflicts with an observation."""
        f, n = self.f, self.n
        known = [e for e in self.edges if e in observed and e.supplied is not None]
        links = {e.end: e for e in self.edges}
        for a, b in combinations(known, 2):
            if a not in new and b not in new:
                continue
            sa, sb = self.sites[a.supplied], self.sites[b.supplied]
            x, y = a.start, b.start
            pa, pb = (sa + x.depth) % n, (sb + y.depth) % n
            same_glyph = a.glyph == b.glyph
            if not same_glyph and pa != pb:
                continue
            left, right = [], []
            while x is not y and len(left) + len(right) <= 36:
                if x.depth >= y.depth:
                    left.append(links[x])
                    x = x.parent
                else:
                    right.append(links[y])
                    y = y.parent
            if x is not y or len(left) + len(right) > 36:
                continue
            if any(not e.touched for e in (*left, *right)):
                continue

            def hits(path, phase):
                return [e.touched[(phase - e.end.depth) % n] for e in path]

            if not left or not right:
                path = left or right
                if same_glyph and pa != pb:
                    f.add(hits(path, pa))
                    f.add(hits(path, pb))
                    self.clean_count += 2
                else:
                    guards = hits(path, pa)
                    self.clean_count += self.clean_clause(guards, same_glyph)
            else:
                guards = hits(left, pa) + hits(right, pb)
                self.clean_count += self.clean_clause(guards, same_glyph and pa == pb)

    def clean_clause(self, guards, require_zero_or_two):
        if require_zero_or_two:
            for i, g in enumerate(guards):
                self.f.add([-g, *guards[:i], *guards[i+1:]])
            return len(guards)
        self.f.add(guards)
        return 1

    def key_facts(self, *, reset=None, moves=None, readers=None):
        """Return unit literals for supplied key domains, or an optional search hint."""
        fixed = []
        if reset is not None:
            for bits, glyph in zip(self.root.cards, reset, strict=True):
                if glyph is not None:
                    fixed.extend(b if glyph >> i & 1 else -b for i, b in enumerate(bits))
        if readers is not None and self.names is not None:
            fixed.extend(line[s] for line, s in zip(self.names, readers, strict=True) if s is not None)
        # A complete schedule pins the canonical ports. Partial rows are imposed
        # without guessing the assignment of the unspecified rows.
        if moves is not None and all(row is not None for row in moves):
            palette = list(dict.fromkeys(map(tuple, moves)))
            if len(palette) != self.r:
                return [*fixed, FALSE]
            for x, row in enumerate(moves):
                fixed.append(self.assign[x][palette.index(tuple(row))])
            for g, row in enumerate(palette):
                where, shape = self.row_signature(row)
                if shape is None:
                    return [*fixed, FALSE]
                fixed.extend(port[s] for port, s in zip(self.locations[g], where, strict=True))
                fixed.append(self.shapes[g][shape])
        elif moves is not None:
            for x, row in enumerate(moves):
                if row is None:
                    continue
                where, shape = self.row_signature(row)
                if shape is None:
                    self.f.add([])
                    continue
                for g, assigned in enumerate(self.assign[x]):
                    for port, s in zip(self.locations[g], where, strict=True):
                        self.f.add([-assigned, port[s]])
                    self.f.add([-assigned, self.shapes[g][shape]])
        return fixed

    def row_signature(self, row):
        n = self.n
        where = [s for s, old in enumerate(row) if old != s]
        if len(where) > PORTS or sorted(row) != list(range(n)):
            return None, None
        shape = list(range(PORTS))
        for new in where:
            shape[where.index(row[new])] = where.index(new)
        return where + [n] * (PORTS - len(where)), SHAPES.index((len(where), tuple(shape)))

    def key(self):
        model = self.f.sat.get_model()

        def selected(options):
            return next(i for i, b in enumerate(options) if model[b-1] > 0)

        reset = [sum((model[b-1] > 0) << i for i, b in enumerate(bits)) for bits in self.root.cards]
        palette = []
        for locs, choices in zip(self.locations, self.shapes, strict=True):
            positions = [selected(loc) for loc in locs]
            palette.append(pull_moves(self.n, positions, SHAPES[selected(choices)][1]))
        moves = [palette[selected(options)] for options in self.assign]
        names = [selected(line) for line in self.names] if self.names is not None else self.sites
        return dict(reset=reset, moves=moves, readers=names)

    def seed_phases(self):
        """Bias reset phases using weighted pure-advance votes from the crib."""
        if self.sites is None:
            return
        from scipy.optimize import linear_sum_assignment
        import numpy as np

        votes = np.zeros((self.n, self.n), dtype=int)
        for edge in self.edges:
            if edge.supplied is not None:
                depth = edge.start.depth
                phase = (self.sites[edge.supplied] + depth) % self.n
                votes[phase, edge.glyph] += max(1, 100 // (depth + 5))
        _, reset = linear_sum_assignment(votes, maximize=True)
        phases = self.key_facts(reset=[int(glyph) for glyph in reset])
        # Step 1899's practice prior uses the identity for the space character.
        # These are decision phases only. No corresponding constraints are added.
        for group, choices in enumerate(self.shapes):
            phases.extend(s if (k == 0 if group == 0 else i == len(SHAPES) - 1) else -s
                          for i, (s, (k, _)) in enumerate(zip(choices, SHAPES, strict=True)))
        self.f.sat.set_phases(phases)

    def telemetry(self):
        return dict(variables=self.f.last, irredundant_clauses=self.f.sat.nof_clauses(),
                    clean_path_clauses=self.clean_count, **self.f.sat.accum_stats())


def limited(reader, end, assumptions=(), tick=lambda _: None):
    sat = reader.f.sat
    budget = 100
    while process_time() < end:
        start = process_time()
        sat.conf_budget(budget)
        verdict = sat.solve_limited(assumptions=list(assumptions))
        if verdict is not None:
            return verdict
        tick(reader.telemetry())
        elapsed = process_time() - start
        budget = min(20000, budget * 3, max(100, int(budget * min(3, max(0.3, 2 / max(0.01, elapsed))))))
    return None
