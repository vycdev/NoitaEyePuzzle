"""Prove conflicts over shared bijections with replayable equality steps."""

import argparse
import itertools
import random
from collections import Counter

from study import IDS, Native, PAIRS, fresh_packets, read_eye, save

SEED = 202612031524


def initial_edges(rows):
    edges = []
    for chart, pair in enumerate(PAIRS):
        for action in pair:
            for x, y in dict.fromkeys(rows[action]):
                edges.append((action, (chart, x), (chart, y)))
    return edges


class Classes:
    def __init__(self):
        self.parent = {}
        self.members = {}

    def root(self, node):
        if node not in self.parent:
            self.parent[node] = node
            self.members[node] = {node[0]: node[1]}
        while self.parent[node] != node:
            self.parent[node] = self.parent[self.parent[node]]
            node = self.parent[node]
        return node

    def join(self, x, y):
        r, s = self.root(x), self.root(y)
        if r == s:
            return None
        a, b = self.members[r], self.members[s]
        for chart in sorted(a.keys() & b.keys()):
            if a[chart] != b[chart]:
                return (chart, a[chart]), (chart, b[chart])
        if len(a) < len(b):
            r, s = s, r
            a, b = b, a
        self.parent[s] = r
        a.update(b)
        return None


def infer(kind, first, second):
    i, x, y = first
    j, u, v = second
    if kind == "compose":
        assert (i, j) == (8, 14)
        return (y, u), (10, x, v)
    if kind == "cancel_right":
        assert (i, j) == (8, 10)
        return (x, u), (14, y, v)
    assert kind == "cancel_left" and (i, j) == (10, 14)
    return (y, v), (8, x, u)


def closure(rows, anchors):
    edges = initial_edges(rows)
    classes, transcript = Classes(), []
    for glyph in anchors:
        for chart in range(1, len(PAIRS)):
            first, second = (0, glyph), (chart, glyph)
            assert classes.join(first, second) is None
            transcript.append(("anchor", first, second))
    while True:
        outward, inward = {i: {} for i in IDS}, {i: {} for i in IDS}
        merged = False
        for index, (action, src, dst) in enumerate(edges):
            left, right = classes.root(src), classes.root(dst)
            first = outward[action].get(left)
            reverse = inward[action].get(right)
            if first is not None and classes.root(edges[first][2]) != right:
                old, new, kind = edges[first][2], dst, "function"
            elif reverse is not None and classes.root(edges[reverse][1]) != left:
                first, old, new, kind = reverse, edges[reverse][1], src, "inverse"
            else:
                outward[action].setdefault(left, index)
                inward[action].setdefault(right, index)
                continue
            transcript.append((kind, first, index))
            conflicted = classes.join(old, new)
            if conflicted is not None:
                return {"conflict": conflicted, "transcript": transcript}
            merged = True
            break
        if merged:
            continue

        inferred = []
        for x, ix in outward[8].items():
            y = classes.root(edges[ix][2])
            if y in outward[14]:
                inferred.append(("compose", ix, outward[14][y]))
            if x in outward[10]:
                inferred.append(("cancel_right", ix, outward[10][x]))
        for iz in outward[10].values():
            z = classes.root(edges[iz][2])
            if z in inward[14]:
                inferred.append(("cancel_left", iz, inward[14][z]))
        present = {(i, classes.root(x), classes.root(y)) for i, x, y in edges}
        added = 0
        for kind, a, b in inferred:
            equality, edge = infer(kind, edges[a], edges[b])
            assert classes.root(equality[0]) == classes.root(equality[1])
            action, source, target = edge
            signature = action, classes.root(source), classes.root(target)
            if signature in present:
                continue
            transcript.append((kind, a, b))
            edges.append(edge)
            present.add(signature)
            added += 1
        if not added:
            return None


