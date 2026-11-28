"""CP-SAT location model for the Separator16 practice-deck puzzle."""
from collections import Counter
from itertools import chain

from ortools.sat.python import cp_model

from cp2001_data import decode

PARAMETERS = dict(num_workers=1, random_seed=2001, symmetry_level=0,
                  cp_model_probing_level=0, linearization_level=0,
                  log_search_progress=True, log_to_stdout=False)
WARM = ((0, 45), (12, 90))
FINAL_LOOKAHEAD = 24
EXTEND_BEYOND_FAILURE = 8


class Model:
    """Track only glyphs that are read somewhere below each space boundary."""

    def __init__(self, case, horizons=None, *, symmetry=True, fixed=None):
        self.case = case
        self.n, self.count = case["n"], case["reader_count"]
        self.space = self.count - 1
        self.model = cp_model.CpModel()
        m = self.model
        self.absent = sorted(set(range(self.space)) - set(chain.from_iterable(case["pattern"])))
        nodes, self.paths, inconsistent = self.trie(case, horizons)
        self.nodes = nodes
        self.observed = {}
        identity = range(self.n)
        self.deck = self.key_vars("deck", identity, fixed, "q")
        self.reset = [self.pos(f"reset_{g}") for g in identity]
        m.add_all_different(self.deck)
        m.add_inverse(self.deck, self.reset)
        self.sites = self.key_vars("site", range(self.count), fixed, "sites")
        m.add_all_different(self.sites)
        self.pull = self.key_vars("pull", identity, fixed, "separator_row")
        self.push = [self.pos(f"push_{s}") for s in identity]
        m.add_all_different(self.pull)
        m.add_inverse(self.pull, self.push)
        support = []
        for p in identity:
            moved = m.new_bool_var(f"moved_{p}")
            m.add(self.push[p] != p).only_enforce_if(moved)
            m.add(self.push[p] == p).only_enforce_if(~moved)
            support.append(moved)
        m.add(sum(support) == case["width"])
        if symmetry:
            m.add(self.sites[self.space] == 0)
            for a, b in zip(self.absent, self.absent[1:]):
                m.add(self.sites[a] < self.sites[b])
        if inconsistent:
            m.add_bool_or([])
            return

        # A view names the board since the last possible space and its
        # ordinary rotation clock. Branches with the same prefix share a view.
        internal = {parent for parent, _, _ in nodes if parent >= 0}
        after = {-1: (-1, 0)}
        transitions = {}
        reads = []
        for i, (parent, glyph, token) in enumerate(nodes):
            board, elapsed = after[parent]
            reads.append((board, elapsed, glyph))
            if i not in internal:
                continue
            if token is not None and token != self.space:
                after[i] = board, elapsed + 1
            else:
                transitions[i] = board, elapsed + 1
                after[i] = i, 0

        # Every tracked glyph has its complete ancestry to the reset board.
        required = {b: set() for b in (-1, *transitions)}
        for board, _, glyph in reads:
            required[board].add(glyph)
        for board, (old, _) in reversed(list(transitions.items())):
            required[old].update(required[board])

        locations = {(-1, g): self.reset[g] for g in required[-1]}
        for board, glyphs in required.items():
            if board >= 0:
                locations.update({(board, g): self.pos(f"b{board}_g{g}") for g in sorted(glyphs)})

        # Fold known exposed coordinates into equations and name the latent
        # suffix letters with an element of the injective reader array.
        first_read = {}
        for i, ((board, elapsed, glyph), (_, _, token)) in enumerate(zip(reads, nodes, strict=True)):
            location = locations[board, glyph]
            if token is None:
                letter = m.new_int_var(0, self.space, f"label_{i}")
                hit = self.shift(location, -elapsed, f"hit_{i}")
                m.add_element(letter, self.sites, hit)
            else:
                letter = m.new_constant(token)
                m.add(location == self.shift(self.sites[token], elapsed, f"read_{i}"))
                a, earlier = first_read.setdefault((board, glyph), (token, elapsed))
                if (a, earlier) != (token, elapsed):
                    m.add(self.sites[token] == self.shift(self.sites[a], earlier - elapsed,
                                                          f"join_{i}"))
            self.observed[i] = letter

        # Redundant propagation on simultaneously exposed glyphs is cheap
        # on crib boards; permutations already imply it on every other board.
        exposed = {}
        for (board, _, glyph), (_, _, token) in zip(reads, nodes, strict=True):
            if board >= 0 and token is not None:
                exposed.setdefault(board, set()).add(glyph)
        for board, glyphs in exposed.items():
            if len(glyphs) > 1:
                m.add_all_different([locations[board, g] for g in sorted(glyphs)])

        for board, (old, elapsed) in transitions.items():
            token = nodes[board][2]
            if token is None:
                is_space = self.equal(self.observed[board], self.space, f"space_{board}")
            for g in sorted(required[board]):
                before = self.shift(locations[old, g], -elapsed, f"advance_{board}_{g}")
                after_move = locations[board, g]
                if token == self.space:
                    m.add_element(before, self.push, after_move)
                else:
                    moved = self.pos(f"moved_{board}_{g}")
                    m.add_element(before, self.push, moved)
                    m.add(after_move == moved).only_enforce_if(is_space)
                    m.add(after_move == before).only_enforce_if(~is_space)

    @staticmethod
    def trie(case, horizons):
        nodes, arcs, paths = [], {}, []
        inconsistent = False
        if horizons is None:
            horizons = list(map(len, case["ciphertext"]))
        for glyphs, pattern, limit in zip(case["ciphertext"], case["pattern"], horizons, strict=True):
            parent = -1
            path = []
            for t, glyph in enumerate(glyphs[:limit]):
                token = pattern[t] if t < len(pattern) else None
                edge = parent, glyph
                if edge not in arcs:
                    arcs[edge] = len(nodes)
                    nodes.append((parent, glyph, token))
                cell = arcs[edge]
                older = nodes[cell][2]
                if older is None:
                    nodes[cell] = parent, glyph, token
                elif token is not None and older != token:
                    inconsistent = True
                parent = cell
                path.append(cell)
            paths.append(path)
        return nodes, paths, inconsistent

    def key_vars(self, caption, indexes, fixed, field):
        if fixed is None:
            return [self.pos(f"{caption}_{i}") for i in indexes]
        return [self.model.new_int_var(v, v, f"{caption}_{i}") for i, v in enumerate(fixed[field])]

    def pos(self, name):
        return self.model.new_int_var(0, self.n - 1, name)

    def shift(self, location, offset, name):
        offset %= self.n
        if offset == 0:
            return location
        target = self.pos(name)
        wrap = self.model.new_bool_var(f"wrap_{name}")
        self.model.add(target == location + offset - self.n * wrap)
        return target

    def equal(self, left, right, name):
        flag = self.model.new_bool_var(name)
        self.model.add(left == right).only_enforce_if(flag)
        self.model.add(left != right).only_enforce_if(~flag)
        return flag

    def key(self, val):
        return {name: [val(v) for v in variables] for name, variables in
                (("q", self.deck), ("sites", self.sites), ("separator_row", self.pull))}

    def shape(self):
        model = self.model.proto
        return dict(variables=len(model.variables), constraints=len(model.constraints),
                    trie_cells=len(self.nodes),
                    constraints_by_type=dict(Counter(
                        next(name for name in ("linear", "element", "all_diff", "inverse", "bool_or")
                             if getattr(c, f"has_{name}")()) for c in model.constraints)))

    def block_replay(self, text):
        """Exclude exactly the same text up to a common crib-preserving renaming."""
        unique = {}
        for row, path in zip(text, self.paths, strict=True):
            for a, i in zip(row, path, strict=True):
                assert unique.setdefault(i, a) == a
        absent = set(self.absent)
        representatives = {}
        checks = []
        for i, a in unique.items():
            if self.nodes[i][2] is not None:
                continue
            letter = self.observed[i]
            if a not in absent:
                checks.append(self.equal(letter, a, f"same_{i}"))
            elif a in representatives:
                checks.append(self.equal(letter, representatives[a], f"same_{i}"))
            else:
                representatives[a] = letter
                for b in sorted(set(range(self.count)) - absent):
                    checks.append(~self.equal(letter, b, f"anon_{i}_{b}"))
        reps = list(representatives.values())
        for i, left in enumerate(reps):
            for j, right in enumerate(reps[i + 1:], i + 1):
                checks.append(~self.equal(left, right, f"distinct_{i}_{j}"))
        self.model.add_bool_or([~flag for flag in checks])


