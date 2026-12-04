#!/usr/bin/env python3
"""Generate and score paired supplied native continuations for W324."""

import argparse
import json
import random
from itertools import combinations
from time import perf_counter

from trial import (
    GAP, GENERATED, OUT, PANELS, SHOULDER, SPLITS, Layout, digest, digits,
    label_of, relabel, save, stamp, test,
)

START = 47  # Body index 47 is raw index 48, the start of row pair 2.
BODY_LENGTH = 71
LABELS = set(range(125))
WIDTHS = (24, 24, 24)
PAIRS = (("E1", "W1"), ("E2", "W2"), ("E3", "W3"), ("E4", "W4"))
BODY_ROWS = {p: [i // 24 for i in range(BODY_LENGTH + 1)] for p in PANELS}
MASKS = {p: set(range(BODY_LENGTH)) - set(range(START, START + 20)) for p in PANELS}
RETURN_SITES = tuple((a, b) for a, b in combinations(range(2, 8), 2) if b - a > 1)


def between(rng, excluded):
    return rng.choice(sorted(LABELS - set(excluded)))


def partition(rng, reserved):
    for _ in range(1000):
        blocks, repeated, ntypes = [], set(), 0
        for _ in range(2):
            returns = rng.choice(RETURN_SITES)
            for i in range(8):
                if i in returns:
                    options = set(range(ntypes)) - repeated - {blocks[-1]}
                    element = rng.choice(sorted(options))
                    repeated.add(element)
                else:
                    element = ntypes
                    ntypes += 1
                blocks.append(element)
        key = tuple(blocks)
        assert ntypes == 12 and len(repeated) == 4
        if key not in reserved:
            reserved.add(key)
            return key
    raise RuntimeError("Too many duplicate shoulder signatures")


def context(rng, signature):
    # Avoid the two immediately adjacent shoulder types at the gap joins.
    gap = rng.sample(sorted(set(signature) - set(signature[7:9])), 4)
    return signature[:8] + tuple(gap) + signature[8:]


def continuations(rng, motif, rule, edited):
    before = rng.sample(sorted(LABELS), 12)
    after = rng.sample(sorted(LABELS), 12)
    k = rng.choice(tuple(GAP)) if edited else None
    if edited:
        coordinate, old, new = rule
        choices = [value for value in sorted(LABELS) if digits(value)[coordinate] == old]
        predicted = rng.choice(choices)
        new_pupils = list(digits(predicted))
        new_pupils[coordinate] = new
        changed = label_of(new_pupils)
        other = rng.sample(sorted(LABELS - {predicted, changed}), 11)
        other.insert(motif[k], predicted)
        after = other
    left = [before[site] for site in motif]
    clean = [after[site] for site in motif]
    right = clean[:]
    if edited:
        assert clean[k] == predicted
        right[k] = changed
    return left, right, clean, k


def embed(rng, tract):
    seq = [66]
    for _ in range(START - 1):
        seq.append(between(rng, (seq[-1],)))
    seq.append(between(rng, (seq[-1], tract[0])))
    seq.extend(tract)
    while len(seq) < BODY_LENGTH + 1:
        seq.append(between(rng, (seq[-1],)))
    assert seq[START + 1:START + 21] == tract
    assert all(a != b for a, b in zip(seq, seq[1:]))
    return dict(enumerate(seq[1:]))


def native_rows(body):
    seq = [66] + [body[i] for i in range(BODY_LENGTH)]
    output = []
    for i in range(0, len(seq), 24):
        upper, lower = [], []
        for j in range(i, i + 24, 2):
            a, b, c = digits(seq[j])
            d, e, f = digits(seq[j + 1])
            upper.extend((a, b, f))
            lower.extend((c, e, d))
        output.extend("".join(map(str, row)) for row in (upper, lower))
    return output


def make(case):
    rng = random.Random(3241000 + case)
    coord = rng.randrange(3)
    old, new = rng.sample(range(5), 2)
    rule = (coord, old, new)
    signatures = {split: set() for split in SPLITS}
    positive, truth = {}, []
    for index, (a, b) in enumerate(PAIRS):
        signature = partition(rng, signatures["train" if index < 2 else "hold"])
        motif = context(rng, signature)
        left, right, clean, offset = continuations(rng, motif, rule, edited=index != 1)
        positive[a] = embed(rng, left)
        positive[b] = embed(rng, right)
        truth.append({"panels": [a, b], "start": START, "clean_target": clean,
                      "signature": signature, "edited_body_index": START + offset if offset is not None else None})
    spare = context(rng, partition(rng, signatures["hold"]))
    names = rng.sample(sorted(LABELS), 12)
    positive["E5"] = embed(rng, [names[site] for site in spare])
    negative = relabel(positive, random.Random(3242000 + case), roles=True)
    return {arm: {panel: native_rows(body) for panel, body in seqs.items()}
            for arm, seqs in (("continuation", positive), ("roles", negative))}, {"rule": rule, "pairs": truth}


def decode(rows):
    flat = []
    for i in range(0, len(rows), 2):
        upper, lower = rows[i:i + 2]
        for j in range(0, len(upper), 3):
            flat.append(int(upper[j] + upper[j + 1] + lower[j], 5))
            flat.append(int(lower[j + 2] + lower[j + 1] + upper[j + 2], 5))
    assert flat[0] == 66 and len(flat) == BODY_LENGTH + 1
    return dict(enumerate(flat[1:]))


def generate():
    packets, truth = {}, {}
    for case in range(1, 25):
        packets[case], truth[case] = make(case)
    save(GENERATED / "packets.json", packets)
    save(GENERATED / "answers.json", truth)


def run():
    started, tick = stamp(), perf_counter()
    packets = json.loads((GENERATED / "packets.json").read_text())
    layout = Layout.build(BODY_ROWS, MASKS)
    arms = {"continuation": 3243000, "roles": 3244000}
    sealed = {}
    for key, pairs in packets.items():
        sealed[key] = {}
        for arm, seed in arms.items():
            stream = {p: decode(rows) for p, rows in pairs[arm].items()}
            sealed[key][arm] = test(layout, stream, seed + int(key))
    save(GENERATED / "scored.json", sealed)
    truth = json.loads((GENERATED / "answers.json").read_text())
    records = {}
    for key, scores in sealed.items():
        assert all(result["observed"]["support"]["hold"]["count"] == 8
                   and result["observed"]["support"]["hold"]["matching"] == 2
                   for result in scores.values())
        expected = tuple(truth[key]["rule"])
        records[key] = {"truth": expected, "scores": scores,
                        "correct_call": scores["continuation"]["call"]
                        and scores["continuation"]["observed"]["rule"] == expected}
    positives = sum(row["correct_call"] for row in records.values())
    false_calls = sum(row["scores"]["roles"]["call"] for row in records.values())
    result = {
        "started_utc": started, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "menu": {k: len(v) for k, v in layout.menus.items()},
        "floor": {"correct": 18, "false": 2},
        "positives": positives, "false_calls": false_calls,
        "passed": positives >= 18 and false_calls <= 2,
        "input_digest": digest(packets), "sealed_score_digest": digest(sealed),
        "records": records,
    }
    save(OUT / "plants.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "records"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score"))
    if parser.parse_args().stage == "generate":
        generate()
    else:
        run()
