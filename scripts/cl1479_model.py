"""Exact local consistency of a Noita puzzle crib under fixed card moves."""
from collections import defaultdict
from itertools import permutations
import random

from ortools.sat.python import cp_model

L1249 = "L1249"
W4 = "W4"
FREE = "free"
A27 = "abcdefghijklmnopqrstuvwxyz "
SHAPES = {
    L1249: (
        ((0, 1, 2, 3), 0),
        ((1, 2, 0, 3), 3), ((2, 0, 1, 3), 3),
        ((1, 0, 3, 2), 4), ((2, 3, 0, 1), 4), ((3, 2, 1, 0), 4),
    ),
    W4: tuple((row, size) for size in (0, 2, 3, 4)
              for perm in permutations(range(size))
              if all(i != v for i, v in enumerate(perm))
              for row in (perm + tuple(range(size, 4)),)),
}


def pattern(row):
    labels = {}
    return tuple(labels.setdefault(value, len(labels)) for value in row)


def relabel_agrees(copies):
    return all(pattern(row) == pattern(copies[0]) for row in copies)


def transport(deck, push):
    shifted = deck[-1:] + deck[:-1]
    result = list(shifted)
    for site, dest in enumerate(push):
        result[dest] = shifted[site]
    return result


def emit(plain, deck, readers, moves):
    cipher = []
    for a in plain:
        cipher.append(deck[readers[a]])
        deck = transport(deck, moves[a])
    return cipher


def one_letter(glyphs, n, law):
    glyphs = pattern(glyphs)
    zero_count = glyphs.count(0)
    if zero_count == 1:
        candidate = len(glyphs) if len(set(glyphs)) == len(glyphs) else 0
    else:
        candidate = glyphs.index(0, 1)
        if any(g != t % candidate for t, g in enumerate(glyphs)):
            return False
    if not candidate or candidate > n:
        return False
    if candidate != n - 1 or law != L1249:
        return True
    # Every L1249 perturbation is even. An (n-1)-cycle with one fixed
    # point has the opposite parity to the n-cycle being perturbed.
    return len(glyphs) == n - 1 and zero_count == 1


