"""rf1913-v1, exact W4 practice-puzzle constraints with a shared reset."""

from collections import Counter
from dataclasses import dataclass, field
from itertools import permutations
from time import process_time

from cq1882_solver import bounded
from ft1578_runtime import awake
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE, Formula, Permutation

# A shape maps each destination vertex to its source in the advanced deck.
SHAPES = ((),) + tuple(p for k in (2, 3, 4) for p in permutations(range(k))
                       if all(i != old for i, old in enumerate(p)))
TOUCH_HOPS = 24
LOOKAHEAD = 8
SEED = 1913


def select(f, values):
    flags = {value: f.fresh() for value in values}
    f.exactly_one(list(flags.values()))
    return flags


def either(f, literals):
    flags = sorted(set(literals) - {FALSE})
    if TRUE in flags:
        return TRUE
    if len(flags) <= 1:
        return next(iter(flags), FALSE)
    out = f.fresh()
    f.add(-out, *flags)
    for flag in flags:
        f.add(out, -flag)
    return out


def all_of(f, literals):
    return -either(f, (-flag for flag in literals))


def equate(f, guard, left, right):
    for a, b in zip(left, right, strict=True):
        f.equality(guard, a, b)


def same_bit(f, a, b):
    if a == b:
        return TRUE
    if a == -b:
        return FALSE
    if abs(a) == 1:
        return b if a == TRUE else -b
    if abs(b) == 1:
        return a if b == TRUE else -a
    equal = f.fresh()
    f.equality(equal, a, b)
    f.equality(-equal, a, -b)
    return equal


def legal(row, n, x):
    return sorted(row) == list(range(n)) and sum(i != old for i, old in enumerate(row)) <= (4 if x else 0)


def replay(packet, reset, rows):
    """Return deterministic plaintext if all nine paths and supplied reads fit."""
    paths = []
    failures = []
    n, sites = packet["n"], packet["sites"]
    for ciphertext, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        deck = reset[:]
        line = []
        for t, (glyph, known) in enumerate(zip(ciphertext, crib, strict=True)):
            letter = next((x for x, site in enumerate(sites) if deck[site] == glyph), None)
            if letter is None or (known is not None and letter != known):
                failures.append((len(paths), t))
                break
            line.append(letter)
            advanced = deck[1:] + deck[:1]
            deck = [advanced[old] for old in rows[letter]]
        paths.append(line)
    return paths, failures


@dataclass(eq=False)
class Node:
    depth: int
    incoming: object = None
    exits: dict = field(default_factory=dict)
    positions: dict = field(default_factory=dict)


@dataclass(eq=False)
class Read:
    node: Node
    child: Node
    glyph: int
    known: int | None
    letters: dict | None = None
    expected: tuple | None = None
    routes: list | None = None
    installed: bool = False


class Move:
    """Choose a width, sorted active vertices and a derangement on them."""

    def __init__(self, fit, fixed):
        self.fit = fit
        f, n = fit.f, fit.n
        self.fixed = fixed
        self.touch_cache = {}
        if fixed is not None:
            self.points = [p for p, old in enumerate(fixed) if p != old]
            self.slots = [{p: TRUE} for p in self.points]
            self.active = [TRUE] * len(self.points)
            self.targets = [{self.points.index(fixed.index(p)): TRUE} for p in self.points]
            return
        self.shapes = select(f, SHAPES)
        fit.phases.append(self.shapes[()])
        self.slots = [select(f, range(n)) for _ in range(4)]
        self.active = [either(f, (flag for shape, flag in self.shapes.items() if k < len(shape)))
                       for k in range(4)]
        self.targets = [{j: either(f, (flag for shape, flag in self.shapes.items()
                                      if j < len(shape) and shape[j] == k))
                         for j in range(4) if j != k} for k in range(4)]
        for k, choices in enumerate(self.slots):
            f.add(self.active[k], choices[0])
            if k == 0:
                continue
            lower = FALSE
            for p in range(n):
                f.add(-self.active[k], -choices[p], lower)
                lower = either(f, (lower, self.slots[k - 1][p]))

    def touch(self, p):
        if p not in self.touch_cache:
            f = self.fit.f
            self.touch_cache[p] = either(f, (all_of(f, (enabled, group.get(p, FALSE)))
                                            for enabled, group in zip(self.active, self.slots, strict=True)))
        return self.touch_cache[p]

    def chosen(self, selected):
        if self.fixed is not None:
            return list(self.fixed)
        shape = next(p for p, flag in self.shapes.items() if selected(flag))
        points = [next(p for p, flag in group.items() if selected(flag))
                  for group in self.slots[:len(shape)]]
        row = list(range(self.fit.n))
        for dest, source in enumerate(shape):
            row[points[dest]] = points[source]
        return row


