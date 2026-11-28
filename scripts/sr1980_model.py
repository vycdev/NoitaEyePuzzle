"""The step-1966 v2 SAT join with exact space/ordinary opening cells."""
from collections import defaultdict
from time import process_time

from cm1959_model import Contradiction, ImpossibleCrib, move_domains, trie_crib
from jc1962_model import JointSeparator, crib_geometry, crib_sites
from mf1956_model import Formula, Solver, decode_root, opening_tree

LOOKAHEAD = (0, 12, 32)
WARM_CPU = 40
ORDINARY = -2


class IncrementalJoin(JointSeparator):
    def __init__(self, case, geometry, preparation, mode):
        self.n = n = case["n"]
        self.width = case["width"]
        self.space = space = case["reader_count"] - 1
        self.space_site = case["space_site"]
        self.bits = (n - 1).bit_length()
        self.cells, self.paths, self.internal, self.labels, self.crib_boards, self.edges = geometry
        self.ordinary = case.get("ordinary_cells", set())
        domains, origin, delta, self.fixed_boards, self.move_domains = preparation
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

        self.hits = [None] * len(self.cells)
        self.transitions = []
        self.grounded = defaultdict(set)
        self.decks = {-1: self.root}
        self.suffix_relations = set()
        self.active = 0
        self.horizons = []
        self.warm_progress = []
        full = max(map(len, self.paths))
        crib = max(map(len, case["prefixes"]))
        if mode != "second":
            self.horizons = [crib + extra for extra in LOOKAHEAD if 0 < crib + extra < full]
        self.final_horizon = full
        self.extend(self.horizons[0] if self.horizons else full)
        self.add_crib_relations()
        self.add_board_joins()
        self.solver.set_phases([row[d] for d, row in enumerate(self.moves)
                                if row.get(d) is not None])

    def add_sites(self, domains, origin, delta, order_absent):
        site = super().add_sites(domains, origin, delta, order_absent)
        for a, start in origin.items():
            if a == start:
                continue
            for p, lit in site[a].items():
                target = site[start].get((p - delta[a]) % self.n)
                self.f.add([-lit, target] if target is not None else [-lit])
        return site

    def extend(self, horizon):
        """Add all cells up to a clock while keeping learned clauses."""
        f = self.f
        prefix = {i for path in self.paths for i in path[:horizon]}
        start_cells = prefix - {i for i, hits in enumerate(self.hits) if hits is not None}
        for i in sorted(start_cells):
            parent, glyph = self.cells[i]
            deck = self.decks[parent]
            known = self.labels.get(i)
            if known is None:
                hits = {p: f.new() for p in self.bank
                        if p != self.space_site or i not in self.ordinary}
                f.exactly_one(list(hits.values()))
                for p, hit in hits.items():
                    f.add([-hit, self.bank[p]])
            else:
                hits = self.site[known]
            self.hits[i] = hits
            for p, hit in hits.items():
                self.require_glyph(hit, deck[p], glyph)
            if i not in self.internal:
                continue
            base = deck[1:] + deck[:1]
            if i in self.ordinary or (known is not None and known != self.space):
                self.decks[i] = base
            else:
                trigger = hits[self.space_site]
                out = self.add_advance(base, trigger)
                self.transitions.append((i, trigger, base, out))
                self.decks[i] = out
                if known == self.space or self.n <= 17:
                    guards = [] if known == self.space else [-trigger]
                    for dest, row in enumerate(self.moves):
                        for source, flag in row.items():
                            if source != dest and flag is not None:
                                f.equal_bits(base[source], out[dest], [*guards, -flag])
                                self.grounded[dest, source].add(i)
        for i in start_cells | ({-1} if not self.active else set()):
            for p, glyph in self.fixed_boards.get(i, {}).items():
                if i in self.decks:
                    for digit, bit in enumerate(self.decks[i][p]):
                        f.add([bit if glyph >> digit & 1 else -bit])
        self.active = horizon
        self.add_suffix_relations()

    def add_suffix_relations(self):
        """Add the inherited short-distance consequences as each suffix grows."""
        s = self.space_site
        for path in self.paths:
            for t, i in enumerate(path[:self.active]):
                for end in range(t + 1, min(len(path), t + 5, self.active)):
                    j = path[end]
                    if j in self.labels or (i, j) in self.suffix_relations:
                        continue
                    segment = path[t:end]
                    if any(self.labels.get(v) == self.space for v in segment):
                        continue
                    self.suffix_relations.add((i, j))
                    guards = [self.hits[v][s] for v in segment if v not in self.labels and s in self.hits[v]]
                    same = self.cells[i][1] == self.cells[j][1]
                    self.position_relation(self.hits[i], self.hits[j], t - end, same, guards)

    def add_board_joins(self):
        """Channel observed card positions in both directions across a crib space."""
        n, f = self.n, self.f
        emitted = set()
        for after, (before, shift) in self.edges.items():
            for a, x, g in self.crib_boards[before]:
                for b, y, h in self.crib_boards[after]:
                    # Repeated cards channel an arc in both directions. For
                    # distinct cards project smaller pairs as forbidden arcs.
                    signature = a, (x - shift) % n, b, y % n, g == h
                    if signature in emitted:
                        continue
                    emitted.add(signature)
                    left = {(p + x - shift) % n: lit for p, lit in self.site[a].items()}
                    right = {(p + y) % n: lit for p, lit in self.site[b].items()}
                    if g == h:
                        for dest, row in enumerate(self.moves):
                            dst = right.get(dest)
                            for source, flag in row.items():
                                src = left.get(source)
                                if src == dst:
                                    continue
                                guards = [] if flag is None else [-flag]
                                if src is not None:
                                    f.add([*guards, -src] if dst is None else [*guards, -src, dst])
                                if dst is not None:
                                    f.add([*guards, -dst] if src is None else [*guards, -dst, src])
                    elif len(left) * len(right) <= n * 2:
                        for dest, dst in right.items():
                            row = self.moves[dest]
                            for source, src in left.items():
                                if source in row:
                                    flag = row[source]
                                    f.add([-src, -dst] if flag is None else [-src, -dst, -flag])

    def extract(self, model):
        reset = decode_root(self.reset_map, model)
        move = [next(s for s, var in row.items() if var is None or model[var]) for row in self.moves]
        sites = [next(p for p, lit in row.items() if model[lit]) for row in self.site]
        by_site = {p: a for a, p in enumerate(sites)}
        labels = {i: by_site[next(p for p, lit in hits.items() if model[lit])]
                  for i, hits in enumerate(self.hits) if hits is not None}
        return reset, move, [[labels[i] for i in path[:self.active]] for path in self.paths], sites

    def shape(self):
        return dict(super().shape(), engine="jc1980-v1", ordinary_cells=len(self.ordinary),
                    active_horizon=self.active, warm_horizons=self.warm_progress)




