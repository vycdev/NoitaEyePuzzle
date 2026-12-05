"""Exact collision counts on natural affine source opening signatures."""

from collections import Counter, defaultdict, deque
from itertools import combinations
import signal
import sys
from time import process_time

from common import OUT, checked_books, model, replay, rng_for, w372_selector

DEPTHS = (2, 3, 4, 5, 6, 8, 12, 16, 24)
WINDOW = max(model.LENGTHS)
PERMUTATIONS = 19
CAP = 900


def disjoint(left, right):
    return left[0] != right[0] or abs(left[1] - right[1]) >= WINDOW


def records(runos, band):
    return [(number, start, body[start:start + max(DEPTHS)])
            for number in band for body in (runos[number],)
            for start in range(len(body) - WINDOW + 1)]


def pair_counts(group, source):
    same = different = local_size = 0
    by_head, local = Counter(), Counter()
    recent = deque()
    for seen, i in enumerate(group):
        number, start, body = source[i]
        h = body[0]
        if recent and recent[-1][0] != number:
            recent.clear()
            local.clear()
            local_size = 0
        while recent and start - recent[0][1] >= WINDOW:
            _, _, old = recent.popleft()
            local[old] -= 1
            local_size -= 1
        same += by_head[h] - local[h]
        different += seen - by_head[h] - (local_size - local[h])
        by_head[h] += 1
        local[h] += 1
        local_size += 1
        recent.append((number, start, h))
    return same, different


def scan(source, a, with_examples=False):
    groups = [list(range(len(source)))]
    totals, examples, deepest = {}, [], None
    for t in range(1, max(DEPTHS)):
        current = []
        for parent in groups:
            split = defaultdict(list)
            for index in parent:
                body = source[index][2]
                rank = (body[t] + a * body[t - 1]) % model.RADIX
                split[rank].append(index)
            current.extend(group for group in split.values() if len(group) > 1)
        groups = current
        depth = t + 1
        if depth not in DEPTHS and not with_examples:
            continue
        same = different = 0
        occupied = []
        for group in groups:
            equal_head, other_head = pair_counts(group, source)
            same += equal_head
            different += other_head
            if other_head and with_examples:
                occupied.append(group)
        if depth in DEPTHS:
            totals[depth] = [same, different]
        if occupied:
            deepest, examples = depth, []
            for group in occupied:
                for i, j in combinations(group, 2):
                    if disjoint(source[i], source[j]) and source[i][2][0] != source[j][2][0]:
                        examples.append((i, j))
                        if len(examples) == 8:
                            break
                if len(examples) == 8:
                    break
    return totals, deepest, examples


def check_examples(source, a, depth, examples):
    charts = replay.charts_for(model.RADIX)
    evidence = []
    for i, j in examples:
        left, right = source[i], source[j]
        assert disjoint(left, right) and left[2][0] != right[2][0]
        for offset in (0, 81):
            for b in model.B_VALUES:
                wires = [replay.emit(p, (offset, a, b, p[0]), charts=charts)
                         for _, _, p in (left, right)]
                assert wires[0][:depth] == wires[1][:depth]
                if depth < max(DEPTHS):
                    assert wires[0][depth] != wires[1][depth]
        evidence.append([[n, lo, model.normalized(body[:depth])] for n, lo, body in (left, right)])
    return evidence


def brute_check(source, a, seed):
    rng = rng_for(*seed)
    sequential = rng.randrange(len(source) - 80)
    indices = set(range(sequential, sequential + 80))
    while len(indices) < 160:
        indices.add(rng.randrange(len(source)))
    subset = [source[i] for i in sorted(indices)]
    charts = replay.charts_for(model.RADIX)
    wires = [replay.emit(body, (43, a, 2, body[0]), charts=charts) for _, _, body in subset]
    expected = {depth: [0, 0] for depth in DEPTHS}
    for i, j in combinations(range(len(subset)), 2):
        if not disjoint(subset[i], subset[j]):
            continue
        type_index = int(subset[i][2][0] != subset[j][2][0])
        for depth in DEPTHS:
            if wires[i][:depth] != wires[j][:depth]:
                break
            expected[depth][type_index] += 1
    assert scan(subset, a)[0] == expected


def relabel(source, language, arm):
    labels = list(range(model.PALETTES[language]))
    rng_for("openings", language, "permutation", arm).shuffle(labels)
    mapping = bytes(labels + list(range(len(labels), 256)))
    return [(number, start, body.translate(mapping)) for number, start, body in source]


def main(language):
    begin = process_time()
    books, _ = checked_books()
    groups = {name: records(books[language], band) for name, band in
              (("training", model.TRAIN), ("development", range(17, 26)))}
    result = {}
    signal.signal(signal.SIGPROF, w372_selector.expire)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    capped = False
    try:
        for name, source in groups.items():
            row = {"starts": len(source), "pool": pair_counts(range(len(source)), source),
                   "observed": {}, "nulls": {}}
            result[name] = row
            for a in model.A_VALUES:
                brute_check(source, a, ("openings", language, name, "oracle"))
                counts, deepest, examples = scan(source, a, with_examples=True)
                retained = check_examples(source, a, deepest, examples)
                row["observed"][a] = {"counts": counts, "longest_through_24": deepest,
                                      "replayed_pairs": retained}
            for arm in range(PERMUTATIONS):
                changed = relabel(source, language, arm)
                by_tap = {}
                for a in model.A_VALUES:
                    shuffled, _, _ = scan(changed, a)
                    assert all(pair[0] == row["observed"][a]["counts"][depth][0]
                               for depth, pair in shuffled.items())
                    by_tap[a] = shuffled
                row["nulls"][arm] = by_tap
    except w372_selector.Capped:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    model.write(OUT / f"openings_{language}.json", {"utc": model.utc(), "language": language,
              "cells_per_language": 2 * len(model.A_VALUES) * len(DEPTHS),
              "cpu_seconds": process_time() - begin, "capped": capped, "regions": result})


if __name__ == "__main__":
    main(sys.argv[1])
