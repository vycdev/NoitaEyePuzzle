"""Ciphertext-only corroboration of Noita copy windows and repair branches."""
from collections import defaultdict
from itertools import combinations

TRIM = 4
RULES = {
    "C0": "Four-cell trim only",
    "C1": "At least two distinct direct window-offset supports",
    "C2": "Pair directly active in every listed repair",
    "C2b": "Pair directly active in at least two listed repairs",
    "C3": "A neighbouring offset in the same window also survives the trim as a direct pair",
    "C4": "An alternate path in the trimmed core using fixed background and windows other than the direct supports",
}


def pair_at(window, offset):
    return tuple(sorted(((window["i"], window["s"] + offset),
                         (window["j"], window["t"] + offset))))


def pairs(groups):
    return {pair for group in groups for pair in combinations(sorted(map(tuple, group)), 2)}


def partition(lengths, edges):
    parent = {(b, t): (b, t) for b, n in enumerate(lengths) for t in range(n)}

    def find(cell):
        while cell != parent[cell]:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for a, b in edges:
        parent[find(b)] = find(a)
    groups = defaultdict(list)
    for cell in parent:
        groups[find(cell)].append(cell)
    return sorted(groups.values())


def close_intersect(lengths, background, direct, holes):
    base = partition(lengths, background)
    class_of = {cell: i for i, group in enumerate(base) for cell in group}
    indexed = [(a, b, class_of[a], class_of[b]) for a, b in sorted(direct)]
    branches = {tuple((i, j) for a, b, i, j in indexed if a not in h and b not in h)
                for h in holes}
    assert branches
    labels = [0] * len(base)
    for branch in sorted(branches):
        collapsed = partition([len(base)], (((0, i), (0, j)) for i, j in branch))
        branch_labels = {i: g for g, group in enumerate(collapsed) for _, i in group}
        ids = {}
        labels = [ids.setdefault((label, branch_labels[i]), len(ids)) for i, label in enumerate(labels)]
    groups = defaultdict(list)
    for old, label in enumerate(labels):
        groups[label].extend(base[old])
    return sorted(sorted(g) for g in groups.values())


def direct_supports(windows):
    supports = defaultdict(list)
    assert len({w["id"] for w in windows}) == len(windows)
    for w in windows:
        for t in range(w["n"]):
            supports[pair_at(w, t)].append((w["id"], t, min(t, w["n"] - 1 - t)))
    return dict(supports)


class Evidence:
    def __init__(self, geometry, windows, repairs):
        self.lengths = geometry["lengths"]
        self.background = [tuple(map(tuple, pair)) for pair in geometry["S3"]["fixed_background"]]
        self.windows = {w["id"]: w for w in windows}
        self.holes = [set(map(tuple, edit)) for edit in repairs]
        assert repairs
        self.direct = direct_supports(windows)
        self.trimmed = {p for p, supports in self.direct.items() if min(s[2] for s in supports) > TRIM}
        # A repair removes a physical endpoint and every direct support using it.
        touched = defaultdict(set)
        for index, holes in enumerate(self.holes):
            for cell in holes:
                touched[cell].add(index)
        self.active = {p: len(repairs) - len(touched[p[0]] | touched[p[1]]) for p in self.direct}

    def neighbour(self, pair, eligible):
        for window_id, offset, _ in self.direct[pair]:
            window = self.windows[window_id]
            for t in (offset - 1, offset + 1):
                if 0 <= t < window["n"] and pair_at(window, t) in eligible:
                    return True
        return False

    def audit(self):
        n = len(self.holes)
        for pair, support in sorted(self.direct.items()):
            yield dict(pair=pair, supports=support, direct_supports=len(support),
                       windows=len({s[0] for s in support}), repairs=self.active[pair],
                       repair_fraction=self.active[pair] / n, neighbouring_direct=self.neighbour(pair, self.direct),
                       neighbouring_trimmed=self.neighbour(pair, self.trimmed), survives_trim=pair in self.trimmed)

    def groups(self, rule):
        if rule == "untrimmed":
            selected = self.direct
        elif rule == "C0":
            selected = self.trimmed
        elif rule == "C1":
            selected = {p for p in self.trimmed if len(self.direct[p]) >= 2}
        elif rule == "C2":
            selected = {p for p in self.trimmed if self.active[p] == len(self.holes)}
        elif rule == "C2b":
            selected = {p for p in self.trimmed if self.active[p] >= 2}
        elif rule == "C3":
            selected = {p for p in self.trimmed if self.neighbour(p, self.trimmed)}
        elif rule == "C4":
            selected = self.alternate_paths()
        else:
            raise ValueError(rule)
        return close_intersect(self.lengths, self.background, selected, self.holes)

    def alternate_paths(self):
        sources = {p: frozenset(s[0] for s in self.direct[p]) for p in self.trimmed}
        by_source = defaultdict(set)
        for pair, windows in sources.items():
            by_source[windows].add(pair)
        selected = set()
        for windows, candidates in by_source.items():
            independent_edges = [p for p, ids in sources.items() if ids - windows]
            independent_pairs = pairs(close_intersect(self.lengths, self.background, independent_edges, self.holes))
            selected.update(candidates & independent_pairs)
        return selected


def score(groups, crib, truth=None):
    tied = pairs(groups)
    implied = conflicts = 0
    for g in groups:
        letters = {crib[b][t] for b, t in g if crib[b][t] is not None}
        if len(letters) == 1:
            implied += sum(crib[b][t] is None for b, t in g)
        conflicts += len(letters) > 1
    row = dict(pairs=len(tied), classes=len(groups), tied_classes=sum(len(g) > 1 for g in groups),
               implied=implied, conflicting_crib_classes=conflicts)
    if truth is not None:
        row["wrong_pairs"] = sum(truth[a][x] != truth[b][y] for (a, x), (b, y) in tied)
    return row
