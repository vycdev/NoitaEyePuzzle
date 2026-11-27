"""Exact existential projection of legal toy puzzle keys onto named source texts."""

from itertools import combinations, permutations
from math import perm
from time import process_time

import numpy as np
from pysat.solvers import Solver

from un1893_core import menu
from un1893_source import Frame


def anchored(family):
    return family in ("L1249", "W4")


def canonical(text, family):
    labels = {0: 0} if anchored(family) else {}
    result = []
    for x in text:
        result.append(labels.setdefault(x, len(labels)))
    return tuple(result)


def replay_prefix(frame, nodes, n, c, x, q, rows, readers):
    decks = []
    for v, (parent, label, _, _) in enumerate(frame.nodes[:nodes]):
        if parent < 0:
            deck = q
        else:
            previous = decks[parent]
            move = rows[x[frame.nodes[parent][1]]]
            deck = [previous[(move[d] + 1) % n] for d in range(n)]
        if deck[readers[x[label]]] != c[v]:
            return False
        decks.append(deck)
    return True


class Clauses:
    def __init__(self):
        self.high = 0
        self.rows = []

    def bit(self):
        self.high += 1
        return self.high

    def choice(self, n):
        variables = [self.bit() for _ in range(n)]
        self.rows.append(variables)
        self.rows.extend([-i, -j] for i, j in combinations(variables, 2))
        return variables

    def permutation(self, n):
        matrix = [self.choice(n) for _ in range(n)]
        for column in zip(*matrix):
            self.rows.extend([-i, -j] for i, j in combinations(column, 2))
        return matrix

    def link(self, guard, target, source):
        self.rows.extend([-guard, -b, a] for a, b in zip(target, source, strict=True))

    def either_link(self, left, right, target, source):
        self.rows.extend([-left, -right, -b, a] for a, b in zip(target, source, strict=True))


class Puzzle(Clauses):
    def __init__(self, frame, n, alphabet, family, glyphs, dose, allowed, *, symmetry=True):
        super().__init__()
        self.n, self.a, self.family = n, alphabet, family
        self.frame, self.glyphs, self.dose = frame, glyphs, dose
        self.allowed = allowed
        self.nodes_count = frame.end_at[dose]
        self.text = [self.choice(alphabet) for _ in range(dose)]
        self.readers = [self.choice(n) for _ in range(alphabet)]
        for column in zip(*self.readers):
            self.rows.extend([-i, -j] for i, j in combinations(column, 2))
        self.reset = self.permutation(n)
        if symmetry:
            # Rotations suffice for reachability of every projected plaintext.
            # Free rows also permit arbitrary coordinate renaming, spelling q=I.
            if family == "free":
                self.rows.extend([self.reset[i][i]] for i in range(n))
            else:
                self.rows.append([self.readers[0][0]])
            self.canonical_letter_order()
        self.moves = [self.permutation(n) for _ in range(alphabet)]
        for letter, matrix in enumerate(self.moves):
            if letter == 0 and anchored(family):
                self.rows.extend([matrix[d][d]] for d in range(n))
            elif family != "free":
                selectors = []
                for move in allowed:
                    picked = self.bit()
                    selectors.append(picked)
                    self.rows.extend([-picked, matrix[d][j]] for d, j in enumerate(move))
                self.rows.append(selectors)
        # Only one state per shared prefix and one transition shared by all its children.
        children = sorted({parent for parent, _, _, _ in frame.nodes[:self.nodes_count] if parent >= 0})
        after = {-1: self.reset}
        for parent in children:
            grandparent, text_id, _, _ = frame.nodes[parent]
            before = after[grandparent]
            chosen = self.permutation(n)
            for letter, p in enumerate(self.text[text_id]):
                for d in range(n):
                    self.link(p, chosen[d], self.moves[letter][d])
            state = self.permutation(n)
            for d in range(n):
                for j in range(n):
                    self.link(chosen[d][j], state[d], before[(j + 1) % n])
            after[parent] = state
        for i, (parent, text_id, _, _) in enumerate(frame.nodes[:self.nodes_count]):
            deck = after[parent]
            glyph = glyphs[i]
            for x, letter in enumerate(self.text[text_id]):
                self.rows.extend([-letter, -r, deck[d][glyph]]
                                 for d, r in enumerate(self.readers[x]))

    def canonical_letter_order(self):
        offset = int(anchored(self.family))
        prior = [None] * self.a
        for row in self.text:
            new = [None] * self.a
            for idx in range(offset, self.a):
                if idx > offset:
                    if prior[idx - 1] is None:
                        self.rows.append([-row[idx]])
                    else:
                        self.rows.append([-row[idx], prior[idx - 1]])
                seen = self.bit()
                new[idx] = seen
                self.rows.append([-row[idx], seen])
                if prior[idx] is None:
                    self.rows.append([-seen, row[idx]])
                else:
                    self.rows.extend(([-prior[idx], seen], [-seen, row[idx], prior[idx]]))
            prior = new

    def witness(self, assignment):
        positive = set(x for x in assignment if x > 0)

        def decode(matrix):
            return [next(p for p, lit in enumerate(row) if lit in positive) for row in matrix]

        plain = tuple(decode(self.text))
        reset = decode(self.reset)
        readers = decode(self.readers)
        moves = [tuple(decode(matrix)) for matrix in self.moves]
        assert sorted(reset) == list(range(self.n))
        assert len(set(readers)) == self.a
        assert all(sorted(row) == list(range(self.n)) for row in moves)
        if anchored(self.family):
            assert moves[0] == tuple(range(self.n))
            assert all(row in self.allowed for row in moves[1:])
        assert replay_prefix(self.frame, self.nodes_count, self.n, self.glyphs, plain,
                             reset, moves, readers)
        return plain

    def block(self, plain):
        return [-row[x] for row, x in zip(self.text, plain, strict=True)]


