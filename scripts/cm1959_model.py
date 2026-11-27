"""Bind opening letters in the exact step-1956 Separator model."""
from collections import defaultdict

from mf1956_fixed import FixedSeparator
from mf1956_model import Separator, Solver, opening_tree


class Contradiction(Exception):
    pass


def trie_crib(case, paths):
    """Convert message prefixes into exact labels on shared ciphertext cells."""
    labels = {}
    for path, line in zip(paths, case["prefixes"], strict=True):
        if len(line) > len(path) or any(not 0 <= label < len(case["sites"]) for label in line):
            raise ValueError("Invalid named opening prefix")
        for i, label in zip(path, line):
            if labels.setdefault(i, label) != label:
                raise Contradiction("Shared ciphertext prefix has incompatible named reads")
    return labels


def pin_card(cards, slot, glyph):
    if slot in cards:
        if cards[slot] != glyph:
            raise Contradiction("A crib board requires two glyphs at one slot")
        return False
    if glyph in cards.values():
        raise Contradiction("A crib board requires a glyph at two slots")
    cards[slot] = glyph
    return True


def crib_boards(case, cells, labels):
    """Collapse known rotations to deck slots measured from the last known space."""
    n, sites = case["n"], case["sites"]
    anchors = {-1: (-1, 0)}
    boards = defaultdict(dict)
    edges = {}
    for i, (parent, glyph) in enumerate(cells):
        if i not in labels:
            continue
        board, offset = anchors[parent]
        label = labels[i]
        pin_card(boards[board], (sites[label] + offset) % n, glyph)
        shift = (offset + 1) % n
        if label == len(sites) - 1:
            anchors[i] = (i, 0)
            edges[i] = (board, shift)
        else:
            anchors[i] = (board, shift)
    return boards, edges


def move_domains(case, boards, edges):
    """Derive necessary move pairs from crib boards and propagate forced wires."""
    n, width = case["n"], case["width"]
    positions = set(range(n))
    domains = [positions.copy() for _ in positions]
    for dest, source in case["move"]:
        domains[dest].intersection_update({source})
    while True:
        previous = [row.copy() for row in domains]
        propagated = False
        for dest, (board, shift) in edges.items():
            before, after = boards[board], boards[dest]
            before_shifted = {(spot - shift) % n: glyph for spot, glyph in before.items()}
            lookup = {g: s for s, g in before_shifted.items()}
            for spot, glyph in after.items():
                if glyph in lookup:
                    domains[spot].intersection_update({lookup[glyph]})
                else:
                    domains[spot].difference_update(before_shifted)
        for dest, options in enumerate(domains):
            if not options:
                raise Contradiction("Crib boards leave a move destination without a source")
            if len(options) == 1:
                source = next(iter(options))
                for other in positions - {dest}:
                    domains[other].discard(source)
        for source in positions:
            eligible = [dest for dest, options in enumerate(domains) if source in options]
            if not eligible:
                raise Contradiction("Crib boards leave a move source without a destination")
            if len(eligible) == 1:
                domains[eligible[0]].intersection_update({source})

        forced = [d for d, options in enumerate(domains) if d not in options]
        possible = [d for d, options in enumerate(domains) if options - {d}]
        if len(forced) > width or len(possible) < width:
            raise Contradiction("Crib boards violate the exact space-move width")
        if len(forced) == width:
            for d in positions - set(forced):
                domains[d].intersection_update({d})
        if len(possible) == width:
            for d in possible:
                domains[d].discard(d)

        fixed = [(d, next(iter(row))) for d, row in enumerate(domains) if len(row) == 1]
        for dest, (board, shift) in edges.items():
            before, after = boards[board], boards[dest]
            for d, source in fixed:
                slot = (source + shift) % n
                if slot in before:
                    propagated |= pin_card(after, d, before[slot])
                if d in after:
                    propagated |= pin_card(before, slot, after[d])
        if previous == domains and not propagated:
            return domains


class CribSeparator(Separator):
    def __init__(self, case, labels, boards, edges, domains):
        self.crib_labels = labels
        self.crib_boards = boards
        self.crib_edges = edges
        self.crib_moves = domains
        super().__init__(case)

    def add_move(self, supplied):
        if self.crib_moves is None:
            return super().add_move(supplied)
        fixed = [(d, next(iter(row))) for d, row in enumerate(self.crib_moves) if len(row) == 1]
        moves = super().add_move(fixed)
        for d, row in enumerate(moves):
            for source in set(row) - self.crib_moves[d]:
                assert row[source] is not None
                self.f.add([-row.pop(source)])
        return moves

    def add_advance(self, base, space):
        label = self.crib_labels.get(len(self.reads) - 1)
        if label is not None and label < len(self.sites) - 1:
            return base
        return super().add_advance(base, space)

    def add_short_read_relations(self):
        for i, label in self.crib_labels.items():
            self.f.add([self.reads[i][label]])
        # The known trigger makes every wire across a crib space eligible for
        # eager grounding. The unknown suffix keeps the step-1956 lazy encoding.
        boards = {-1: self.root, **{i: out for i, _, _, out in self.transitions}}
        for board, named in self.crib_boards.items():
            if board not in boards:  # A terminal space has no outgoing deck.
                continue
            for slot, glyph in named.items():
                for digit, bit in enumerate(boards[board][slot]):
                    self.f.add([bit if glyph >> digit & 1 else -bit])
        for i, _, base, out in self.transitions:
            if i not in self.crib_edges:
                continue
            for dest, row in enumerate(self.moves):
                for source, var in row.items():
                    if var is not None and dest != source and i not in self.grounded[dest, source]:
                        self.f.equal_bits(base[source], out[dest], [-var])
                        self.grounded[dest, source].add(i)
        super().add_short_read_relations()

    def shape(self):
        return dict(**super().shape(), known_cells=len(self.crib_labels),
                    known_space_edges=len(self.crib_edges),
                    crib_move_pairs=(sum(map(len, self.crib_moves)) if self.crib_moves else None),
                    engine="lazy-move")


class CribFixed(FixedSeparator):
    def __init__(self, case, move, labels, edges):
        self.known_cells = len(labels)
        self.known_space_edges = len(edges)
        super().__init__(case, move)
        if self.reads:
            for i, label in labels.items():
                self.f.add([self.reads[i][label]])

    def shape(self):
        return dict(**super().shape(), known_cells=self.known_cells,
                    known_space_edges=self.known_space_edges, crib_move_pairs=self.n,
                    engine="fixed-move")


class ImpossibleCrib:
    def __init__(self, reason):
        self.reason = str(reason)
        self.solver = Solver(name="cadical195", bootstrap_with=[[]])

    def shape(self):
        return dict(engine="crib-closure", initial_conflict=self.reason)


def build(case):
    cells, paths, _ = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(case, paths)
        boards, edges = crib_boards(case, cells, labels)
        domains = move_domains(case, boards, edges) if labels or case["move"] else None
    except Contradiction as error:
        return ImpossibleCrib(error)
    if domains is not None and all(len(row) == 1 for row in domains):
        move = [next(iter(row)) for row in domains]
        assert sorted(move) == list(range(case["n"]))
        assert sum(d != s for d, s in enumerate(move)) == case["width"]
        return CribFixed(case, move, labels, edges)
    return CribSeparator(case, labels, boards, edges, domains)
