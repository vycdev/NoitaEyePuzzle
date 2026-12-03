"""Finite rank placement, orthomorphism completion, and withheld-cell queries."""

from dataclasses import dataclass
from time import process_time

from settings import ORDER
from rank_solver import cross_masks, difference_witness, mask_values, rotate, signed_components


class SearchLimit(Exception):
    """The available CPU or node budget cannot resolve this query."""


@dataclass
class Budget:
    deadline: float
    rank_limit: int
    cover_limit: int
    trail_limit: int
    rank: int = 0
    cover: int = 0
    trail: int = 0

    def visit(self, kind):
        count = getattr(self, kind) + 1
        setattr(self, kind, count)
        if count > getattr(self, f"{kind}_limit") or process_time() >= self.deadline:
            raise SearchLimit(kind)

    def usage(self):
        return {kind: getattr(self, kind) for kind in ("rank", "cover", "trail")}


def cardinality(mask):
    return bin(mask).count("1")


def make_partial(rows, ranks, p):
    table = {}
    seen_increment, seen_reduced = set(), set()
    for start, name, end in rows:
        d = (ranks[name] - start) % p
        y = (end - start) % p
        if d in table:
            assert table[d] == y
            continue
        z = (y - d) % p
        assert y not in seen_increment and z not in seen_reduced
        table[d] = y
        seen_increment.add(y)
        seen_reduced.add(z)
    return table


class Orthomorphism:
    """Search the exact cover of unused differences, increments and reduced outputs."""

    def __init__(self, p, fixed):
        self.p = p
        self.all_bits = (1 << p) - 1
        self.table = [-1] * p
        self.free_d = self.free_y = self.free_z = self.all_bits
        for d, y in fixed.items():
            self.put(d, y)

    def put(self, d, y):
        assert self.table[d] == -1
        z = (y - d) % self.p
        assert (self.free_y >> y) & (self.free_z >> z) & 1
        self.table[d] = y
        self.free_d ^= 1 << d
        self.free_y ^= 1 << y
        self.free_z ^= 1 << z

    def remove(self, d, y):
        self.table[d] = -1
        self.free_d ^= 1 << d
        self.free_y ^= 1 << y
        self.free_z ^= 1 << ((y - d) % self.p)

    def allowed(self, d):
        y = self.table[d]
        if y >= 0:
            return 1 << y
        return self.free_y & rotate(self.free_z, d, self.p)

    def complete(self, budget):
        """Return a full key or exhaust this exact-cover tree."""
        p = self.p
        budget.visit("cover")
        if not self.free_d:
            return tuple(self.table)

        best = p + 1
        chosen_d, chosen_z = None, None
        candidates = 0
        reach_y = reach_z = 0
        for d in mask_values(self.free_d):
            choices = self.allowed(d)
            if not choices:
                return None
            reach_y |= choices
            reach_z |= rotate(choices, (-d) % p, p)
            size = cardinality(choices)
            if size < best:
                chosen_d, candidates, best = d, choices, size
        if reach_y != self.free_y or reach_z != self.free_z:
            return None

        # A scarce reduced-output column can expose a dead end before a difference column.
        if best > 1:
            for z in mask_values(self.free_z):
                choices = self.free_d & rotate(self.free_y, (-z) % p, p)
                size = cardinality(choices)
                if size < best:
                    chosen_z, candidates, best = z, choices, size
                    if size == 1:
                        break
        if chosen_z is None:
            options = ((chosen_d, y) for y in mask_values(candidates))
        else:
            options = ((d, (d + chosen_z) % p) for d in mask_values(candidates))
        for d, y in options:
            self.put(d, y)
            try:
                solution = self.complete(budget)
            finally:
                self.remove(d, y)
            if solution is not None:
                return solution
        return None