def mappings(plain, alphabet, family):
    offset = int(anchored(family))
    used = max(plain, default=-1) + 1
    remaining = max(0, used - offset)
    names = permutations(range(offset, alphabet), remaining)
    fixed = (0,) if offset else ()
    return (fixed + row for row in names)


class Scores:
    """Score a full naming orbit without enumerating physical key completions."""

    def __init__(self, frame, model, length):
        self.frame = frame
        self.a = model.a
        self.table = model.table()
        self.terms = list(zip(frame.previous[:length], frame.exclude[:length], strict=True))

    def evaluate(self, texts):
        a = self.a
        padded = np.pad(texts, ((0, 0), (2, 0)), constant_values=a)
        score = np.zeros(len(texts))
        for i, (previous, excluded) in enumerate(self.terms):
            context = tuple(j + 2 for j in previous)
            p, q = ((0, 1) + context)[-2:]
            probs = self.table[padded[:, p], padded[:, q]]
            rows = np.arange(len(texts))
            current = probs[rows, texts[:, i]]
            excluded_prob = sum(probs[rows, texts[:, j]] for j in excluded)
            score += np.log2(current) - np.log2(1 - excluded_prob)
        return score

    def orbit(self, plain, family):
        labels = np.array(list(mappings(plain, self.a, family)), dtype=np.int8)
        texts = labels[:, plain]
        return texts, self.evaluate(texts)


