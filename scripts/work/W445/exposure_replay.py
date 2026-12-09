"""Audit source reconstruction and both scoring routes for the new exposure study."""

from collections import Counter, defaultdict
from itertools import combinations
import hashlib
import json
import random
import time

from balance import select
from replay import (
    BULK, MARKS, RESULTS, directed_counts, exact_signed_tail, load, pair_sites,
    replay_sources, sealed_inputs, sha, summary_row, verify_trace,
)


def independent_fit(tapes):
    order = {}
    label_counts = defaultdict(lambda: [0] * len(tapes))
    all_pairs = Counter()
    for i, tape in enumerate(tapes):
        for label in tape:
            if label not in order:
                order[label] = len(order)
            label_counts[label][i] += 1
        all_pairs.update(directed_counts(tape, opening=0))
    width = max(map(len, tapes)).bit_length() + 1
    packed = {label: sum(n << (i * width) for i, n in enumerate(counts))
              for label, counts in label_counts.items()}
    buckets = defaultdict(list)
    for role in combinations(order, 3):
        buckets[sum(packed[label] for label in role)].append(role)
    holder = None
    maximum = 0
    legal = 0
    for triples in buckets.values():
        for one in triples:
            one_set = set(one)
            for two in triples:
                if not one_set.isdisjoint(two):
                    continue
                legal += 1
                union = one + two
                score = sum(all_pairs[a, other] - all_pairs[other, a] for a in one for other in union)
                tie = tuple(order[label] for label in union)
                rank = -score, tie
                if holder is None or rank < holder:
                    holder, maximum, result = rank, score, (one, two)
    return (result, maximum, legal) if holder is not None else (((), ()), 0, 0)


def independent_local(tape, a, b):
    f, r = pair_sites(tape, a, b, 0)
    return [len(f), len(r)]


def verify_balanced(tapes, recorded, roles, profile, choose=independent_fit):
    suffixes = [tape[24:] for tape in tapes]
    fit, score, count = choose(suffixes[:6])
    a, b = fit
    assert [list(a), list(b)] == recorded["roles"]
    assert (score, count) == (recorded["training_d"], recorded["menu"])
    held = suffixes[6:]
    observed = [independent_local(tape, a, b) for tape in held]
    assert observed == recorded["body_hits"]
    for mask, counts in enumerate(recorded["orbit"]):
        values = [independent_local(tape[::-1] if mask >> i & 1 else tape, a, b)
                  for i, tape in enumerate(held)]
        assert [sum(values[j][i] for j in range(len(values))) for i in range(2)] == counts
    n = sum(f + r for f, r in observed)
    d = sum(f - r for f, r in observed)
    tail = exact_signed_tail([f - r for f, r in observed])
    assert tail[0] == recorded["rank"]
    call = n >= 12 and 20 * tail[0] <= tail[1]
    assert call == recorded["call"]
    truth = set(a) == set(roles[0]) and set(b) == set(roles[1])
    oracle = [independent_local(tape, *roles) for tape in held]
    return {"call": call, "truth": truth, "roles": fit, "train_d": score, "menu": count,
            "body_hits": observed, "n": n, "d": d, "tail": tail, "profile": profile,
            "oracle": oracle, "oracle_tail": exact_signed_tail([f - r for f, r in oracle])}


def tiny_balance():
    draw = random.Random("20261209:W445:exposure:tiny")
    for number in range(128):
        ordinary = draw.randrange(6, 11)
        bodies = [[draw.randrange(ordinary) for _ in range(draw.randrange(8, 24))]
                  for _ in range(1 + number % 6)]
        if number % 2:
            bodies = [body + list(reversed(body)) + list(range(ordinary)) for body in bodies]
        assert select(bodies) == independent_fit(bodies)
    return 128


def compact_source(result):
    rows = {}
    for edition, packets in result.items():
        rows[edition] = [
            [
                {"extension": body["extension"], "raw": body["raw"], "slots": body["slots"],
                 "length": body["arms"]["plant"]["length"], "pairs": len(body["arms"]["plant"]["partner"])}
                for body in packet
            ]
            for packet in packets
        ]
    return rows


def main():
    start = time.monotonic()
    tpath = BULK / "exposure_tapes.json"
    bpath = BULK / "exposure_balanced.json"
    bseal = (BULK / "exposure_balanced.sha256").read_text().strip()
    assert bseal == sha(bpath)
    balanced = load(bpath)
    assert sha(tpath) == balanced["input_sha256"]
    tapes = load(tpath)
    baseline_tapes, baseline, baseline_seal = sealed_inputs("exposure_baseline")
    truth = load(BULK / "exposure_truth.json")
    main_truth = load(BULK / "main_truth.json")
    extra = {edition: [root for packet in packets for root in packet["roots"]]
             for edition, packets in main_truth["editions"].items()}
    sources = {}
    originals = {}
    for profile in ("nominal", "wide"):
        originals[profile] = {base: tapes[ticket] for ticket, (base, kind) in truth["lookup"].items() if kind == profile}
        sources[profile] = compact_source(replay_sources(originals[profile], truth[profile], extra=extra))
    balanced_results = {}
    baseline_results = {}
    for ticket, (base, profile) in truth["lookup"].items():
        if profile == "wide_test":
            expected = originals["nominal"][base][:6] + originals["wide"][base][6:]
        elif profile == "wide_train":
            expected = originals["wide"][base][:6] + originals["nominal"][base][6:]
        else:
            expected = originals[profile][base]
        assert expected == tapes[ticket]
        edition, packet, arm = truth["nominal"]["lookup"][base]
        naming = truth["nominal"]["editions"][edition][packet]["naming"]
        roles = ([naming[tag] for tag in MARKS[:3]], [naming[tag] for tag in MARKS[3:]])
        record = verify_balanced(tapes[ticket], balanced["records"][ticket], roles, profile)
        record.update(edition=edition, packet=packet, arm=arm)
        balanced_results[ticket] = record
        if ticket in baseline_tapes:
            assert baseline_tapes[ticket] == tapes[ticket]
            trace = baseline["traces"][ticket]
            tail = verify_trace(tapes[ticket], trace, 6)
            reference = summary_row(tapes[ticket], trace, 6, roles, tail)
            reference.update(edition=edition, packet=packet, arm=arm, profile=profile)
            baseline_results[ticket] = reference
    tiny = tiny_balance()
    receipts = {
        "exposure_balanced": {"sealed": bseal, "tiny": tiny, "sources": sources, "rows": balanced_results},
        "exposure_baseline": {"sealed": baseline_seal, "rows": baseline_results},
    }
    for name, result in receipts.items():
        with (RESULTS / f"{name}.json").open("x", encoding="utf-8") as file:
            json.dump(result, file, separators=(",", ":"), sort_keys=True)
            file.write("\n")
    print(f"{len(balanced_results)} balanced traces, {len(baseline_results)} baseline traces, "
          f"{tiny} tiny fits, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
