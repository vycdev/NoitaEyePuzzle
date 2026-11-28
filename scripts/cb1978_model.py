"""Exact cross-body clauses for the incremental Separator16 practice join."""
from collections import Counter
from itertools import combinations

from cm1959_model import Contradiction, ImpossibleCrib, move_domains, trie_crib
from jc1962_model import crib_geometry, crib_sites
from jl1966_model import IncrementalJoin, build as baseline_build
from mf1956_model import opening_tree

FAMILIES = "abc"
OTHER_GLYPH_AGES = 4


def neg(lit):
    return not lit if isinstance(lit, bool) else -lit


class CrossBodyJoin(IncrementalJoin):
    def __init__(self, case, geometry, preparation, mode, families):
        self.families = families
        self.body_pairs = tuple(combinations(range(len(case["ciphertext"])), 2))
        self.histories = dict.fromkeys(self.body_pairs, True)
        self.history_cache = {}
        self.compared = set()
        self.move_links = set()
        self.extra = Counter()
        super().__init__(case, geometry, preparation, mode)

    def clause(self, *lits):
        if any(lit is True for lit in lits):
            return
        unique = dict.fromkeys(lit for lit in lits if lit is not False)
        if not any(-lit in unique for lit in unique):
            self.f.add(list(unique))

    def space_flag(self, i):
        if i in self.labels:
            return self.labels[i] == self.space
        return self.hits[i][self.space_site]

    def advance_history(self, history, a, b):
        """Extend the exact same-prior-space-history indicator by one read."""
        if history is False or (type(a) is type(b) and a == b):
            return history
        if isinstance(a, bool) and isinstance(b, bool):
            return False  # They differ.
        if isinstance(b, bool):
            a, b = b, a
        elif not isinstance(a, bool) and a > b:
            a, b = b, a
        key = history, a, b
        if key in self.history_cache:
            return self.history_cache[key]
        result = self.f.new()
        self.history_cache[key] = result
        self.clause(-result, history)
        if isinstance(a, bool):
            agree = b if a else neg(b)
            self.clause(-result, agree)
            self.clause(neg(history), neg(agree), result)
        else:
            self.clause(-result, neg(a), b)
            self.clause(-result, a, neg(b))
            self.clause(neg(history), a, b, result)
            self.clause(neg(history), neg(a), neg(b), result)
        return result

    def cross_body(self, previous):
        """Compare aligned reads from separate branches of the opening tree."""
        for pair in self.body_pairs:
            left, right = (self.paths[i] for i in pair)
            history = self.histories[pair]
            for t in range(previous, min(self.active, len(left), len(right))):
                i, j = left[t], right[t]
                if history is False:
                    break
                a, b = self.space_flag(i), self.space_flag(j)
                key = min(i, j), max(i, j), history
                if i != j and key not in self.compared:
                    self.compared.add(key)
                    same = self.cells[i][1] == self.cells[j][1]
                    guards = [] if history is True else [neg(history)]
                    if "a" in self.families:
                        count = self.f.clauses
                        self.position_relation(self.hits[i], self.hits[j], 0, same, guards)
                        if same:
                            self.position_relation(self.hits[j], self.hits[i], 0, True, guards)
                        self.extra["a"] += self.f.clauses - count
                    if "c" in self.families:
                        count = self.f.clauses
                        self.clause(*guards, neg(a), b if same else neg(b))
                        if same:
                            self.clause(*guards, a, neg(b))
                        self.extra["c"] += self.f.clauses - count
                count = self.f.clauses
                history = self.advance_history(history, a, b)
                self.extra["history_definition"] += self.f.clauses - count
            self.histories[pair] = history

    def shared_move(self, previous):
        """Link reads of the card emitted at a space to the common move column."""
        n = self.n
        source = (self.space_site - 1) % n
        destinations = [(d, row[source]) for d, row in enumerate(self.moves) if source in row]
        for path in self.paths:
            for t in range(previous, min(self.active, len(path))):
                j = path[t]
                glyph = self.cells[j][1]
                intervening = []
                for u in range(t - 1, max(-1, t - n - 1), -1):
                    i = path[u]
                    flag = self.space_flag(i)
                    same = self.cells[i][1] == glyph
                    if flag is not False and (same or t - u <= OTHER_GLYPH_AGES):
                        if (i, j) not in self.move_links:
                            self.move_links.add((i, j))
                            count = self.f.clauses
                            for d, arc in destinations:
                                hit = self.hits[j].get((d - (t - u - 1)) % n)
                                if hit is not None or same:
                                    self.clause(neg(flag), *intervening,
                                                False if arc is None else -arc,
                                                (False if hit is None else hit) if same else -hit)
                            self.extra["b"] += self.f.clauses - count
                    if flag is True:
                        break
                    if flag is not False:
                        intervening.append(flag)

    def extend(self, horizon):
        previous = self.active
        super().extend(horizon)
        if "a" in self.families or "c" in self.families:
            self.cross_body(previous)
        if "b" in self.families:
            self.shared_move(previous)

    def shape(self):
        return super().shape() | dict(engine="jc1978-v1", families=self.families,
                                      additional_clauses=dict(self.extra),
                                      aligned_pairs=len(self.compared),
                                      return_pairs=len(self.move_links))


def build(case, mode="first", families=FAMILIES):
    if not families:
        return baseline_build(case, mode)
    if set(families) - set(FAMILIES):
        raise ValueError("Unknown clause family")
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(dict(case, move=[]), fixed, edges)
        return CrossBodyJoin(case, (cells, paths, internal, labels, boards, edges),
                             (domains, origin, delta, fixed, moves), mode, families)
    except Contradiction as error:
        return ImpossibleCrib(error)
