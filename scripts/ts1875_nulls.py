"""Build and score the geometry-matched Noita crib controls."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random

from ts1875_practice import LAWS, encode, seed
from ts1875_tree import forks, score, tree, trim


SHIFT_DRAWS = 255
TIE_DRAWS = 255
TREE_DRAWS = 64


def shape_text(node, caps, label):
    rng = Random(seed(f"shape/{label}/text"))
    result = [None] * len(caps)

    def visit(child, prefix):
        if isinstance(child, int):
            result[child] = prefix + "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=caps[child] - len(prefix)))
        else:
            depth, kids = child
            stem = prefix + "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=depth - len(prefix)))
            for letter, kid in zip(rng.sample("abcdefghijklmnopqrstuvwxyz", len(kids)), kids, strict=True):
                visit(kid, stem + letter)

    visit(node, "")
    return result


def tree_orders(pairs, caps):
    swapped = [(a, b, {20: 24, 24: 20}.get(depth, depth)) for a, b, depth in pairs]
    assert Counter(d for _, _, d in pairs) == Counter(d for _, _, d in swapped)
    panels = {}
    for name, depths in (("same", pairs), ("swapped", swapped)):
        practice = []
        node = tree(depths, len(caps))
        for law in LAWS:
            clear = shape_text(node, caps, f"{name}/{law}")
            packet, _ = encode(clear, law, f"null/{name}")
            assert forks(packet) == tuple(depths)
            practice.append(packet)
        table = {(a, b): d for a, b, d in depths}
        rng = Random(seed(f"null/{name}/relabel"))
        seen, rows = set(), []
        while len(rows) < TREE_DRAWS:
            order = tuple(rng.sample(range(len(caps)), len(caps)))
            if order in seen or order == tuple(range(len(caps))):
                continue
            seen.add(order)
            packet = practice[len(rows) % len(practice)]
            relabelled = forks([packet[i] for i in order])
            assert all(d == table[tuple(sorted((order[a], order[b])))] for a, b, d in relabelled)
            rows.append(dict(order=order, pairs=relabelled, law=LAWS[len(rows) % len(practice)]))
        panels[name] = dict(base_pairs=depths, draws=rows)
    return panels


def shifts(windows, pairs, caps):
    pair_forks = {(a, b): d for a, b, d in pairs}
    grouped = defaultdict(list)
    for i, (a, p, b, q, width) in enumerate(windows):
        grouped[a, b, q - p].append(i)
    options = []
    for (a, b, _), group in grouped.items():
        low = max(-12, *(pair_forks[a, b] + 1 - windows[i][3] for i in group))
        high = min(12, *(caps[b] - windows[i][3] - windows[i][4] for i in group))
        alternatives = [delta for delta in range(low, high + 1) if delta]
        assert alternatives
        options.append((group, alternatives))
    rng = Random(seed("null/offsets"))
    for _ in range(SHIFT_DRAWS):
        moved = [None] * len(windows)
        for group, alternatives in options:
            shift = rng.choice(alternatives)
            for i in group:
                a, p, b, q, width = windows[i]
                moved[i] = (a, p, b, q + shift, width)
        yield moved


def shuffled_pairs(ties, pairs, caps):
    by_pair = {(a, b): d for a, b, d in pairs}
    observed = Counter((by_pair[a, b], p) for a, b, p in ties)
    options = {}
    for depth, clock in observed:
        options[depth, clock] = [(a, b, clock) for a, b in combinations(range(len(caps)), 2)
                                 if clock < min(caps[a], caps[b]) and by_pair[a, b] == depth]
    rng = Random(seed("null/tie_pairs"))
    for _ in range(TIE_DRAWS):
        yield sorted(row for key, count in sorted(observed.items())
                     for row in rng.sample(options[key], count))


class DrawScorer:
    """Index shared geometry once and score each randomization from its hits."""

    def __init__(self, draws, is_window):
        self.number = len(draws)
        self.cells = defaultdict(list)
        for i, draw in enumerate(draws):
            for geometry in draw:
                self.cells[tuple(geometry)].append(i)
        self.is_window = is_window
        self.histogram = Counter()
        self.maxima = [0] * len(draws)

    def add(self, rows):
        counts = {}
        if self.is_window:
            for (a, p, b, q, width), draw_indices in self.cells.items():
                if (p + width <= len(rows[a]) and q + width <= len(rows[b])
                        and rows[a][p:p + width] == rows[b][q:q + width]):
                    for i in draw_indices:
                        counts[i] = counts.get(i, 0) + 1
        else:
            for (a, b, p), draw_indices in self.cells.items():
                if p < min(len(rows[a]), len(rows[b])) and rows[a][p] == rows[b][p]:
                    for i in draw_indices:
                        counts[i] = counts.get(i, 0) + 1
        self.histogram[0] += self.number - len(counts)
        self.histogram.update(counts.values())
        for i, n in counts.items():
            self.maxima[i] = max(self.maxima[i], n)

    def summary(self):
        return dict(hist=self.histogram, maxima=self.maxima)


def planned(geometry):
    pairs = list(map(tuple, geometry["pairs"]))
    caps = geometry["lengths"]
    windows = list(map(tuple, geometry["windows"]))
    ties = list(map(tuple, geometry["ties"]))
    shifted = list(shifts(windows, pairs, caps))
    shuffled = list(shuffled_pairs(ties, pairs, caps))
    return dict(tree=tree_orders(pairs, caps), shifted=shifted, shuffled=shuffled)


def controls(rows, windows, ties, orders, caps, w_hist, t_hist):
    for order in orders:
        permuted = [rows[original][:caps[i]] for i, original in enumerate(order)]
        values = score(permuted, windows, ties)
        w_hist[values["w"]] += 1
        t_hist[values["t"]] += 1


def correctness():
    rows = ["aaxyz", "aaxyz", "abdyz"]
    windows = [[(0, 2, 1, 2, 3)], [(0, 2, 2, 2, 3)], [(0, 3, 2, 3, 2)]]
    ties = [[(0, 1, 2), (0, 2, 2)], [(1, 2, 4)], [(0, 1, 4), (0, 2, 4)]]
    for draws, is_window, field in ((windows, True, "w"), (ties, False, "t")):
        engine = DrawScorer(draws, is_window)
        engine.add(rows)
        expected = [score(rows, d if is_window else (), () if is_window else d)[field]
                    for d in draws]
        assert engine.maxima == expected
        assert +engine.histogram == Counter(expected)
    return 2