def spaces_geometry(case, cells, paths):
    """Advance through ordinary cells without assigning a reader label."""
    flags = {}
    for path, prefix in zip(paths, case["prefixes"], strict=True):
        if len(prefix) > len(path) or set(prefix) - {ORDINARY, case["reader_count"] - 1}:
            raise ValueError("Invalid binary opening")
        for i, label in zip(path, prefix):
            if flags.setdefault(i, label) != label:
                raise Contradiction("Shared ciphertext cell has incompatible spacing")
    ordinary = {i for i, label in flags.items() if label == ORDINARY}
    labels = {i: label for i, label in flags.items() if label != ORDINARY}
    anchors = {-1: (-1, 0)}
    boards = defaultdict(list)
    edges = {}
    for i, (parent, glyph) in enumerate(cells):
        if i not in flags:
            continue
        board, age = anchors[parent]
        if i in ordinary:
            anchors[i] = board, age + 1
        else:
            boards[board].append((labels[i], age, glyph))
            edges[i] = board, age + 1
            anchors[i] = i, 0
    return labels, ordinary, boards, edges


def build(case, mode="first"):
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        if case.get("spaces_only"):
            labels, ordinary, boards, edges = spaces_geometry(case, cells, paths)
            case = dict(case, ordinary_cells=ordinary)
        else:
            labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
            boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(dict(case, move=[]), fixed, edges)
        return IncrementalJoin(case, (cells, paths, internal, labels, boards, edges),
                               (domains, origin, delta, fixed, moves), mode)
    except Contradiction as error:
        return ImpossibleCrib(error)


def exact_key(model, profile, progress=lambda: None, expires=None):
    while True:
        progress()
        if expires is not None and process_time() >= expires:
            raise TimeoutError
        started = process_time()
        model.solver.conf_budget(1000)
        possible = model.solver.solve_limited()
        profile["cadical"] += process_time() - started
        if possible is None:
            continue
        if not possible:
            return None
        started = process_time()
        assignment = bytearray(v > 0 for v in [0, *model.solver.get_model()])
        q, move, plain, sites = model.extract(assignment)
        profile["extract"] += process_time() - started
        started = process_time()
        cuts = model.complete(assignment, move)
        profile["lazy_move_grounding"] += process_time() - started
        if not cuts:
            return dict(q=q, separator_row=move, plaintext=plain, sites=sites)
        profile["rejected_relaxations"] += 1
        profile["lazy_cuts"] += cuts


def next_key(model, profile, progress=lambda: None):
    if isinstance(model, IncrementalJoin) and model.active < model.final_horizon:
        for next_horizon in [*model.horizons[1:], model.final_horizon]:
            started = process_time()
            horizon = model.active
            try:
                witness = exact_key(model, profile, progress, started + WARM_CPU)
                if witness is None:
                    model.warm_progress.append(dict(horizon=horizon, status="UNSAT",
                                                    cpu_seconds=process_time() - started))
                    return None
                status = "PREFIX_KEY"
            except TimeoutError:
                status = "PREFIX_CAP"
            model.warm_progress.append(dict(horizon=horizon, status=status,
                                            cpu_seconds=process_time() - started))
            started = process_time()
            model.extend(next_horizon)
            profile["extend"] += process_time() - started
    return exact_key(model, profile, progress)