def replay_proof(physical, anchors, proof):
    observed = initial_edges(physical)
    groups = {}

    def group(node):
        if node not in groups:
            groups[node] = {node}
        return groups[node]

    def linked(x, y):
        return y in group(x)

    for step in proof["transcript"]:
        kind, first, second = step
        if kind == "anchor":
            assert first[1] == second[1] and first[1] in anchors
            x, y = first, second
        else:
            i, a, b = observed[first]
            j, c, d = observed[second]
            if kind == "compose":
                assert i == 8 and j == 14 and linked(b, c)
                observed.append((10, a, d))
                continue
            if kind == "cancel_right":
                assert i == 8 and j == 10 and linked(a, c)
                observed.append((14, b, d))
                continue
            if kind == "cancel_left":
                assert i == 10 and j == 14 and linked(b, d)
                observed.append((8, a, c))
                continue
            if kind == "function":
                assert i == j and linked(a, c)
                x, y = b, d
            else:
                assert kind == "inverse" and i == j and linked(b, d)
                x, y = a, c
        members = group(x) | group(y)
        for node in members:
            groups[node] = members
    x, y = proof["conflict"]
    assert x[0] == y[0] and x[1] != y[1] and linked(x, y)
    return len(proof["transcript"])


def literal_f3(rows, anchors):
    alphabet = (0, 1, 2)
    actions = tuple(itertools.permutations(alphabet))
    admissible = [chart for chart in actions
                  if tuple(chart[glyph] for glyph in anchors) == tuple(range(len(anchors)))]
    for first, last, fourth in itertools.product(actions, repeat=3):
        whole = dict(zip(IDS, (first, tuple(last[first[x]] for x in alphabet), last, fourth)))
        if all(any(all(whole[i][chart[x]] == chart[y] for i in pair for x, y in rows[i])
                   for chart in admissible) for pair in PAIRS):
            return True
    return False


def f3_controls():
    rng = random.Random(SEED)
    values = (0, 1, 2)
    tested = Counter()
    for i in range(32):
        first, third, fourth = (rng.sample(values, len(values)) for _ in range(3))
        second = [third[first[x]] for x in values] if i < 16 else rng.sample(values, len(values))
        maps = dict(zip(IDS, (first, second, third, fourth)))
        rows = {j: tuple((x, maps[j][x]) for x in rng.sample(values, rng.randrange(1, 4))) for j in IDS}
        for size in (0, 1, 2):
            for anchors in itertools.combinations(values, size):
                found = closure(rows, anchors)
                answer = literal_f3(rows, anchors)
                assert i >= 16 or answer
                if found is not None:
                    assert not answer
                    replay_proof(rows, anchors, found)
                tested["settings"] += 1
                tested["oracle_compatible"] += answer
                tested["proofs_verified"] += found is not None
                tested["oracle_incompatible_without_proof"] += not answer and found is None
    return dict(tested)


def eye_scan(alphabet, rows, physical):
    common = sorted(set.intersection(*(set(itertools.chain.from_iterable(rows[i])) for i in IDS)))
    menu = tuple(anchors for n in (0, 1, 2) for anchors in itertools.combinations(common, n))
    for _, packet, _, _, _ in fresh_packets(alphabet):
        for anchors in menu:
            assert closure(packet, anchors) is None
    outcomes = []
    for anchors in menu:
        proof = closure(rows, anchors)
        if proof is not None:
            checked = replay_proof(physical, anchors, proof)
        else:
            checked = 0
        outcomes.append({"anchors": anchors, "steps_replayed": checked, "proof": proof})
    return outcomes, 8 * len(menu)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", required=True, type=float)
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    controls = f3_controls()
    alphabet, rows, physical, _ = read_eye()
    outcomes, positive_checks = eye_scan(alphabet, rows, physical)
    save("congruence", {"F3": controls, "F83_positive_settings": positive_checks, "eye": outcomes,
                        "seed": SEED, **native.checkpoint()})
    for n in (0, 1, 2):
        subset = [row for row in outcomes if len(row["anchors"]) == n]
        print(f"{n} anchors: {sum(row['proof'] is not None for row in subset)}/{len(subset)} "
              "shared-bijection certificates", flush=True)


if __name__ == "__main__":
    main()