class Puzzle:
    def __init__(self, glyphs, n, law, plain, size):
        self.model = cp_model.CpModel()
        self.n = n
        self.length = len(glyphs)
        self.glyphs = pattern(glyphs)
        self.law = law
        self.size = size
        self.readers = [self.slot(f"r{a}") for a in range(size)]
        self.model.add_all_different(self.readers)
        self.model.add(self.readers[0] == 0)
        self.plain = plain
        if plain is None:
            self.plain = [0] + [self.integer(0, size-1, f"a{t}")
                                for t in range(1, self.length)]
            # Letter indices follow first appearance, breaking name symmetry.
            largest = 0
            for t, letter in enumerate(self.plain[1:], 1):
                self.model.add(letter <= largest + 1)
                new = self.integer(0, min(t, size-1), f"max{t}")
                self.model.add_max_equality(new, [largest, letter])
                largest = new

        if law == FREE:
            self.moves = [self.free_row(a) for a in range(size)]
        else:
            self.moves = [self.sparse_row(a) for a in range(size)]
        self.build_trajectories()

    def integer(self, lo, hi, name):
        return self.model.new_int_var(lo, hi, name)

    def slot(self, name):
        return self.integer(0, self.n-1, name)

    def sparse_row(self, letter):
        # List the moved sites in increasing order, then sentinel padding.
        n = self.n
        sites = [self.integer(0, n, f"s{letter}_{i}") for i in range(4)]
        destinations = [self.integer(0, n, f"d{letter}_{i}") for i in range(4)]
        turn = [self.integer(0, 3, f"p{letter}_{i}") for i in range(4)]
        active = [self.model.new_bool_var(f"m{letter}_{i}") for i in range(4)]
        for i, (s, d, ix, on) in enumerate(zip(sites, destinations, turn, active)):
            self.model.add(s < n).only_enforce_if(on)
            self.model.add(s == n).only_enforce_if(~on)
            self.model.add_element(ix, sites, d)
            if i:
                self.model.add(sites[i-1] < s).only_enforce_if(on)
                self.model.add_implication(on, active[i-1])
        self.model.add_allowed_assignments(
            turn + active,
            [(*row, *(int(i < count) for i in range(4)))
             for row, count in SHAPES[self.law]],
        )
        return sites + destinations

    def free_row(self, letter):
        row = [self.slot(f"u{letter}_{s}") for s in range(self.n)]
        self.model.add_all_different(row)
        return row

    def at_clock(self, t):
        a = self.plain[t]
        if type(a) is int:
            return self.readers[a], self.moves[a]
        reader = self.slot(f"read{t}")
        self.model.add_element(a, self.readers, reader)
        width = len(self.moves[0])
        row = [self.integer(0, self.n - int(self.law == FREE), f"move{t}_{i}")
               for i in range(width)]
        for i, site in enumerate(row):
            self.model.add_element(a, [move[i] for move in self.moves], site)
        return reader, row

    def advance(self, before, after, row, name):
        n = self.n
        if self.law == FREE:
            self.model.add_element(before, row, after)
            return
        rotated = self.slot(f"rot{name}")
        wrap = self.model.new_bool_var(f"wrap{name}")
        self.model.add(rotated == before + 1 - n * wrap)
        matches = []
        for i, (site, dest) in enumerate(zip(row[:4], row[4:])):
            hit = self.model.new_bool_var(f"hit{name}_{i}")
            self.model.add(rotated == site).only_enforce_if(hit)
            self.model.add(rotated != site).only_enforce_if(~hit)
            self.model.add(after == dest).only_enforce_if(hit)
            matches.append(hit)
        self.model.add(after == rotated).only_enforce_if([~hit for hit in matches])

    def build_trajectories(self):
        appearances = defaultdict(list)
        for t, g in enumerate(self.glyphs):
            appearances[g].append(t)
        # An anchor lets us enforce all-card distinctness while tracing each
        # observed card only between its outermost observations and the anchor.
        anchor = min(range(self.length), key=lambda ref: sum(
            max(times[-1], ref) - min(times[0], ref) for times in appearances.values()))
        clocks = [self.at_clock(t) for t in range(self.length)]
        by_time = [[] for _ in clocks]
        self.traces = {}
        for g, times in appearances.items():
            lo, hi = min(times[0], anchor), max(times[-1], anchor)
            slots = {t: self.slot(f"x{g}_{t}") for t in range(lo, hi+1)}
            self.traces[g] = slots
            for t, slot in slots.items():
                by_time[t].append(slot)
                if t in times:
                    self.model.add(slot == clocks[t][0])
                if t < hi:
                    self.advance(slot, slots[t+1], clocks[t][1], f"{g}_{t}")
        # At the anchor this is necessary and sufficient to extend the tracks
        # to an entire permutation deck. Other clocks are redundant propagation.
        for slots in by_time:
            if len(slots) > 1:
                self.model.add_all_different(slots)

    def check_replay(self, solver):
        """Internal consistency assertion without returning a witness."""
        values = lambda row: [solver.value(x) for x in row]
        readers = values(self.readers)
        plain = [a if type(a) is int else solver.value(a) for a in self.plain]
        if self.law == FREE:
            moves = []
            for row in self.moves:
                push = values(row)
                moves.append([push[(i-1) % self.n] for i in range(self.n)])
        else:
            moves = []
            for row in self.moves:
                endpoints = values(row)
                push = list(range(self.n))
                for site, dest in zip(endpoints[:4], endpoints[4:]):
                    if site < self.n:
                        push[site] = dest
                assert sorted(push) == list(range(self.n))
                assert cycle_shape(push) in (
                    ((), (3,), (2, 2)) if self.law == L1249
                    else ((), (2,), (3,), (2, 2), (4,)))
                moves.append(push)

        # Reconstruct the first deck from the common anchor for synthetic
        # controls only. The Eye process never enters this method.
        anchor = next(t for t in range(self.length)
                      if all(t in slots for slots in self.traces.values()))
        deck = [-1] * self.n
        for glyph, slots in self.traces.items():
            site = solver.value(slots[anchor])
            assert deck[site] < 0
            deck[site] = glyph
        spare = iter(range(len(self.traces), self.n))
        deck = [next(spare) if g < 0 else g for g in deck]
        for a in reversed(plain[:anchor]):
            deck = [deck[moves[a][(i+1) % self.n]] for i in range(self.n)]
        assert tuple(emit(plain, deck, readers, moves)) == self.glyphs


def cycle_shape(move):
    seen = set()
    sizes = []
    for j in range(len(move)):
        n = 0
        while j not in seen:
            seen.add(j)
            j = move[j]
            n += 1
        if n > 1:
            sizes.append(n)
    return tuple(sorted(sizes))