def census(frame, n, a, family, glyphs, truth, dose, model, cpu_cap, projection_cap):
    start = process_time()
    score = Scores(frame, model, dose)
    truth = np.array(truth[:dose], dtype=np.int8)
    true_score = float(score.evaluate(truth[np.newaxis, :])[0])
    anonymous = canonical(truth, family)
    allowed = set(menu(n, family)) if anchored(family) else frozenset()
    puzzle = Puzzle(frame, n, a, family, glyphs, dose, allowed)
    counts = dict(projected=0, named=0, better=0, tied_other=0, conflicts=0)
    epsilon = 1e-9
    complete = False
    why = "cpu"
    with Solver(name="cadical195", bootstrap_with=puzzle.rows) as solver:
        # The plant and its rename orbit are already certified by its full replay.
        # Counting starts with this known feasible projection and blocks only text.
        plain = anonymous
        while True:
            texts, scores = score.orbit(plain, family)
            expected = perm(a - int(anchored(family)),
                            max(0, max(plain, default=-1) + 1 - int(anchored(family))))
            assert len(texts) == expected
            counts["projected"] += 1
            counts["named"] += len(texts)
            counts["better"] += int(np.sum(scores > true_score + epsilon))
            same = int(np.sum(np.abs(scores - true_score) <= epsilon))
            counts["tied_other"] += same - int(plain == anonymous)
            solver.add_clause(puzzle.block(plain))
            if counts["projected"] >= projection_cap:
                why = "projection_cap"
                break
            while process_time() - start < cpu_cap:
                solver.conf_budget(256)
                result = solver.solve_limited()
                if result is not None:
                    break
            else:
                break
            if not result:
                complete = True
                why = "exhausted"
                break
            plain = puzzle.witness(solver.get_model())
            assert plain == canonical(plain, family) and plain != anonymous
        counts["conflicts"] = solver.accum_stats()["conflicts"]
    counts["model_top"] = ("loses" if counts["better"] else
                           "tied" if complete and counts["tied_other"] else
                           "strict" if complete else "unknown")
    return dict(**counts, complete=complete, stop=why, independent_letters=dose,
                physical_letters=sum(frame.ids[m, p] < dose for m, length in enumerate(frame.lengths)
                                     for p in range(length)),
                observations=puzzle.nodes_count, variables=puzzle.high,
                true_source_bits=round(-true_score, 6), cpu_seconds=round(process_time() - start, 6))


def tiny_oracle():
    """Compare every projected solution, including all compatible naming orbits."""
    from un1893_core import emit
    text = [[0, 1, 0], [0, 0, 1]]
    frame = Frame((3, 3), ((0, 1, 1),), (((0, 1), (1, 2)),))
    expected = {}
    for family in ("L1249", "W4", "free"):
        n, a = 4, 2
        reset = list(range(n))
        rows = [tuple(range(n)), (1, 2, 0, 3)]
        sites = (0, 2)
        cipher = emit(text, reset, rows, sites)
        glyphs = [cipher[m][p] for _, _, m, p in frame.nodes]
        allowed = set(menu(n, family))
        brute = set()
        for q in permutations(range(n)):
            for readers in permutations(range(n), a):
                options = [(tuple(range(n)),)] if anchored(family) else [allowed]
                for first in options[0]:
                    for second in allowed:
                        # Direct per-glyph decode, independently advancing physical decks.
                        plain = {}
                        for m, line in enumerate(cipher):
                            deck = list(q)
                            for p, glyph in enumerate(line):
                                x = next((x for x in range(a) if deck[readers[x]] == glyph), None)
                                key = frame.ids[m, p]
                                if x is None or (key in plain and plain[key] != x):
                                    break
                                plain[key] = x
                                advance = deck[1:] + deck[:1]
                                deck = [advance[d] for d in (first, second)[x]]
                            else:
                                continue
                            break
                        else:
                            brute.add(tuple(plain[i] for i in range(frame.class_count)))
        sat = set()
        puzzle = Puzzle(frame, n, a, family, glyphs, frame.class_count, allowed)
        with Solver(name="cadical195", bootstrap_with=puzzle.rows) as solver:
            while solver.solve():
                plain = puzzle.witness(solver.get_model())
                for names in mappings(plain, a, family):
                    sat.add(tuple(names[x] for x in plain))
                solver.add_clause(puzzle.block(plain))
        assert sat == brute, (family, sat, brute)
        expected[family] = len(sat)
    return expected
