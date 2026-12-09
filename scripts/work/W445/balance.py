"""Anonymous W445 selection under the exact per-training-body count invariant."""

from collections import Counter, defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path
import sys
import time


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W445"
HEADER = 24


def count_pairs(tape, first, second):
    f = sum((x in first and y in second) for distance in (2, 3, 4)
            for x, y in zip(tape, tape[distance:]))
    r = sum((x in second and y in first) for distance in (2, 3, 4)
            for x, y in zip(tape, tape[distance:]))
    return f, r


def select(training):
    margins = list(map(Counter, training))
    order = list(dict.fromkeys(label for tape in training for label in tape))
    label_vectors = [tuple(margin[label] for margin in margins) for label in order]
    grouped = defaultdict(list)
    for a, b, c in combinations(range(len(order)), 3):
        signature = tuple(x + y + z for x, y, z in zip(label_vectors[a], label_vectors[b], label_vectors[c]))
        grouped[signature].append(((a, b, c), (1 << a) | (1 << b) | (1 << c)))
    directed = Counter((x, y) for tape in training for lag in (2, 3, 4)
                       for x, y in zip(tape, tape[lag:]))
    difference = [[directed[a, b] - directed[b, a] for b in order] for a in order]

    best = None
    best_score = 0
    candidates = 0
    for same_counts in grouped.values():
        for (one, mask1), (two, mask2) in combinations(same_counts, 2):
            if mask1 & mask2:
                continue
            candidates += 2
            d = sum(difference[a][b] for a in one for b in two)
            if d >= 0:
                first, second = one, two
            else:
                first, second = two, one
            roles = first, second
            if best is None or abs(d) > best_score or (abs(d) == best_score and roles < best):
                best_score = abs(d)
                best = roles
    fitted = tuple(tuple(order[x] for x in role) for role in best) if best is not None else ((), ())
    return fitted, best_score, candidates


def balanced_case(body_tapes, train=6):
    suffixes = [tape[HEADER:] for tape in body_tapes]
    roles, training_d, candidates = select(suffixes[:train])
    observed = [count_pairs(tape, *map(set, roles)) for tape in suffixes[train:]]
    hold = len(observed)
    scores = []
    for mask in range(1 << hold):
        oriented_f = sum(pair[(mask >> i) & 1] for i, pair in enumerate(observed))
        oriented_r = sum(pair[1 - ((mask >> i) & 1)] for i, pair in enumerate(observed))
        scores.append((oriented_f, oriented_r))
    primary_f, primary_r = scores[0]
    tail_count = sum(f - r >= primary_f - primary_r for f, r in scores)
    return {
        "menu": candidates, "roles": roles, "training_d": training_d, "body_hits": observed,
        "orbit": scores, "rank": tail_count,
        "call": primary_f + primary_r >= 12 and 20 * tail_count <= len(scores),
    }


def persist(stage, source, records):
    record = {"input_sha256": hashlib.sha256(source).hexdigest(), "records": records}
    blob = json.dumps(record, separators=(",", ":"), sort_keys=True).encode() + b"\n"
    with (BULK / f"{stage}_balanced.json").open("xb") as file:
        file.write(blob)
    seal = hashlib.sha256(blob).hexdigest()
    with (BULK / f"{stage}_balanced.sha256").open("x", encoding="ascii") as file:
        file.write(seal + "\n")
    return seal


def main():
    stage = sys.argv[1]
    started = time.monotonic()
    blob = (BULK / f"{stage}_tapes.json").read_bytes()
    records = {ticket: balanced_case(tapes) for ticket, tapes in json.loads(blob).items()}
    digest = persist(stage, blob, records)
    print(f"{len(records)} balanced fits, {digest}, {time.monotonic() - started:.3f} s")


if __name__ == "__main__":
    main()
