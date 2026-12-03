"""Exact power with supplied rooted triplets and complete quartet signatures."""

import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import reduce
from itertools import combinations, permutations, product
from operator import and_
from pathlib import Path

from quartet_screen import LEAVES, TreeBank, digest, paths, protocol_digest, save, utc
from replay import RHO, catalogue, code, direction
from root_census import fraction_value


DOSES = (0, 1, 2, 4, 8)
TRIPLES = tuple(combinations(LEAVES, 3))
FULL = (1 << 9) - 1


def tree_triplets(tree):
    location = {leaf: path for path, leaf in paths(tree) if isinstance(leaf, int)}

    def depth(pair):
        a, b = map(location.__getitem__, pair)
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                return i
        raise AssertionError("distinct leaf paths must diverge")

    return tuple(max(combinations(three, 2), key=depth) for three in TRIPLES)


def graph_triplets(graph):
    distances = {}
    for leaf in (*LEAVES, RHO):
        local = {leaf: 0}
        for child, parent in direction(graph, leaf, None):
            if parent is not None:
                local[child] = 1 + local[parent]
        distances[leaf] = local
    result = []
    for triple in TRIPLES:
        alternatives = []
        for a, b in combinations(triple, 2):
            c, = set(triple) - {a, b}
            alternatives.append((distances[a][b] + distances[c][RHO], (a, b)))
        alternatives.sort()
        assert alternatives[0][0] < alternatives[1][0] == alternatives[2][0]
        result.append(alternatives[0][1])
    return tuple(result)


def distribution_by_truth(answers, root):
    supports = [sum(1 << i for i, value in enumerate(row) if value == row[root]) for row in answers]
    assert reduce(and_, supports) == 1 << root
    weights = Counter(supports)
    current = Counter({FULL: 1})
    states = {0: current}
    for k in range(1, max(DOSES) + 1):
        new = Counter()
        for old, n in current.items():
            for hit, m in weights.items():
                new[old & hit] += n * m
        assert all(mask >> root & 1 for mask in new)
        assert sum(new.values()) == len(TRIPLES) ** k
        if k in DOSES:
            states[k] = new
        current = new
    assert states[1] == Counter(supports)
    assert states[2] == Counter(a & b for a, b in product(supports, repeat=2))
    return states


def classes(bank):
    grouped = defaultdict(list)
    for i, signature in enumerate(bank.signatures):
        grouped[frozenset(signature)].append(i)
    signatures = list(grouped)
    groups = list(grouped.values())
    assert len(signatures) == 105 and all(len(g) == 9 for g in groups)
    lookup = {tree: i for i, group in enumerate(groups) for tree in group}
    graphs = catalogue()
    triplets = []
    for i, tree in enumerate(bank.trees):
        res = tree_triplets(tree)
        assert res == graph_triplets(graphs[bank.names[i]])
        triplets.append(res)
    observations = []
    for group in groups:
        answers = tuple(zip(*(triplets[i] for i in group)))
        observations.append([distribution_by_truth(answers, j) for j in range(len(group))])
    pairs = {(lookup[i], lookup[j]) for i, moves in enumerate(bank.moves) for j in moves}
    return signatures, groups, observations, pairs


def pair_orbits(signatures, pairs):
    index = {t: i for i, t in enumerate(signatures)}
    splits = set().union(*signatures)
    maps = []
    for perm in permutations(LEAVES):
        mapping = {split: code(tuple(tuple(perm[int(i)] for i in half) for half in split.split("|")))
                   for split in splits}
        maps.append([index[frozenset(mapping[s] for s in tree)] for tree in signatures])
    pending = set(pairs)
    while pending:
        a, b = min(pending)
        orbit = sorted({(m[a], m[b]) for m in maps})
        assert set(orbit) <= pending
        yield (a, b), orbit
        pending.difference_update(orbit)


def connection_masks(bank, left, right):
    return [sum(1 << j for j, b in enumerate(right) if b in bank.moves[a]) for a in left]


def pair_power(bank, left, right, sample_a, sample_b, same):
    link_masks = connection_masks(bank, left, right)
    reachable = [0] * (FULL + 1)
    for mask in range(1, FULL + 1):
        low = mask & -mask
        reachable[mask] = reachable[mask ^ low] | link_masks[low.bit_length() - 1]

    def passes(a, b):
        return bool(reachable[a] & b) and (not same or not a & b)

    results = []
    for k in DOSES:
        positive = Counter()
        far = 0
        for i, from_root in enumerate(left):
            left_sets = sample_a[i][k]
            for j, to_root in enumerate(right):
                if from_root == to_root:
                    assert same and all(a & b for a, b in product(left_sets, sample_b[j][k]))
                    continue
                right_sets = sample_b[j][k]
                successful_pairs = sum(n * m for a, n in left_sets.items()
                                       for b, m in right_sets.items() if passes(a, b))
                if link_masks[i] >> j & 1:
                    positive[len(bank.moves[from_root])] += successful_pairs
                else:
                    far += successful_pairs
        results.append((positive, far))
    return results


def main():
    started = utc()
    clock = time.perf_counter()
    bank = TreeBank()
    signatures, groups, samples, pairs = classes(bank)
    aggregates = [(Counter(), 0) for _ in DOSES]
    orbits = []
    for (a, b), orbit in pair_orbits(signatures, pairs):
        numbers = pair_power(bank, groups[a], groups[b], samples[a], samples[b], a == b)
        c, d = orbit[-1]
        assert numbers == pair_power(bank, groups[c], groups[d], samples[c], samples[d], c == d)
        mass = len(orbit)
        for j, (positive, far) in enumerate(numbers):
            counts, distant = aggregates[j]
            counts.update({degree: n * mass for degree, n in positive.items()})
            aggregates[j] = counts, distant + far * mass
        orbits.append(mass)

    root_total = len(bank.trees)
    distant_total = root_total * (root_total - 1) - sum(map(len, bank.moves))
    rows = {}
    for k, (positive, distant) in zip(DOSES, aggregates):
        n = len(TRIPLES) ** (2 * k)
        positives = sum(Fraction(mass, degree * n * root_total) for degree, mass in positive.items())
        far = Fraction(distant, distant_total * n)
        rows[k] = dict(one_move=fraction_value(positives), distant=fraction_value(far), fixed=fraction_value(
            Fraction()), meets_bounds=positives >= Fraction(3, 4) and far <= Fraction(1, 8))
    assert sum(orbits) == len(pairs)
    assert rows[0]["one_move"]["exact"] == "1397729/1480050"
    assert rows[0]["distant"]["exact"] == "2367/9416"
    first = next((k for k, row in rows.items() if row["meets_bounds"]), None)
    result = dict(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                  protocol_sha256=protocol_digest("Follow-up 3 — Test how much genuine root information would help"),
                  script_sha256=digest(Path(__file__)), triplet_distance_checks=len(TRIPLES)*root_total,
                  two_draw_direct_checks=root_total * len(TRIPLES) ** 2, ordered_candidate_pairs=len(pairs),
                  orbit_sizes=orbits, rates=rows, first_passing_dose=first)
    save("rooted_support.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
