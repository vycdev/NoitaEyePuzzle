"""Exact Separator16 with variable reader sites and a known space site."""
from collections import defaultdict
from itertools import combinations

from cm1959_model import Contradiction, ImpossibleCrib, move_domains, pin_card, trie_crib
from mf1956_model import Formula, Separator, Solver, decode_root, opening_tree


def crib_geometry(cells, labels, space):
    """Record observations in coordinates relative to the preceding space."""
    anchors = {-1: (-1, 0)}
    boards = defaultdict(list)
    edges = {}
    for i, (parent, glyph) in enumerate(cells):
        if i not in labels:
            continue
        board, offset = anchors[parent]
        label = labels[i]
        boards[board].append((label, offset, glyph))
        if label == space:
            anchors[i] = (i, 0)
            edges[i] = board, offset + 1
        else:
            anchors[i] = board, offset + 1
    return boards, edges


def crib_sites(case, boards):
    n, count, space_site = (case[k] for k in ("n", "reader_count", "space_site"))
    neighbors = defaultdict(set)
    for row in boards.values():
        for (a, x, g), (b, y, h) in combinations(row, 2):
            if g == h:
                delta = (x - y) % n
                neighbors[a].add((b, delta))
                neighbors[b].add((a, -delta % n))
    origin, delta = {}, {}
    for start in (count - 1, *range(count - 1)):
        if start in origin:
            continue
        origin[start], delta[start] = start, 0
        pending = [start]
        while pending:
            a = pending.pop()
            for b, difference in neighbors[a]:
                offset = (delta[a] + difference) % n
                if b not in origin:
                    origin[b], delta[b] = start, offset
                    pending.append(b)
                elif offset != delta[b]:
                    raise Contradiction("Incompatible cyclic reader offsets")
    fixed = {count - 1: space_site}
    if "pinned_sites" in case:
        fixed.update(enumerate(case["pinned_sites"]))
    anchors = {}
    for label, pos in fixed.items():
        base = (pos - delta[label]) % n
        if anchors.setdefault(origin[label], base) != base:
            raise Contradiction("Pinned reader conflicts with crib offsets")
    domains = [
        {((anchors[origin[a]] + delta[a]) % n)} if origin[a] in anchors else set(range(n))
        for a in range(count)
    ]
    fixed_slots = {next(iter(row)) for row in domains if len(row) == 1}
    if len(fixed_slots) != sum(len(row) == 1 for row in domains):
        raise Contradiction("Two labelled readers forced to the same site")
    for row in domains:
        if len(row) > 1:
            row.difference_update(fixed_slots)
    fixed_boards = defaultdict(dict)
    for i, row in boards.items():
        for a, offset, glyph in row:
            if len(domains[a]) == 1:
                pin_card(fixed_boards[i], (next(iter(domains[a])) + offset) % n, glyph)
    return domains, origin, delta, fixed_boards


