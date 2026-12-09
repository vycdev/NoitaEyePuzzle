"""Fit exact and bounded body-count rules to the opaque robustness tapes."""

from collections import Counter, defaultdict
from itertools import combinations
import json
import time

from balance import BULK, HEADER, balanced_case, count_pairs, persist


def bounded_menu(training):
    order = list(dict.fromkeys(label for tape in training for label in tape))
    margins = list(map(Counter, training))
    vectors = [tuple(row[label] for row in margins) for label in order]
    triples = list(combinations(range(len(order)), 3))
    entries = []
    for a, b, c in triples:
        signature = tuple(x + y + z for x, y, z in zip(vectors[a], vectors[b], vectors[c]))
        entries.append((signature, (1 << a) | (1 << b) | (1 << c)))
    eligible = set()
    for omitted in combinations(range(len(training)), 2):
        keep = [i for i in range(len(training)) if i not in omitted]
        by_projection = defaultdict(list)
        for i, (count, _) in enumerate(entries):
            projection = tuple(count[j] for j in keep)
            by_projection[projection].append(i)
        for group in by_projection.values():
            for i, j in combinations(group, 2):
                counts_i, mask_i = entries[i]
                counts_j, mask_j = entries[j]
                if mask_i & mask_j or (i, j) in eligible:
                    continue
                if all(abs(counts_i[k] - counts_j[k]) <= 1 for k in omitted):
                    eligible.add((i, j))
    return order, triples, eligible


def bounded(training):
    order, triples, eligible = bounded_menu(training)
    counts = Counter((first, second) for tape in training for lag in (2, 3, 4)
                     for first, second in zip(tape, tape[lag:]))
    skew = [[counts[a, b] - counts[b, a] for b in order] for a in order]
    best = None
    for i, j in eligible:
        a, b = triples[i], triples[j]
        score = sum(skew[x][y] for x in a for y in b)
        if score < 0:
            a, b = b, a
        rank = -abs(score), a, b
        if best is None or rank < best:
            best = rank
    if best is None:
        return ((), ()), 0, 0
    negative_score, a, b = best
    roles = tuple(order[i] for i in a), tuple(order[i] for i in b)
    return roles, -negative_score, 2 * len(eligible)


def heldout(tapes, fitted):
    roles, training_d, candidates = fitted
    a, b = (set(role) for role in roles)
    counts = [count_pairs(tape, a, b) for tape in tapes]
    rank = 0
    orbit = []
    baseline = sum(f - r for f, r in counts)
    for mask in range(1 << len(counts)):
        f = sum(pair[(mask >> i) & 1] for i, pair in enumerate(counts))
        r = sum(pair[1 - ((mask >> i) & 1)] for i, pair in enumerate(counts))
        orbit.append((f, r))
        rank += f - r >= baseline
    call = sum(f + r for f, r in counts) >= 12 and 20 * rank <= len(orbit)
    return {"menu": candidates, "roles": roles, "training_d": training_d, "body_hits": counts,
            "orbit": orbit, "rank": rank, "call": call}


def main():
    start = time.monotonic()
    blob = (BULK / "omission_tapes.json").read_bytes()
    records = {}
    # Training is unchanged across some paired profiles. Reuse an identical fit.
    fits = {}
    for ticket, tapes in json.loads(blob).items():
        suffixes = [tape[HEADER:] for tape in tapes]
        training = tuple(map(tuple, suffixes[:6]))
        if training not in fits:
            fits[training] = bounded(training)
        records[ticket] = {"exact": balanced_case(tapes),
                           "bounded": heldout(suffixes[6:], fits[training])}
    seal = persist("omission", blob, records)
    print(f"{len(records)} exact and bounded fits ({len(fits)} distinct training tapes), "
          f"{seal}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
