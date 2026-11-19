"""Answer-free decision orders for the synthetic deck puzzle."""
from collections import Counter
from pathlib import Path

import numpy as np
from pysat.engines import Propagator

from sc1409_sat import FixedValues
from w4l1473_moves import RUNGS, move_type

ALPHABET = 27
ORDER = 4
BEAM_WIDTH = 64
CONTEXTS = ALPHABET ** (ORDER - 1)
OFFSETS = [sum(ALPHABET**j for j in range(1, size)) for size in range(ORDER + 1)]
CODES = np.arange(ALPHABET)
MOVE_CODES = {0: 0, 2: 1, 3: 2, 22: 3, 4: 4}


class LanguageBeam:
    def __init__(self, case):
        tables = {language: np.memmap(Path(case.lm).with_name(f"lm_{language}.bin"), mode="r", dtype="<f8")
                  for language in ("en", "fi")}
        self.crib = case.crib
        self.alphabet = CODES[:case.a]
        self.known = [line[:line.index(None)] if None in line else line for line in self.crib]
        self.language = max(tables, key=lambda lang: sum(
            sum(self.terms(tables[lang], prefix)) for prefix in self.known))
        self.table = tables[self.language]
        self.best_scores = [float("-inf")] * len(self.crib)
        self.lines = [self.complete(crib) for crib in self.crib]

    @staticmethod
    def terms(table, line):
        code = 0
        for index, letter in enumerate(line):
            code = (code % CONTEXTS) * ALPHABET + letter
            yield float(table[OFFSETS[min(index + 1, ORDER)] + code])

    def complete(self, crib):
        scores = np.zeros(1)
        contexts = np.zeros(1, dtype=np.int64)
        paths = [b""]
        for position, known in enumerate(crib):
            letters = self.alphabet if known is None else self.alphabet[known:known + 1]
            codes = contexts[:, None] * ALPHABET + letters
            totals = (scores[:, None] + self.table[OFFSETS[min(position + 1, ORDER)] + codes]).ravel()
            following = (codes % CONTEXTS).ravel()
            ranks = np.argsort(-totals, kind="stable")
            # Paths sharing the last three letters have identical continuations.
            selected, used = [], set()
            for index in ranks:
                context = int(following[index])
                if context not in used:
                    selected.append(int(index))
                    used.add(context)
                    if len(selected) == BEAM_WIDTH:
                        break
            width = len(letters)
            paths = [paths[index // width] + bytes([int(letters[index % width])]) for index in selected]
            scores, contexts = totals[selected], following[selected]
        return list(paths[0])

    def consider(self, text):
        for index, (line, crib) in enumerate(zip(text, self.crib, strict=True)):
            score = sum(value for value, known in zip(self.terms(self.table, line), crib, strict=True)
                        if known is None)
            if score > self.best_scores[index]:
                self.best_scores[index] = score
                self.lines[index] = line


class DecisionOrder(Propagator):
    """Ask CaDiCaL for preferred branches without asserting any literals."""
    def __init__(self, solver, literals):
        super().__init__()
        self.literals = list(dict.fromkeys(literals))
        self.variables = {abs(lit) for lit in self.literals}
        assert len(self.variables) == len(self.literals)
        self.assigned = set()
        self.permanent = set()
        self.levels = [[]]
        self.branches = 0
        solver.connect_propagator(self)
        for literal in self.literals:
            solver.observe(abs(literal))

    def on_new_level(self):
        self.levels.append([])

    def on_assignment(self, lit, fixed=False):
        var = abs(lit)
        if var not in self.variables:
            return
        if fixed:
            self.permanent.add(var)
        elif var not in self.assigned:
            self.levels[-1].append(var)
        self.assigned.add(var)

    def on_backtrack(self, to):
        for level in self.levels[to + 1:]:
            self.assigned.difference_update(var for var in level if var not in self.permanent)
        del self.levels[to + 1:]

    def check_model(self, model):
        return True

    def add_clause(self):
        return []

    def decide(self):
        if len(self.assigned) == len(self.literals):
            return 0
        for lit in self.literals:
            if abs(lit) not in self.assigned:
                self.branches += 1
                return lit
        raise AssertionError("Lost an observed variable")


def catalogue(n):
    if n == 7:
        from w4c1471_checks import legal_catalogue
        rows = np.asarray(sorted(legal_catalogue(n)), dtype=np.uint8)
        kinds = np.asarray([move_type(row) for row in rows])
        return (rows + 1) % n, kinds
    assert n == 29
    with np.load("generated/hw1321/moves.npz") as data:
        sites, images, codes = (data[field] for field in ("sites", "images", "types"))
    rows = np.broadcast_to(np.arange(n, dtype=np.uint8), (len(codes), n)).copy()
    support = np.where(codes == 22, 4, codes)
    entries, columns = np.nonzero(np.arange(4) < support[:, None])
    rows[entries, sites[entries, columns]] = images[entries, columns]
    kinds = np.asarray([MOVE_CODES[int(code)] for code in codes])
    return (rows + 1) % n, kinds


def move_type_order(pool, fixed, rung):
    """Use move frequencies conditional on propagated prefix arcs and readers."""
    rows, kinds = catalogue(pool.n)
    sites = np.arange(pool.n)
    occurring = Counter(x for line in pool.case.crib for x in line if x is not None)
    allowed_rung = np.isin(kinds, RUNGS[rung])
    ranked = []
    for letter, move in enumerate(pool.moves):
        if any(fixed(lit) > 0 for lit in move.types):
            continue
        domains = np.zeros((pool.n, pool.n), dtype=np.bool_)
        for site, options in enumerate(move.inverse):
            chosen = next((old for old, lit in options.items() if fixed(lit) > 0), None)
            for old, lit in options.items():
                domains[site, old] = old == chosen if chosen is not None else fixed(lit) >= 0
        compatible = allowed_rung & (rows[:, pool.readers] != pool.readers[letter]).all(axis=1)
        compatible &= domains[sites, rows].all(axis=1)
        counts = np.bincount(kinds[compatible], minlength=5)
        if not counts.sum():
            continue
        choices = sorted((kind for kind, lit in enumerate(move.types) if fixed(lit) == 0),
                         key=lambda kind: (-counts[kind], kind))
        ranked.append((int(counts.sum()), -occurring[letter], letter, [move.types[k] for k in choices]))
    return [lit for *_, choices in sorted(ranked) for lit in choices]


def label_order(pool):
    counts = Counter(glyph for crib, line in zip(pool.case.crib, pool.case.ciphertext, strict=True)
                     for known, glyph in zip(crib, line, strict=True) if known is not None)
    order = sorted(range(pool.n), key=lambda glyph: (-counts[glyph], glyph))
    bits = {}
    for glyph in order:
        choices = pool.names.inverse[glyph]
        for offset, bit in reversed(list(enumerate(pool.names.bits(True, glyph)))):
            if abs(bit) > 1:
                ones = sum(bool(site & (1 << offset)) for site in choices)
                bits[bit] = bit if 2 * ones > len(choices) else -bit
    return list(bits.values())
