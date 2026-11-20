"""Compile a puzzle window into shared move and card-position domains."""
from collections import defaultdict
from functools import lru_cache

import numpy as np

from cs1464_engine import legal_rows

ROUNDS = 32


class WindowDomains:
    def __init__(self, case, root, text, window):
        n, a = case.n, case.a
        self.nodes = {(): 0}
        self.fixed = {}
        next_edges = defaultdict(list)
        opening_nodes = [0]
        opening_seen = {()}
        for j, (cipher, crib, seed) in enumerate(zip(case.ciphertext, case.crib, text, strict=True)):
            path = ()
            length = crib.index(None) if None in crib else len(crib)
            for i, (glyph, known, letter) in enumerate(zip(cipher, crib, seed, strict=True)):
                edge = (*path, glyph)
                if i + 1 < len(crib):
                    child = self.nodes.setdefault(edge, len(self.nodes))
                    if i + 1 < length and edge not in opening_seen:
                        opening_seen.add(edge)
                        opening_nodes.append(child)
                if known is not None or (j, i) not in window:
                    assert known is None or known == letter
                    assert self.fixed.setdefault(edge, letter) == letter
                if edge not in next_edges[path]:
                    next_edges[path].append(edge)
                path = edge

        masks = np.asarray(root["root_domains"], dtype=np.uint64).reshape(-1, n)
        bits = np.uint64(1) << np.arange(n, dtype=np.uint64)
        assert len(masks) == a + len(opening_nodes)
        arcs = (masks[:a, None, :] & bits[None, :, None]) != 0
        positions = np.ones((len(self.nodes), n, n), dtype=np.bool_)
        positions[opening_nodes] &= (masks[a:, None, :] & bits[None, :, None]) != 0
        readers = np.asarray(case.readers)
        allowed_reader = np.isin(np.arange(n), readers)
        links, variable = defaultdict(list), []
        for path, edges in next_edges.items():
            parent = self.nodes[path]
            for edge in edges:
                glyph = edge[-1]
                child = self.nodes.get(edge)
                letter = self.fixed.get(edge)
                if letter is None:
                    positions[parent, glyph] &= allowed_reader
                    if child is not None:
                        variable.append((parent, child, glyph))
                    continue
                slot = readers[letter]
                keep = positions[parent, glyph, slot]
                positions[parent, glyph] = False
                positions[parent, :, slot] = False
                positions[parent, glyph, slot] = keep
                if child is not None:
                    links[letter].append((parent, child))

        self.rounds, self.positions, self.arcs, row_counts = propagate(
            n, readers, positions, arcs, links, variable
        )
        self.masks = np.einsum("ngs,g->ns", self.positions, bits, dtype=np.uint64).tolist()
        moves = np.einsum("aos,o->as", self.arcs, bits, dtype=np.uint64).ravel().tolist()
        self.root = dict(root, root_domains=moves + [mask for i in opening_nodes for mask in self.masks[i]])
        self.stats = dict(rounds=self.rounds, fixed_emissions=len(self.fixed),
                          cipher_states=len(self.nodes), unpinned_row_counts=row_counts,
                          free_key_rows=sum(count > 1 for count in row_counts),
                          free_reset_slots=sum(mask.bit_count() > 1 for mask in self.masks[0]),
                          fully_fixed_decks=sum(all(mask.bit_count() == 1 for mask in row)
                                                for row in self.masks),
                          fixed_deck_slots=int((self.positions.sum(axis=1) == 1).sum()))

    def options(self, edge, readers):
        if edge in self.fixed:
            return [self.fixed[edge]]
        positions = self.positions[self.nodes[edge[:-1]], edge[-1]]
        return [x for x, site in enumerate(readers) if positions[site]]


@lru_cache(maxsize=3)
def row_library(n, readers):
    """Enumerate the L1249 move shapes once per reader layout."""
    all_rows = (np.asarray(list(legal_rows(n)), dtype=np.uint8) + 1) % n
    return tuple(rows for site in readers for rows in [
        all_rows[:1] if site == readers[0] else all_rows[(all_rows[:, readers] != site).all(axis=1)]
    ])


def propagate(n, readers, positions, arcs, links, variable):
    """Delete unsupported values. Each deletion follows from one exact transport or permutation."""
    banks = row_library(n, tuple(readers.tolist()))
    sites = np.arange(n)
    links = {x: np.asarray(pairs).T for x, pairs in links.items()}
    out = None
    for rounds in range(1, ROUNDS + 1):
        updated = positions.copy()
        options = arcs.copy()

        for axis in (1, 2):
            single = positions & (positions.sum(axis=axis, keepdims=True) == 1)
            updated &= single | ~single.any(axis=3-axis, keepdims=True)

        for letter, (parents, children) in links.items():
            before, after = positions[parents], positions[children]
            move = arcs[letter]
            np.logical_and.at(updated, children, before @ move)
            np.logical_and.at(updated, parents, after @ move.T)
            options[letter] &= (before.swapaxes(1, 2) @ after).all(axis=0)

        for parent, child, glyph in variable:
            choices = positions[parent, glyph, readers]
            union = arcs[choices].any(axis=0)
            updated[child] &= positions[parent] @ union
            updated[parent] &= positions[child] @ union.T
            shared = positions[parent].T @ positions[child]
            viable = ((arcs & shared).any(axis=1) | ~positions[child].any(axis=0)).all(axis=1)
            updated[parent, glyph, readers] &= viable

        if out is None or not np.array_equal(options, arcs):
            retained = []
            for letter, bank in enumerate(banks):
                matrix = options[letter]
                bank = bank[matrix[bank, sites].all(axis=1)]
                supported = np.zeros((n, n), dtype=np.bool_)
                supported[bank, sites] = True
                options[letter] &= supported
                retained.append(bank)
            banks = retained
            out = [len(bank) for bank in banks]

        if np.array_equal(updated, positions) and np.array_equal(options, arcs):
            break
        positions, arcs = updated, options
    return rounds, positions, arcs, out
