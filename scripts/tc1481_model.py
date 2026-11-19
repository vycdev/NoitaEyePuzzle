"""Exact shared-reset crib consistency for the L1249 card puzzle."""

import time

from ortools.sat.python import cp_model

A27 = "abcdefghijklmnopqrstuvwxyz "
# Positions within the increasing list of moved sites. Sentinel entries
# are fixed points outside the physical deck.
SHAPES = (
    ((0, 1, 2, 3), 0),
    ((1, 2, 0, 3), 3), ((2, 0, 1, 3), 3),
    ((1, 0, 3, 2), 4), ((2, 3, 0, 1), 4), ((3, 2, 1, 0), 4),
)


class Contradiction(ValueError):
    pass


class Chart:
    """A trie of observed glyph prefixes, with a single root (the reset)."""

    def __init__(self, messages, known, n, alphabet):
        self.edges = [{}]
        self.fixed = {}
        self.messages = messages
        self.known = known
        if len(known) != len(messages) or not 1 <= alphabet <= n:
            raise ValueError("Invalid message constraints or alphabet")
        for message, fixed in zip(messages, known, strict=True):
            if not message or len(message) != len(fixed):
                raise ValueError("Expected a nonempty, aligned glyph and crib row")
            state = 0
            for g, a in zip(message, fixed, strict=True):
                if not 0 <= g < n or (a is not None and not 0 <= a < alphabet):
                    raise ValueError("Glyph or letter outside its alphabet")
                if a is not None:
                    previous = self.fixed.setdefault((state, g), a)
                    if previous != a:
                        raise Contradiction("shared ciphertext prefix fixes incompatible letters")
                child = self.edges[state].get(g)
                if child is None:
                    child = len(self.edges)
                    self.edges[state][g] = child
                    self.edges.append({})
                state = child

        self.slots = [{} for _ in self.edges]
        slot_count = 0
        for state in range(len(self.edges) - 1, -1, -1):
            needed = set(self.edges[state])
            for child in self.edges[state].values():
                needed.update(self.slots[child])
            for g in sorted(needed):
                self.slots[state][g] = slot_count
                slot_count += 1
        self.parents = list(range(slot_count))
        self.arcs = [
            (self.slots[state][g], self.slots[state][emitted], output)
            for state, edges in enumerate(self.edges)
            for emitted, child in edges.items()
            for g, output in self.slots[child].items()
        ]
        self.close()

    def find(self, x):
        while self.parents[x] != x:
            self.parents[x] = self.parents[self.parents[x]]
            x = self.parents[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        self.parents[max(a, b)] = min(a, b)
        return True

    def close(self):
        # Injective readers imply that whenever two emitted cards have the
        # same slot, their letters and their forward/inverse actions coincide.
        self.fixed_slots = {}
        for (state, g), a in self.fixed.items():
            x = self.slots[state][g]
            self.union(x, self.fixed_slots.setdefault(a, x))
        while True:
            named = {self.find(x) for x in self.fixed_slots.values()}
            if len(named) != len(self.fixed_slots):
                raise Contradiction("distinct known letters require one slot")
            for slots in self.slots:
                if len({self.find(x) for x in slots.values()}) != len(slots):
                    raise Contradiction("distinct glyphs require one slot in the same chart")
            forward, backward = {}, {}
            changed = False
            for x, r, y in self.arcs:
                x, r, y = self.find(x), self.find(r), self.find(y)
                changed |= self.union(y, forward.setdefault((x, r), y))
                changed |= self.union(x, backward.setdefault((y, r), x))
            if not changed:
                break
        self.arcs = sorted({tuple(map(self.find, arc)) for arc in self.arcs})
        self.reads = list(dict.fromkeys(
            self.find(self.slots[state][g])
            for state, edges in enumerate(self.edges) for g in edges
        ))


class Puzzle:
    def __init__(self, chart, n, alphabet, fixed_key=None):
        self.chart = chart
        self.n = n
        self.model = cp_model.CpModel()
        self.reader = [self.slot(f"reader{a}") for a in range(alphabet)]
        self.model.add_all_different(self.reader)
        self.rows = [self.sparse_row(a) for a in range(alphabet)]
        self.variables = {
            x: self.slot(f"position{x}")
            for x in sorted({chart.find(x) for x in range(len(chart.parents))})
        }
        self.reset = {g: self.position(x) for g, x in chart.slots[0].items()}
        self.model.add_all_different(list(self.reset.values()))
        # Rotate the entire legal key, if it is being searched, to fix a site.
        if fixed_key is None:
            self.model.add(self.reset[min(self.reset)] == 0)

        self.names = {chart.find(x): a for a, x in chart.fixed_slots.items()}
        anchored = sorted(self.names.values())
        ordered = anchored + sorted(set(range(alphabet)) - set(anchored))
        largest = len(anchored)-1
        for r in chart.reads:
            if r in self.names:
                self.model.add(self.variables[r] == self.reader[self.names[r]])
                continue
            name_order = self.model.new_int_var(0, alphabet-1, f"name_order{r}")
            if fixed_key is None and len(anchored) < alphabet:
                self.model.add(name_order <= largest+1)
                limit = self.model.new_int_var(len(anchored)-1, alphabet-1, f"name_max{r}")
                self.model.add_max_equality(limit, [largest, name_order])
                largest = limit
            self.names[r] = name_order
            self.model.add_element(name_order, [self.reader[a] for a in ordered], self.variables[r])

        action_rows = {}
        for x, r, y in chart.arcs:
            if r not in action_rows:
                a = self.names[r]
                if isinstance(a, int):
                    action_rows[r] = self.rows[a]
                else:
                    row = [self.model.new_int_var(0, n, f"action{r}_{i}") for i in range(8)]
                    for i, target in enumerate(row):
                        self.model.add_element(a, [self.rows[a][i] for a in ordered], target)
                    action_rows[r] = row
            self.add_transport(self.variables[x], self.variables[y], action_rows[r], f"{x}_{r}_{y}")
        if fixed_key is not None:
            self.bind_key(fixed_key)

    def slot(self, name):
        return self.model.new_int_var(0, self.n-1, name)

    def position(self, x):
        return self.variables[self.chart.find(x)]

    def sparse_row(self, letter):
        n = self.n
        sites = [self.model.new_int_var(0, n, f"site{letter}_{i}") for i in range(4)]
        dest = [self.model.new_int_var(0, n, f"dest{letter}_{i}") for i in range(4)]
        order = [self.model.new_int_var(0, 3, f"order{letter}_{i}") for i in range(4)]
        active = [self.model.new_bool_var(f"active{letter}_{i}") for i in range(4)]
        self.model.add_allowed_assignments(
            order+active,
            [(*shape, *(int(i < count) for i in range(4))) for shape, count in SHAPES],
        )
        for i, (s, d, j, on) in enumerate(zip(sites, dest, order, active, strict=True)):
            self.model.add(s < n).only_enforce_if(on)
            self.model.add(s == n).only_enforce_if(~on)
            self.model.add_element(j, sites, d)
            if i:
                self.model.add(sites[i-1] < s).only_enforce_if(on)
        return sites+dest

    def add_transport(self, before, after, row, label):
        rotated = self.slot(f"rotate{label}")
        wrap = self.model.new_bool_var(f"wrap{label}")
        self.model.add(rotated == before+1-self.n*wrap)
        hits = []
        for i, (s, d) in enumerate(zip(row[:4], row[4:], strict=True)):
            hit = self.model.new_bool_var(f"hit{label}_{i}")
            self.model.add(rotated == s).only_enforce_if(hit)
            self.model.add(rotated != s).only_enforce_if(~hit)
            self.model.add(after == d).only_enforce_if(hit)
            hits.append(hit)
        self.model.add(after == rotated).only_enforce_if([~hit for hit in hits])

    def bind_key(self, key):
        for g, x in self.reset.items():
            self.model.add(x == key["deck"].index(g))
        for r, value in zip(self.reader, key["readers"], strict=True):
            self.model.add(r == value)
        for row, push in zip(self.rows, key["moves"], strict=True):
            sites = [s for s, d in enumerate(push) if s != d]
            values = (sites+[self.n]*(4-len(sites)) +
                      [push[s] for s in sites]+[self.n]*(4-len(sites)))
            for x, value in zip(row, values, strict=True):
                self.model.add(x == value)

    def replay(self, solver):
        """Read a synthetic witness and independently decode/re-emit it."""
        deck = [None]*self.n
        for g, x in self.reset.items():
            s = solver.value(x)
            assert deck[s] is None
            deck[s] = g
        spare = iter(sorted(set(range(self.n))-set(self.reset)))
        deck = [next(spare) if g is None else g for g in deck]
        readers = [solver.value(x) for x in self.reader]
        assert len(set(readers)) == len(readers)
        inverse = {r: a for a, r in enumerate(readers)}
        moves = []
        for row in self.rows:
            push = list(range(self.n))
            for s, d in zip(row[:4], row[4:], strict=True):
                a, b = solver.value(s), solver.value(d)
                if a < self.n:
                    push[a] = b
            assert is_l1249(push)
            moves.append(push)
        for cipher, fixed in zip(self.chart.messages, self.chart.known, strict=True):
            position = [deck.index(g) for g in range(self.n)]
            for g, expected in zip(cipher, fixed, strict=True):
                a = inverse[position[g]]
                assert expected is None or expected == a
                position = [moves[a][(s+1) % self.n] for s in position]


def is_l1249(push):
    n = len(push)
    if sorted(push) != list(range(n)):
        return False
    moved = [s for s, d in enumerate(push) if s != d]
    if len(moved) in (0, 3):
        return True
    return len(moved) == 4 and all(push[push[s]] == s for s in moved)


def solve(messages, known, n, alphabet, cap, eye=False, fixed_key=None, profile="default"):
    if eye and fixed_key is not None:
        raise ValueError("Eye verdicts cannot use a supplied key")
    started = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    try:
        chart = Chart(messages, known, n, alphabet)
    except Contradiction as exc:
        return {"verdict": "REFUTED", "proof": str(exc)}
    puzzle = Puzzle(chart, n, alphabet, fixed_key)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1481
    if profile == "lean":
        solver.parameters.cp_model_probing_level = 0
        solver.parameters.cp_model_use_sat_presolve = False
        solver.parameters.linearization_level = 0
        solver.parameters.symmetry_level = 0
        solver.parameters.max_presolve_iterations = 2
    elif profile != "default":
        raise ValueError("Unknown CP-SAT profile")
    built_in = time.clock_gettime(time.CLOCK_UPTIME_RAW) - started
    left = cap - built_in
    if left <= 0:
        return dict(verdict="TIMEOUT", proof="model build used the solver deadline",
                    model_awake_seconds=round(built_in, 4))
    solver.parameters.max_time_in_seconds = left
    status = solver.solve(puzzle.model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(solver.solution_info())
    sat = status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    if sat and not eye:
        puzzle.replay(solver)
    return dict(
        verdict="NOT REFUTED" if sat else "REFUTED" if status == cp_model.INFEASIBLE else "TIMEOUT",
        proof="CP-SAT", conflicts=solver.num_conflicts, branches=solver.num_branches,
        model_awake_seconds=round(built_in, 4), variables=len(puzzle.model.proto.variables),
        constraints=len(puzzle.model.proto.constraints),
    )