def given_moves(glyphs, plain, n, supports):
    """Try a fixed row draw via components of the reader permutation constraints."""
    size = len(set(plain))
    histories = []
    row = list(range(n))
    for a in plain:
        histories.append(row)
        shifted = row[-1:] + row[:-1]
        row = shifted.copy()
        for site, dest in supports[a]:
            row[dest] = shifted[site]

    first = {}
    edges = [[] for _ in range(size)]
    observed = [[] for _ in range(size)]
    for t, (a, g) in enumerate(zip(plain, glyphs)):
        u = first.setdefault(g, t)
        if u == t:
            observed[a].append(histories[t])
            continue
        edges[plain[u]].append((a, histories[u], histories[t]))
        if plain[u] != a:
            edges[a].append((plain[u], histories[t], histories[u]))

    options, seen = [], set()
    for root in sorted(range(size), key=lambda a: -len(edges[a])):
        if root in seen:
            continue
        queue = [root]
        seen.add(root)
        constraints = []
        for a in queue:
            for b, forward, backward in edges[a]:
                pullback = [0]*n
                for i, j in enumerate(backward):
                    pullback[j] = i
                constraints.append((a, b, [pullback[i] for i in forward]))
                if b not in seen:
                    queue.append(b)
                    seen.add(b)
        group = []
        for r in range(n):
            assignment = {root: r}
            for a, b, mapping in constraints:
                target = mapping[assignment[a]]
                if assignment.setdefault(b, target) != target:
                    break
            else:
                if len(set(assignment.values())) != len(assignment):
                    continue
                source_slots = [history[r] for a, r in assignment.items()
                                for history in observed[a]]
                if len(set(source_slots)) == len(source_slots):
                    group.append((sum(1 << r for r in assignment.values()),
                                  sum(1 << s for s in source_slots), assignment))
        if not group:
            return None
        options.append(group)

    options.sort(key=len)
    readers = {}
    nodes = 0

    def extend(i, occupied, cards):
        nonlocal nodes
        if i == len(options):
            return True
        for r, g, assignment in options[i]:
            nodes += 1
            if nodes > 4000:
                return False
            if not (r & occupied or g & cards) and extend(i+1, occupied | r, cards | g):
                readers.update(assignment)
                return True
        return False

    if not extend(0, 0, 0):
        return None
    deck = [-1]*n
    for g, t in first.items():
        deck[histories[t][readers[plain[t]]]] = g
    spare = iter(range(len(first), n))
    deck = [g if g >= 0 else next(spare) for g in deck]
    full = []
    for support in supports:
        row = list(range(n))
        for a, b in support:
            row[a] = b
        full.append(row)
    assert tuple(emit(plain, deck, readers, full)) == glyphs
    return True


def fast_witness(glyphs, plain, n):
    """A bounded constructive shortcut. Failure falls through to exact CP-SAT."""
    glyphs = pattern(glyphs)
    size = len(set(plain))
    rng = random.Random(147901)
    empty = [()] * size
    if given_moves(glyphs, plain, n, empty):
        return True
    # Longer windows usually need only a few active short moves. A blend of
    # three-cycles and two swaps varies sparse row locations before CP search.
    for draw in range(160):
        rows = []
        for _ in range(size):
            if draw < 40 and rng.randrange(2) == 0:
                rows.append(())
            elif rng.randrange(4) == 0:
                a, b, c = rng.sample(range(n), 3)
                rows.append(((a, b), (b, c), (c, a)))
            else:
                a, b, c, d = rng.sample(range(n), 4)
                rows.append(((a, b), (b, a), (c, d), (d, c)))
        if given_moves(glyphs, plain, n, rows):
            return True
    return False


def solve(glyphs, law, n, cap, crib=None, size=None, replay=False, shortcuts=True):
    if crib is not None:
        crib = pattern(crib)
        size = len(set(crib))
    if size == 1:
        return dict(verdict="SAT" if one_letter(glyphs, n, law) else "UNSAT",
                    method="one-letter orbit", conflicts=0, branches=0)
    if size > n or len(set(glyphs)) > n:
        return dict(verdict="UNSAT", method="card count", conflicts=0, branches=0)
    if shortcuts and crib is not None:
        from rm1478_pilot import closure
        contradiction = closure([glyphs], {(0,t):a for t,a in enumerate(crib)}, n)
        if contradiction:
            return dict(verdict="UNSAT", method=f"copy-chart closure: {contradiction}",
                        conflicts=0, branches=0)
        if law in (L1249, W4) and n >= 7 and fast_witness(glyphs, crib, n):
            return dict(verdict="SAT", method="verified row-draw witness", conflicts=0, branches=0)
    puzzle = Puzzle(glyphs, n, law, crib, size)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = cap
    solver.parameters.random_seed = 1479
    status = solver.solve(puzzle.model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.solution_info())
    sat = status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    if sat and replay:
        puzzle.check_replay(solver)
    return dict(verdict="SAT" if sat else "UNSAT" if status == cp_model.INFEASIBLE else "TIMEOUT",
                method="CP-SAT", conflicts=solver.num_conflicts, branches=solver.num_branches)
