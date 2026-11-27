"""Specialize the SAT deck representation when every move entry is determined."""

from pysat.solvers import Solver

from mf1956_model import Formula, decode_root, opening_tree


def members(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def board_units(board, available):
    """Enforce singleton consequences of the permutation at one board."""
    singles = 0
    multiple = 0
    for mask in board:
        if not mask:
            return False
        multiple |= singles & mask
        singles |= mask
    if singles != available:
        return False
    forced = singles ^ multiple
    occupied = 0
    for i, mask in enumerate(board):
        only = mask & forced
        if only or mask.bit_count() == 1:
            if only.bit_count() > 1:
                return False
            mask = only or mask
            if mask & occupied:
                return False
            occupied |= mask
            board[i] = mask
    for i, mask in enumerate(board):
        if mask.bit_count() != 1:
            board[i] &= ~occupied
            if not board[i]:
                return False
    return True


class FixedSeparator:
    """Use one-hot glyphs at sites after exact arc-consistency preprocessing.

    The guarded equality at each site encodes the same branch of the deck
    update as the bit encoding. Induction from a legal reset deck establishes
    that every intermediate deck is a permutation.
    """

    def __init__(self, case, move, archive=None):
        self.n = n = case["n"]
        self.move = move
        self.sites = case["sites"]
        self.cells, self.paths, internal = opening_tree(case["ciphertext"])
        self.internal = internal
        self.pulls = [list(range(1, n)) + [0], [(x + 1) % n for x in move]]
        self.solver = Solver(name="cadical195")
        self.f = f = Formula(self.solver, archive)
        full = (1 << n) - 1
        boards = {-1: [full] * n, **{j: [full] * n for j in internal}}
        flags = [3] * len(self.cells)
        self.domain_passes = 0
        self.reset_map, self.reads = [], []
        if not self.refine(boards, flags, full):
            f.add([])
            self.reset_domains = [0] * n
            return

        self.reset_domains = boards[-1]
        root = self.make_board(self.reset_domains)
        self.reset_map = root
        for row in root:
            f.exactly_one(list(row.values()))
        for g in range(n):
            f.exactly_one([row[g] for row in root if g in row])
        after = {-1: root}
        for i, (parent, glyph) in enumerate(self.cells):
            deck = after[parent]
            reads = [f.new() for _ in self.sites]
            self.reads.append(reads)
            f.exactly_one(reads)
            for label, (var, site) in enumerate(zip(reads, self.sites, strict=True)):
                branch = 2 if label == len(reads) - 1 else 1
                if glyph not in deck[site] or not flags[i] & branch:
                    f.add([-var])
                else:
                    f.add([-var, deck[site][glyph]])
            if i not in internal:
                continue
            space = reads[-1]
            out = []
            for dest, mask in enumerate(boards[i]):
                ordinary, moved = (deck[pull[dest]] for pull in self.pulls)
                if ordinary is moved:
                    # The unchanged wire can be shared in both branches.
                    out.append(self.alias(ordinary, mask))
                elif flags[i] != 3:
                    out.append(self.alias(moved if flags[i] == 2 else ordinary, mask))
                else:
                    row = {g: f.new() for g in members(mask)}
                    self.guard_equal(row, ordinary, space)
                    self.guard_equal(row, moved, -space)
                    out.append(row)
            after[i] = out

    def alias(self, row, mask):
        assert all(g in row for g in members(mask))
        if len(row) == mask.bit_count():
            return row
        result = {}
        for g, var in row.items():
            if mask >> g & 1:
                result[g] = var
            else:
                self.f.add([-var])
        return result

    def make_board(self, domains):
        return [{g: self.f.new() for g in members(mask)} for mask in domains]

    def guard_equal(self, output, source, guard):
        for glyph, var in source.items():
            if glyph in output:
                self.f.add([guard, -var, output[glyph]])
                self.f.add([guard, var, -output[glyph]])
            else:
                self.f.add([guard, -var])
        for glyph, var in output.items():
            if glyph not in source:
                self.f.add([guard, -var])

    def refine(self, boards, flags, full):
        """Intersect each branch's per-slot domains, then union surviving branches."""
        masks = []
        normal = set(self.sites[:-1])
        for _, glyph in self.cells:
            bit = 1 << glyph
            sites = [[full if p in normal else full ^ bit for p in range(self.n)],
                     [bit if p == self.sites[-1] else full ^ bit for p in range(self.n)]]
            masks.append(sites)
        ranges = (range(len(self.cells) - 1, -1, -1), range(len(self.cells)))
        while True:
            self.domain_passes += 1
            changed = False
            for indices in ranges:
                for i in indices:
                    parent, glyph = self.cells[i]
                    before = boards[parent]
                    after = boards.get(i)
                    pre_union = [0] * self.n
                    post_union = [0] * self.n if after is not None else None
                    allowed = 0
                    for branch in range(2):
                        if not flags[i] >> branch & 1:
                            continue
                        pre = [d & m for d, m in zip(before, masks[i][branch], strict=True)]
                        if after is not None:
                            pull = self.pulls[branch]
                            for dest, source in enumerate(pull):
                                pre[source] &= after[dest]
                        if not board_units(pre, full):
                            continue
                        allowed |= 1 << branch
                        for j, mask in enumerate(pre):
                            pre_union[j] |= mask
                        if after is not None:
                            for dest, source in enumerate(pull):
                                post_union[dest] |= pre[source]
                    if not allowed:
                        return False
                    if allowed != flags[i] or pre_union != before:
                        flags[i] = allowed
                        boards[parent] = pre_union
                        changed = True
                    if after is not None and post_union != after:
                        boards[i] = post_union
                        changed = True
            if not changed:
                return True

    def shape(self):
        return dict(cells=len(self.cells), transitions=len(self.internal), variables=self.f.variables,
                    clauses=self.f.clauses, domain_passes=self.domain_passes,
                    root_domain_total=sum(d.bit_count() for d in self.reset_domains))

    def extract(self, model):
        q = decode_root(self.reset_map, model)
        labels = [next(a for a, var in enumerate(row) if model[var]) for row in self.reads]
        return q, self.move, [[labels[i] for i in path] for path in self.paths]

    def complete(self, model, move, cut_log=None):
        return 0

    def block_key(self, reset, move, observed=None):
        self.f.add([-self.reset_map[slot][glyph] for slot, glyph in enumerate(reset)
                    if observed is None or glyph in observed])

    def block_replay(self, plain):
        block = {-self.reads[i][a] for path, line in zip(self.paths, plain, strict=True)
                 for i, a in zip(path, line, strict=True)}
        self.f.add(sorted(block))