class JointSeparator(Separator):
    """Share the archived move encoding and complete every relaxed key physically."""

    def __init__(self, case, geometry, preparation):
        self.n = n = case["n"]
        self.width = case["width"]
        self.space = space = case["reader_count"] - 1
        self.space_site = case["space_site"]
        self.bits = (n - 1).bit_length()
        self.cells, self.paths, internal, self.labels, self.crib_boards, self.edges = geometry
        domains, origin, delta, fixed_boards, self.move_domains = preparation
        self.absent = tuple(a for a in range(space) if a not in set(self.labels.values()))
        self.solver = Solver(name="cadical195")
        self.f = f = Formula(self.solver)
        self.site = self.add_sites(domains, origin, delta, "pinned_sites" not in case)
        self.moves = self.add_move_domains()
        self.root = self.new_deck()
        self.reset_map = []
        for bits in self.root:
            row = {glyph: f.new() for glyph in range(n)}
            self.reset_map.append(row)
            f.exactly_one(list(row.values()))
            for glyph, var in row.items():
                self.require_glyph(var, bits, glyph)
        for glyph in range(n):
            f.exactly_one([row[glyph] for row in self.reset_map])

        self.hits = []
        self.transitions = []
        self.grounded = defaultdict(set)
        decks = {-1: self.root}
        for i, (parent, glyph) in enumerate(self.cells):
            deck = decks[parent]
            known = self.labels.get(i)
            if known is None:
                hits = {p: f.new() for p in range(n) if p in self.bank}
                f.exactly_one(list(hits.values()))
                for p, hit in hits.items():
                    f.add([-hit, self.bank[p]])
            else:
                hits = self.site[known]
            self.hits.append(hits)
            for p, hit in hits.items():
                self.require_glyph(hit, deck[p], glyph)
            if i not in internal:
                continue
            base = deck[1:] + deck[:1]
            if known is not None and known != space:
                decks[i] = base
            else:
                trigger = hits[self.space_site]
                out = self.add_advance(base, trigger)
                self.transitions.append((i, trigger, base, out))
                decks[i] = out
                if known == space or n <= 17:
                    for dest, row in enumerate(self.moves):
                        for source, flag in row.items():
                            if source != dest and flag is not None:
                                guards = [-flag] if known == space else [-trigger, -flag]
                                f.equal_bits(base[source], out[dest], guards)
                                self.grounded[dest, source].add(i)
        for i, known_cards in fixed_boards.items():
            if i in decks:
                for p, glyph in known_cards.items():
                    for digit, bit in enumerate(decks[i][p]):
                        f.add([bit if glyph >> digit & 1 else -bit])

        self.add_crib_relations()
        self.add_suffix_relations()
        self.solver.set_phases([row[d] for d, row in enumerate(self.moves)
                                if row.get(d) is not None])

    def add_sites(self, domains, origin, delta, order_absent):
        f = self.f
        site = [{p: f.new() for p in sorted(row)} for row in domains]
        for row in site:
            f.exactly_one(list(row.values()))
        self.bank = {}
        self.anonymous_at = {}
        for p in range(self.n):
            options = [row[p] for row in site if p in row]
            if not options:
                continue
            occupied = self.bank[p] = f.new()
            f.cardinality(options, 1, equals=False)
            f.add([-occupied, *options])
            for lit in options:
                f.add([-lit, occupied])
            anonymous = [site[a][p] for a in self.absent if p in site[a]]
            flag = self.anonymous_at[p] = f.new()
            f.add([-flag, *anonymous])
            for lit in anonymous:
                f.add([-lit, flag])
        for a, start in origin.items():
            if a == start:
                continue
            for p, lit in site[start].items():
                target = site[a].get((p + delta[a]) % self.n)
                f.add([-lit, target] if target is not None else [-lit])
        if order_absent:
            for a, b in zip(self.absent, self.absent[1:]):
                for p, left in site[a].items():
                    for q, right in site[b].items():
                        if p >= q:
                            f.add([-left, -right])
        return site

    def add_move_domains(self):
        domains = self.move_domains
        fixed = [(d, next(iter(row))) for d, row in enumerate(domains) if len(row) == 1]
        moves = self.add_move(fixed)
        for d, row in enumerate(moves):
            for source in set(row) - domains[d]:
                var = row.pop(source)
                if var is None:
                    raise Contradiction("Exact width conflicts with fixed crib wires")
                self.f.add([-var])
        return moves

    def position_relation(self, left, right, shift, equal, guards=()):
        """If all guards are false, compare two selected positions after rotation."""
        for p, a in left.items():
            b = right.get((p + shift) % self.n)
            if b is None and not equal:
                continue
            if b is None:
                self.f.add([*guards, -a])
            elif equal:
                if a != b:
                    self.f.add([*guards, -a, b])
            else:
                self.f.add([*guards, -a, -b])

    def add_crib_relations(self):
        # Same-board comparisons and sparse-support consequences along known moves.
        n = self.n
        emitted = set()
        for board, rows in self.crib_boards.items():
            for (a, x, g), (b, y, h) in combinations(rows, 2):
                if g == h:  # Already enforced by the cyclic offset closure.
                    continue
                relation = a, b, (x - y) % n
                if relation not in emitted:
                    self.position_relation(self.site[a], self.site[b], x - y, False)
                    emitted.add(relation)
            cursor, rotations = board, []
            while cursor in self.edges and len(rotations) < 4:
                cursor, shift = self.edges[cursor]
                rotations.insert(0, shift)
                elapsed = sum(rotations)
                for a, x, g in self.crib_boards[cursor]:
                    for b, y, h in rows:
                        # If none of these diagonal arcs is changed, this glyph
                        # follows ordinary rotation through the whole interval.
                        for p, left in self.site[a].items():
                            expected = self.site[b].get((p + x - elapsed - y) % n)
                            if expected is None and g != h:
                                continue
                            if g == h and expected == left:
                                continue
                            guards = []
                            q = p + x
                            for distance in rotations:
                                q = (q - distance) % n
                                move = self.moves[q]
                                if q not in move:
                                    break
                                if move[q] is not None:
                                    guards.append(-move[q])
                            else:
                                clause = [-left, *dict.fromkeys(guards)]
                                if expected is not None:
                                    clause.append(expected if g == h else -expected)
                                self.f.add(clause)
                        if len(rotations) == 1 and g == h:
                            for p, left in self.site[a].items():
                                source = (p + x - shift) % n
                                for q, right in self.site[b].items():
                                    dest = (q + y) % n
                                    move = self.moves[dest]
                                    if source not in move:
                                        self.f.add([-left, -right])
                                    elif move[source] is not None:
                                        self.f.add([-left, -right, move[source]])

    def add_suffix_relations(self):
        emitted = set()
        s = self.space_site
        for path in self.paths:
            for t, i in enumerate(path):
                for end in range(t + 1, min(len(path), t + 5)):
                    j = path[end]
                    if j in self.labels or (i, j) in emitted:
                        continue
                    segment = path[t:end]
                    if any(self.labels.get(v) == self.space for v in segment):
                        continue
                    emitted.add((i, j))
                    guards = [self.hits[v][s] for v in segment if v not in self.labels and s in self.hits[v]]
                    same = self.cells[i][1] == self.cells[j][1]
                    self.position_relation(self.hits[i], self.hits[j], t - end, same, guards)

    def extract(self, model):
        reset = decode_root(self.reset_map, model)
        move = [next(s for s, var in row.items() if var is None or model[var]) for row in self.moves]
        sites = [next(p for p, lit in row.items() if model[lit]) for row in self.site]
        by_site = {p: a for a, p in enumerate(sites)}
        labels = [by_site[next(p for p, lit in row.items() if model[lit])] for row in self.hits]
        return reset, move, [[labels[i] for i in path] for path in self.paths], sites

    def block_joint_key(self, reset, move, sites):
        self.f.add(
            [-row[glyph] for row, glyph in zip(self.reset_map, reset, strict=True)]
            + [-row[src] for row, src in zip(self.moves, move, strict=True) if row[src] is not None]
            + [-row[p] for row, p in zip(self.site, sites, strict=True)]
        )

    def block_replay(self, plain):
        """Require a named mismatch or a changed partition of unnamed reads."""
        labels = {i: a for path, line in zip(self.paths, plain, strict=True)
                  for i, a in zip(path, line, strict=True)}
        first = {}
        differences = []
        for i, a in labels.items():
            if i in self.labels:
                continue
            if a not in self.absent:
                diff = self.f.new()
                for p, hit in self.hits[i].items():
                    if p in self.site[a]:
                        self.f.add([-diff, -hit, -self.site[a][p]])
            elif a not in first:
                first[a] = i
                diff = self.f.new()
                for p, hit in self.hits[i].items():
                    self.f.add([-diff, -hit, -self.anonymous_at[p]])
            else:
                diff = self.mismatch_flag(i, first[a], False)
            differences.append(diff)
        for i, j in combinations(first.values(), 2):
            differences.append(self.mismatch_flag(i, j, True))
        self.f.add(differences)

    def mismatch_flag(self, i, j, equal):
        flag = self.f.new()
        self.position_relation(self.hits[i], self.hits[j], 0, equal, [-flag])
        return flag

    def shape(self):
        return dict(**super().shape(), known_cells=len(self.labels), known_space_edges=len(self.edges),
                    reader_domains=[len(row) for row in self.site], absent_letters=list(self.absent),
                    crib_move_pairs=sum(map(len, self.moves)), engine="joint-lazy-move")


def build(case):
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(dict(case, move=[]), fixed, edges)
        return JointSeparator(case, (cells, paths, internal, labels, boards, edges),
                              (domains, origin, delta, fixed, moves))
    except Contradiction as error:
        return ImpossibleCrib(error)


def next_key(model, progress=lambda: None, observe=lambda: None):
    while True:
        progress()
        model.solver.conf_budget(1000)
        possible = model.solver.solve_limited()
        if possible is None:
            continue
        if not possible:
            return None
        assignment = bytearray(v > 0 for v in [0, *model.solver.get_model()])
        q, move, plain, sites = model.extract(assignment)
        if not model.complete(assignment, move):
            return dict(q=q, separator_row=move, plaintext=plain, sites=sites)
        observe()