class RankProblem:
    def __init__(self, rows, p=ORDER):
        self.rows = rows
        self.p = p
        self.graph, self.reason = signed_components(rows, p)
        self.forbidden = cross_masks(self.graph[2], p) if self.graph is not None else None

    def assignments(self, budget):
        if self.graph is None:
            return
        components, potentials, _ = self.graph
        p = self.p
        full = (1 << p) - 1
        offsets = {0: 0}

        def search(remaining):
            budget.visit("rank")
            if not remaining:
                ranks = {
                    name: (potentials[name] + offsets[i]) % p
                    for i, labels in enumerate(components) for name in labels
                }
                assert ranks[min(ranks)] == 0 and difference_witness(self.rows, ranks, p)
                yield ranks
                return

            best = p + 1
            for i in remaining:
                valid = full
                for j, offset in offsets.items():
                    valid &= ~rotate(self.forbidden[j, i], offset, p)
                if not valid:
                    return
                size = cardinality(valid)
                if size < best:
                    vertex, choices, best = i, valid, size
            later = tuple(i for i in remaining if i != vertex)
            for offset in mask_values(choices):
                offsets[vertex] = offset
                yield from search(later)
            del offsets[vertex]

        yield from search(tuple(range(1, len(components))))

    def find(self, budget, skip=None):
        """Find a legal key, optionally requiring a different observed rank vector."""
        for ranks in self.assignments(budget):
            if ranks == skip:
                continue
            table = Orthomorphism(self.p, make_partial(self.rows, ranks, self.p))
            key = table.complete(budget)
            if key is not None:
                return ranks, key
        return None

    def alternative_cell(self, budget, initial, names, expected):
        for ranks in self.assignments(budget):
            table = Orthomorphism(self.p, make_partial(self.rows, ranks, self.p))
            free_ranks = table.all_bits ^ sum(1 << rank for rank in ranks.values())
            reachable = relaxed_states(table, initial, names, ranks, free_ranks)
            if reachable[-1] == 1 << expected:
                continue
            witness = alternate_trail(table, initial, names, expected, ranks, free_ranks, budget)
            if witness is not None:
                return witness
        return None


def relaxed_states(table, initial, names, ranks, free_ranks):
    """Upper bound: release consistency between future uses and between future cells."""
    p = table.p
    states = 1 << initial
    result = []
    allowed = [table.allowed(d) for d in range(p)]
    for name in names:
        if states == table.all_bits and name not in ranks:
            result.append(states)
            continue
        mask = 1 << ranks[name] if name in ranks else free_ranks
        following = 0
        for start in mask_values(states):
            increments = 0
            for rank in mask_values(mask):
                increments |= allowed[(rank - start) % p]
            following |= rotate(increments, start, p)
            if following == table.all_bits:
                break
        states = following
        result.append(states)
    return result


def alternate_trail(table, initial, names, expected, training_ranks, free_ranks, budget):
    """Search the exact prefix paths and complete the table at a different endpoint."""
    p = table.p
    ranks = training_ranks.copy()

    def search(start, index, available):
        budget.visit("trail")
        if index == len(names):
            if start == expected:
                return None
            key = table.complete(budget)
            return (ranks.copy(), key) if key is not None else None

        name = names[index]
        new_name = name not in ranks
        choices = available if new_name else 1 << ranks[name]
        for rank in mask_values(choices):
            if new_name:
                ranks[name] = rank
            rest = available ^ (1 << rank) if new_name else available
            d = (rank - start) % p
            increments = table.allowed(d)
            if index == len(names) - 1:
                increments &= ~(1 << ((expected - start) % p))
            old = table.table[d]
            for y in mask_values(increments):
                if old < 0:
                    table.put(d, y)
                try:
                    witness = search((start + y) % p, index + 1, rest)
                finally:
                    if old < 0:
                        table.remove(d, y)
                if witness is not None:
                    return witness
        if new_name:
            del ranks[name]
        return None

    return search(initial, 0, free_ranks)


def extend_names(ranks, names, p):
    missing = sorted(set(names) - ranks.keys())
    free = sorted(set(range(p)) - set(ranks.values()))
    assert len(missing) <= len(free)
    return ranks | dict(zip(missing, free))


def forecast(chart, windows, witness):
    ranks, key = witness
    p = len(chart)
    glyphs = [None] * p
    for glyph, rank in enumerate(chart):
        glyphs[rank] = glyph
    all_names = [name for window in windows for name in window["names"]]
    ranks = extend_names(ranks, all_names, p)
    predictions = []
    for window in windows:
        start = chart[window["glyphs"][-1]]
        suffix = []
        for name in window["names"][len(window["glyphs"]) - 1:]:
            start = (start + key[(ranks[name] - start) % p]) % p
            suffix.append(glyphs[start])
        predictions.append(suffix)
    return predictions


def pack_witness(witness):
    ranks, key = witness
    return {"ranks": sorted(ranks.items()), "key": bytes(key).hex()}


def unpack_witness(record):
    return dict(record["ranks"]), tuple(bytes.fromhex(record["key"]))