class ReplayClasses(cp_model.CpSolverSolutionCallback):
    """Return the first witness of each crib-preserving plaintext class."""

    def __init__(self, model, audit=None):
        super().__init__()
        self.model = model
        self.audit = audit
        self.witnesses = {}

    def on_solution_callback(self):
        key = self.model.key(self.value)
        plain = [[self.value(self.model.observed[i]) for i in path] for path in self.model.paths]
        if self.audit is not None:
            self.audit(key, plain)
        labels = {a: a for a in range(self.model.count) if a not in self.model.absent}
        missing = iter(self.model.absent)
        canonical = []
        for row in plain:
            for a in row:
                if a not in labels:
                    labels[a] = next(missing)
            canonical.append(tuple(labels[a] for a in row))
        self.witnesses.setdefault(tuple(canonical), (key, plain))


def solver(*, log=False, enumerate_all=False):
    engine = cp_model.CpSolver()
    for field, value in PARAMETERS.items():
        setattr(engine.parameters, field, value)
    engine.parameters.log_search_progress = log
    engine.parameters.enumerate_all_solutions = enumerate_all
    return engine


def extended_horizons(case, key, horizons):
    """Return each message's first missing reader and the next exact horizons."""
    q, move, sites = (key[name] for name in ("q", "separator_row", "sites"))
    reader = {s: a for a, s in enumerate(sites)}
    n, space = len(q), len(sites) - 1
    result = horizons[:]
    missing = []
    for b, glyphs in enumerate(case["ciphertext"]):
        board = q[:]
        for t, glyph in enumerate(glyphs):
            a = reader.get(board.index(glyph))
            if a is None:
                assert t >= horizons[b]
                result[b] = min(t + 1 + EXTEND_BEYOND_FAILURE, len(glyphs))
                missing.append((b, t))
                break
            board = board[1:] + board[:1]
            if a == space:
                board = [board[src] for src in move]
    assert bool(missing) == (decode(key, case["ciphertext"]) is None)
    return result, missing
