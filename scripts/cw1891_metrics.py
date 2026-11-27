"""Count supplied cells, adjacent letter pairs and move-row exposures."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, pairwise
from random import Random

from cr1768_geometry import opening_edges, partition, positions, window_edges

DESIGNS = ("tree_prefixes", "shortest_first", "post_fork_blocks")
DOSES = (10, 25, 50, 100, 200, 300, 400, 600)
QUOTAS = (360, 480, 600)
METRICS = ("cells", "distinct_pairs", "min_adjacent_uses", "zero_adjacent_rows",
           "adjacent_uses", "min_first_uses", "zero_first_rows")
LOWER_IS_BETTER = {"zero_adjacent_rows", "zero_first_rows"}


class Geometry:
    def __init__(self, lengths, forks, ties):
        self.lengths = lengths
        self.cells = positions(lengths)
        self.index = {cell: i for i, cell in enumerate(self.cells)}
        self.forks = forks
        opening = opening_edges(forks)
        self.opening_labels = partition(self.cells, opening)
        self.labels = partition(self.cells, opening + ties)
        self.classes = defaultdict(list)
        for i, label in enumerate(self.labels):
            self.classes[label].append(i)
        self.linked = defaultdict(set)
        for left, right in ties:
            a, b = self.index[tuple(left)], self.index[tuple(right)]
            self.linked[a].add(b)
            self.linked[b].add(a)
        self.edges = [(self.index[m, i], self.index[m, i + 1])
                      for m, length in enumerate(lengths) for i in range(length - 1)]

    def close(self, direct):
        return {i for label in {self.labels[i] for i in direct} for i in self.classes[label]}

    def one_hop(self, direct):
        return direct | {j for i in direct for j in self.linked[i]}

    def prefix(self, cuts):
        return {self.index[m, i] for m, k in enumerate(cuts) for i in range(k)}

    def orders(self):
        root_order = sorted(range(len(self.cells)), key=lambda i: tuple(reversed(self.cells[i])))
        distinct = {}
        for i in root_order:
            distinct.setdefault(self.opening_labels[i], i)
        shortest = sorted(range(len(self.cells)),
                          key=lambda i: (self.lengths[self.cells[i][0]], *self.cells[i]))
        last_fork = [0] * len(self.lengths)
        for a, b, depth in self.forks:
            for m in (a, b):
                last_fork[m] = max(last_fork[m], depth)
        post_fork = [i for i, (m, t) in enumerate(self.cells) if t > last_fork[m]]
        post_fork.sort(key=lambda i: (self.cells[i][1] - last_fork[self.cells[i][0]],
                                      self.cells[i][0]))
        return dict(zip(DESIGNS, (list(distinct.values()), shortest, post_fork), strict=True))


def distinct(supplied, edges, values):
    return {(values[i], values[j]) for i, j in edges if i in supplied and j in supplied}


def measure(text, geometry, direct, effective):
    values = [letter for row in text for letter in row]
    source_counts = [Counter() for _ in range(27)]
    pair_sets = {"original": set(), "effective": set()}
    for i, j in geometry.edges:
        x, y = values[i], values[j]
        counts = source_counts[x]
        counts["original" if i in direct else "copied" if i in effective else "other_hidden"] += 1
        if i in effective and j in effective:
            counts["known_transitions"] += 1
            pair_sets["effective"].add((x, y))
        if i in direct and j in direct:
            counts["original_transitions"] += 1
            pair_sets["original"].add((x, y))
    keys = ("original", "copied", "other_hidden", "known_transitions", "original_transitions")
    rows = [{k: row[k] for k in keys} for row in source_counts]
    active = [r for r in rows if r["original"] + r["copied"] + r["other_hidden"]]
    first = [r["original"] + r["copied"] for r in active]
    adjacent = [r["known_transitions"] for r in active]
    return dict(cells=len(effective), distinct_pairs=len(pair_sets["effective"]),
                min_adjacent_uses=min(adjacent), zero_adjacent_rows=adjacent.count(0),
                adjacent_uses=sum(adjacent), min_first_uses=min(first),
                zero_first_rows=first.count(0), original_pairs=len(pair_sets["original"]),
                structural_pairs=len(distinct(effective, geometry.edges, geometry.labels)),
                acting_rows=len(active), rows=rows)


def geometry_for(packet, windows, forks):
    lengths = list(map(len, packet["ciphertext"]))
    return Geometry(lengths, forks, window_edges(windows))


def shuffle(text, geometry, tag):
    """Swap equal-multiplicity classes while keeping all ties and no-double edges."""
    labels = geometry.labels
    values = [x for row in text for x in row]
    letters = {label: values[label] for label in geometry.classes}
    signatures = defaultdict(list)
    class_signature = {}
    for label, cells in sorted(geometry.classes.items()):
        counts = Counter(geometry.cells[i][0] for i in cells)
        signature = tuple(sorted(counts.items()))
        signatures[signature].append(label)
        class_signature[label] = signature
    neighbors = defaultdict(set)
    exclusions = geometry.edges + [(geometry.index[a, t], geometry.index[b, t])
                                  for a, b, t in geometry.forks]
    for i, j in exclusions:
        neighbors[labels[i]].add(labels[j])
        neighbors[labels[j]].add(labels[i])
    assert all(len({values[i] for i in cells}) == 1 for cells in geometry.classes.values())
    assert all(label not in peers for label, peers in neighbors.items())
    seed = int.from_bytes(sha256(f"Noita/1891/{tag}/shuffle".encode()).digest()[:16], "big")
    rng = Random(seed)

    def swap(a, b):
        left, right = letters[a], letters[b]
        if left == right:
            return False
        if any(letters[i] == right for i in neighbors[a] - {b}):
            return False
        if any(letters[i] == left for i in neighbors[b] - {a}):
            return False
        letters[a], letters[b] = right, left
        return True

    def stir(passes):
        for group in signatures.values():
            if len(group) > 1:
                for _ in range(passes * len(group)):
                    swap(*rng.sample(group, 2))

    # Natural practice plaintext contains doubles even when its glyphs do not.
    # Every accepted swap clears all conflicts at its two endpoints.
    bad_edges = [(a, b) for a, peers in sorted(neighbors.items())
                 for b in sorted(peers) if a < b and letters[a] == letters[b]]
    for a, b in bad_edges:
        if letters[a] != letters[b]:
            continue
        choices = [(label, peer) for label in (a, b)
                   for peer in signatures[class_signature[label]] if peer != label]
        for _ in range(20):
            rng.shuffle(choices)
            if letters[a] != letters[b] or any(swap(label, peer) for label, peer in choices):
                break
            stir(1)
        else:
            raise ValueError(f"No same-signature double repair in {tag} for {(a, b)}")

    stir(30)
    output = [[letters[labels[geometry.index[m, i]]] for i in range(length)]
              for m, length in enumerate(geometry.lengths)]
    assert all(Counter(old) == Counter(new) for old, new in zip(text, output, strict=True))
    assert all(a != b for row in output for a, b in pairwise(row))
    assert all(output[a][:t] == output[b][:t] and output[a][t] != output[b][t]
               for a, b, t in geometry.forks)
    return output, sum(a != b for old, new in zip(text, output, strict=True)
                       for a, b in zip(old, new, strict=True))


def first_reaching(curve, metric, target):
    for dose, values in enumerate(curve):
        if metric in LOWER_IS_BETTER:
            if values[metric] <= target:
                return dose
        elif values[metric] >= target:
            return dose
    return None


def concordance(rows, metric):
    """Pairwise read-versus-miss order, with a tied pair counting half."""
    def direction(a, b):
        x, y = a[metric], b[metric]
        if metric in LOWER_IS_BETTER:
            x, y = y, x
        return (x > y) - (x < y)

    comparisons = [direction(a, b) for a, b in combinations(rows, 2) if a["read"] and not b["read"]]
    comparisons += [direction(b, a) for a, b in combinations(rows, 2) if b["read"] and not a["read"]]
    wins, ties = comparisons.count(1), comparisons.count(0)
    return dict(wins=wins, ties=ties, comparisons=len(comparisons),
                concordance=(wins + ties / 2) / len(comparisons))
