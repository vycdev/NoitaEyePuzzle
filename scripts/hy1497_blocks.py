"""Clause search with hard cribs anywhere on a synthetic message path."""
from dataclasses import replace
from hy1497_pool import ThinPool, layout as prefix_layout
from hy1497_io import native_input


def opening_length(crib):
    return crib.index(None) if None in crib else len(crib)


def blocks_present(case):
    return any(any(x is not None for x in row[opening_length(row):]) for row in case.crib)


def prefix_packet(case, destination, cap):
    # The native exporter only sees genuine reset-anchored prefixes.
    lengths = [opening_length(line) for line in case.crib]
    trimmed = replace(case, crib=[row[:k] for row, k in zip(case.crib, lengths, strict=True)],
                      ciphertext=[row[:k] for row, k in zip(case.ciphertext, lengths, strict=True)])
    native_input(trimmed, destination, cap)


class BlockPool(ThinPool):
    def __init__(self, formula, case, root, stock_links):
        super().__init__(formula, case, root, stock_links)
        self.late_known = {
            edge for crib, path in zip(case.crib, self.paths, strict=True)
            for position, edge in enumerate(path[1:])
            if crib[position] is not None and position >= opening_length(crib)
        }

    def emit(self, edge):
        if edge not in self.late_known:
            return super().emit(edge)
        if edge not in self.letters:
            letter = self.known[edge]
            with self.formula.section("emissions"):
                lit = self.formula.fresh()
                self.formula.add(lit)
                self.decks[edge[:-1]].observe(self.readers[letter], edge[-1], lit)
            self.letters[edge] = {letter: lit}
            self.topology.update(emissions=1, interior_crib_units=1)
        return self.letters[edge]

    def prepare(self, variant):
        if self.names is None:
            return
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            end = max((i + 1 for i, letter in enumerate(crib) if letter is not None), default=0)
            # Materialize both sides of every interior hidden run. As in
            # the prefix engine, the terminal suffix starts with one read.
            self.extend(path, len(crib) if variant == "A" else min(len(crib), end + 1))


def layout(mode, case, root):
    if not blocks_present(case):
        return prefix_layout(mode, case, root)
    assert mode == "adaptive"
    # Use the existing compact route throughout the longer anchored region.
    return BlockPool, (0,), {}, True, dict(mode=mode, interior_cribs=True, stock_suffix_links=0)