class Circuit:
    def __init__(self, packet, reset, solver, check):
        self.packet = packet
        self.n, self.a, self.sites = (packet[k] for k in ("n", "a", "sites"))
        self.width = (self.n - 1).bit_length()
        self.constants = [tuple(TRUE if p >> i & 1 else FALSE for i in range(self.width))
                          for p in range(self.n)]
        self.fixed_reset = dict(reset)
        self.f = Formula(solver)
        self.check = check
        self.counts = Counter()
        self.phases, self.routes = [], {}
        self.touch_cache, self.touch_clauses = {}, set()
        self.root = Node(0)
        self.lines = []
        self.edges = []
        for ciphertext, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
            node, line = self.root, []
            for glyph, known in zip(ciphertext, crib, strict=True):
                if glyph not in node.exits:
                    child = Node(node.depth + 1)
                    edge = node.exits[glyph] = Read(node, child, glyph, known)
                    child.incoming = edge
                    self.edges.append(edge)
                edge = node.exits[glyph]
                if known is not None:
                    if edge.known is not None and edge.known != known:
                        self.f.add()
                    edge.known = known
                line.append(edge)
                node = edge.child
            self.lines.append(line)

        domains = [(1 << self.n) - 1] * self.n
        for p, g in [*packet.get("names", []), *reset.items()]:
            domains[p] &= 1 << g
        self.reset = Permutation(self.f, domains)
        fixed = dict(packet.get("moves", []))
        fixed.setdefault(0, list(range(self.n)))
        if any(not legal(row, self.n, x) for x, row in fixed.items()):
            self.f.add()
            fixed = {0: list(range(self.n))}
        self.moves = [Move(self, fixed.get(x)) for x in range(self.a)]
        self.add_known_pair_constraints()
        self.f.solver.set_phases(self.phases)

    def bits(self):
        return tuple(self.f.fresh() for _ in range(self.width))

    def letters(self, edge):
        if edge.letters is None:
            edge.letters = {edge.known: TRUE} if edge.known is not None else select(self.f, range(self.a))
        return edge.letters

    def expected(self, edge):
        if edge.expected is None:
            choices = {(self.sites[x] + edge.node.depth) % self.n: flag
                       for x, flag in self.letters(edge).items()}
            edge.expected = tuple(self.f.bits(choices, self.width))
        return edge.expected

    def endpoints(self, x, clock):
        key = x, clock % self.n
        if key not in self.routes:
            move = self.moves[x]
            pivots = [tuple(self.f.bits({(p + clock) % self.n: lit for p, lit in choices.items()},
                                        self.width)) for choices in move.slots]
            rows = []
            for k, targets in enumerate(move.targets):
                if len(targets) == 1:
                    dest = pivots[next(iter(targets))]
                else:
                    dest = self.bits()
                    for j, guard in targets.items():
                        equate(self.f, guard, dest, pivots[j])
                rows.append((pivots[k], dest, move.active[k]))
            self.routes[key] = rows
        return self.routes[key]

    def routes_at(self, edge):
        if edge.routes is not None:
            return edge.routes
        routed = [(flag, self.endpoints(x, edge.child.depth)) for x, flag in self.letters(edge).items()]
        if len(routed) == 1:
            edge.routes = routed[0][1]
            return edge.routes
        out = []
        for k in range(max(len(moves) for _, moves in routed)):
            source, dest, active = self.bits(), self.bits(), self.f.fresh()
            for flag, moves in routed:
                if k >= len(moves):
                    self.f.add(-flag, -active)
                else:
                    p, q, enabled = moves[k]
                    equate(self.f, flag, source, p)
                    equate(self.f, flag, dest, q)
                    self.f.equality(flag, active, enabled)
            out.append((source, dest, active))
        edge.routes = out
        return out

    def transport(self, edge, before, output=None):
        """In clock-adjusted coordinates, an untouched card stays in place."""
        routes = self.routes_at(edge)
        if not routes:
            if output is not None:
                equate(self.f, TRUE, before, output)
            return before
        if output is None:
            output = self.bits()
        fixed = self.constants.index(before) if all(abs(b) == 1 for b in before) else None
        hits = []
        for k, (source, dest, enabled) in enumerate(routes):
            if fixed is not None and edge.known is not None:
                # Directly tying a constant source to the one-hot vertex gives
                # stronger propagation than reconstructing its binary index.
                physical = (fixed - edge.child.depth) % self.n
                slot = self.moves[edge.known].slots[k].get(physical, FALSE)
                hit = all_of(self.f, (enabled, slot))
            else:
                hit = all_of(self.f, (enabled, *(same_bit(self.f, a, b)
                                                for a, b in zip(before, source, strict=True))))
            hits.append(hit)
            equate(self.f, hit, output, dest)
        for left, right in zip(before, output, strict=True):
            if left != right:
                self.f.add(*hits, -left, right)
                self.f.add(*hits, left, -right)
        self.counts["transports"] += 1
        if self.counts["transports"] % 512 == 0:
            self.check()
        return output

    def root_position(self, glyph):
        if glyph not in self.root.positions:
            self.root.positions[glyph] = tuple(self.reset.bits(True, glyph))
        return self.root.positions[glyph]

    def pose(self, node, glyph):
        if node is self.root:
            return self.root_position(glyph)
        if glyph not in node.positions:
            edge = node.exits.get(glyph)
            if edge is not None and edge.known is not None:
                node.positions[glyph] = self.expected(edge)
            else:
                step = node.incoming
                node.positions[glyph] = self.transport(step, self.pose(step.node, glyph))
        return node.positions[glyph]

    def require(self, edge):
        if edge.installed:
            return
        end = self.expected(edge)
        before, glyph = edge.node, edge.glyph
        recorded = before.positions.get(glyph)
        if before is self.root:
            equate(self.f, TRUE, end, self.root_position(glyph))
        elif recorded is None or (recorded == end and edge.known is not None):
            step = before.incoming
            self.transport(step, self.pose(step.node, glyph), end)
        else:
            equate(self.f, TRUE, end, recorded)
        if before is not self.root:
            before.positions[glyph] = end
        edge.installed = True
        self.counts["required_known" if edge.known is not None else "required_hidden"] += 1

    def touches(self, edge, position):
        loc = (position - edge.child.depth) % self.n
        key = edge, loc
        if key not in self.touch_cache:
            f = self.f
            self.touch_cache[key] = either(f, (all_of(f, (flag, self.moves[x].touch(loc)))
                                              for x, flag in self.letters(edge).items()))
        return self.touch_cache[key]

    def add_known_pair_constraints(self):
        # A glyph whose normalized position changes must leave its old slot
        # and enter its new slot. A slot changing glyph must itself be touched.
        root_by_glyph = {glyph: p for p, glyph in self.fixed_reset.items()}

        def require_touch(line, begin, end, p):
            flags = tuple(sorted({self.touches(e, p) for e in line[begin:end]}))
            if flags not in self.touch_clauses:
                self.touch_clauses.add(flags)
                self.f.add(*flags)

        for line in self.lines:
            last_glyph, last_slot = {}, {}
            for t, edge in enumerate(line):
                if edge.known is None:
                    continue
                glyph = edge.glyph
                end = (self.sites[edge.known] + t) % self.n
                begin, start = last_glyph.get(glyph, (0, root_by_glyph.get(glyph)))
                if start is not None and start != end and t - begin <= TOUCH_HOPS:
                    require_touch(line, begin, t, start)
                    require_touch(line, begin, t, end)
                begin, earlier = last_slot.get(end, (0, self.fixed_reset.get(end)))
                if earlier is not None and earlier != glyph and t - begin <= TOUCH_HOPS:
                    require_touch(line, begin, t, end)
                last_glyph[glyph] = t, end
                last_slot[end] = t, glyph
            self.check()

    def install_crib(self):
        for edge in self.edges:
            if edge.known is not None:
                self.require(edge)
        self.check()

    def model(self, model):
        true = {lit for lit in model if lit > 0}
        true.add(TRUE)
        selected = lambda lit: (abs(lit) in true) == (lit > 0)
        q = self.reset.selected(true)
        rows = [move.chosen(selected) for move in self.moves]
        return q, rows

    def statistics(self):
        return dict(self.counts) | self.f.counts() | dict(touch_clauses=len(self.touch_clauses),
                                                         sat=self.f.solver.accum_stats())

    def block(self, key):
        literals = [-row[g] for row, g in zip(self.reset.forward, key["q"], strict=True)]
        for move, row in zip(self.moves, key["T"], strict=True):
            if move.fixed is None:
                points = [i for i, old in enumerate(row) if i != old]
                shape = tuple(points.index(row[p]) for p in points)
                literals.append(-move.shapes[shape])
                literals.extend(-group[p] for group, p in zip(move.slots, points))
        self.f.add(*literals)

    def solve(self, assumptions, cpu_end, awake_end, bridge):
        f = self.f
        while True:
            self.check()
            with bounded(f.solver, bridge, cpu_end, awake_end):
                result = f.solver.solve_limited(assumptions=list(assumptions))
            self.counts["sat_calls"] += 1
            if result is False:
                return "KEYLESS", None
            if result is None:
                return "CAPPED", None
            self.counts["sat_models"] += 1
            q, rows = self.model(f.solver.get_model())
            text, failures = replay(self.packet, q, rows)
            if not failures:
                assert sorted(q) == list(range(self.n))
                assert all(legal(row, self.n, x) for x, row in enumerate(rows))
                assert all(q[p] == g for p, g in self.fixed_reset.items())
                assert all(q[p] == g for p, g in self.packet.get("names", []))
                assert all(rows[x] == row for x, row in self.packet.get("moves", []))
                return "KEY", dict(q=q, T=rows, plaintext=text)
            previous = self.counts["required_hidden"]
            for m, t in failures:
                for edge in self.lines[m][:t + 1 + LOOKAHEAD]:
                    self.require(edge)
            assert self.counts["required_hidden"] > previous, failures


def opening_conflict(packet, reset):
    """A fixed starting permutation can disprove an opening before building CNF."""
    if len(reset) != packet["n"]:
        return None
    for m, (glyphs, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        if not glyphs:
            continue
        sites = packet["sites"] if crib[0] is None else [packet["sites"][crib[0]]]
        if glyphs[0] not in {reset[p] for p in sites}:
            return m
    return None


def new_solver():
    solver = Cadical300()
    solver.configure({"seed": SEED})
    return solver


class Deadline:
    def __init__(self, cpu, wall):
        self.cpu, self.wall = cpu, wall

    def check(self):
        if process_time() >= self.cpu or awake() >= self.wall:
            raise TimeoutError
