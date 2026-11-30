"""Fixed-space specialization of the shared deck and inverse-glyph model."""

from collections import defaultdict
from itertools import combinations

from sc2112_model import OnlineFormula, SharedOpening

from ss2118_spaces import separate_paths


class FixedOpening(SharedOpening):
    """Clean blocks share inverse positions, and only actual spaces move cards."""

    def __init__(self, tree, glyphs, n, readers, sizes, word_class, placement, sat, check):
        self.f = f = OnlineFormula(sat, check)
        self.sat, self.check = sat, check
        self.tree, self.paths, self.glyphs = tree, tree.paths, glyphs
        self.n, self.space, self.sizes = n, readers - 1, sizes
        self.word_class, self.bits = word_class, (n - 1).bit_length()
        self.nodes = list(zip(tree.parents, glyphs, (d - 1 for d in tree.depths), strict=True))
        self.labels = {i: self.space if space else -1 for i, space in enumerate(placement)}
        self.previous, self.hits = [], [None] * len(placement)
        self.histories = [(None, 0, f.true)]
        self.positions, self.equal_sites = {}, {}
        self.anchors, self.extra, self.transits = set(), [], 0

        self.bank = f.row(n)
        f.add([self.bank[0]])
        f.count(self.bank, readers, exact=True)
        for p in range(n):
            f.add([-self.bank[p], -self.bank[(p + 1) % n]])

        self.forward = self.permutation()
        self.fixed = [row[p] for p, row in enumerate(self.forward)]
        low, high = sizes
        if high < n:
            f.count([-v for v in self.fixed], high)
        if low:
            f.count(self.fixed, n - low)
        for p in range(n):
            f.add([-self.forward[n - 1][p], -self.bank[p]])
        self.forward_bits = [self.binary(row) for row in self.forward]
        self.reset = self.permutation()

        group, histories, outgoing = defaultdict(list), {}, []
        for i, (parent, g, t) in enumerate(self.nodes):
            history = outgoing[parent] if parent >= 0 else 0
            self.previous.append(history)
            group[history, g].append(i)
            if placement[i]:
                key = (history, t + 1)
                if key not in histories:
                    histories[key] = len(self.histories)
                    self.histories.append((*key, f.true))
                outgoing.append(histories[key])
            else:
                outgoing.append(history)

        within = defaultdict(list)
        self.peers = {}
        for (history, g), cells in group.items():
            start = self.histories[history][1]
            space_clock = {self.nodes[i][2] for i in cells if placement[i]}
            letter_clock = {self.nodes[i][2] for i in cells if not placement[i]}
            offsets = {((t - start) % n) for t in space_clock}
            barred = {((t - start) % n) for t in letter_clock}
            allowed = (offsets if offsets else set(range(n))) - barred
            if len(offsets) > 1:
                allowed = set()
            if history == 0:
                base = [v if p in allowed else -f.true for p, v in enumerate(self.reset[g])]
                for p, v in enumerate(self.reset[g]):
                    if p not in allowed:
                        f.add([-v])
            else:
                base = [f.new() if p in allowed else -f.true for p in range(n)]
                f.one([v for v in base if v != -f.true])
                within[history].append(base)
            for i in cells:
                dt = self.nodes[i][2] - start
                hits = [base[(p + dt) % n] for p in range(n)]
                self.hits[i] = hits
                self.peers[i] = cells
                for hit, bank in zip(hits, self.bank, strict=True):
                    if hit != -f.true:
                        f.add([-hit, bank])
            if history == 0:
                self.anchors.update(cells)

        for rows in within.values():
            for column in zip(*rows, strict=True):
                active = [v for v in column if v != -f.true]
                if len(active) > 1:
                    f.count(active, 1)

        # The row for site zero is a constant at every read, even if the
        # one-hot row elsewhere still waits for its exact transport anchor.
        self.is_space = [f.true if flag else -f.true for flag in placement]
        self.hit_bits = None
        for i, j in combinations(range(len(placement)), 2):
            if self.previous[i] == self.previous[j]:
                continue
            distance = abs(tree.depths[i] - tree.depths[j])
            if glyphs[i] != glyphs[j] and distance > 4:
                continue
            events = [k for k in separate_paths(tree, i, j) if placement[k]]
            if glyphs[i] == glyphs[j] or len(events) <= 2:
                self.relation(i, j, events)
        check()

    def equality(self, left, right):
        if self.hit_bits is None:
            self.hit_bits = [self.binary(row) for row in self.hits]
        return super().equality(left, right)

    def anchor(self, i):
        # Linking one read of a clean block links every view of that glyph.
        super().anchor(i)
        self.anchors.update(self.peers[i])
