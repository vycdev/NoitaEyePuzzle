"""Exhaust one-span chart corruption for the authenticated singleton tool."""

import itertools
import time
from collections import Counter, defaultdict
from pathlib import Path

import fresh
import predict
from ceiling import section_hash
from prepare import RESULTS, digest, read_json, utc, write_json


HEADING = "### Follow-up 6 — Sensitivity to one internally consistent wrong crib span"
SWAPS = tuple(itertools.combinations(range(83), 2))
GUARDS = ("unanimity", "unanimity_and_injective")
try:
    popcount = int.bit_count
except AttributeError:
    def popcount(bits):
        return bin(bits).count("1")


def covered_masks(holdouts, known):
    seen = defaultdict(int)
    starts = covered = 0
    for cipher in holdouts:
        for i in range(len(cipher) - 2):
            triple = set(cipher[i:i + 3])
            if triple <= known:
                marker = 1 << starts
                covered |= marker
                for g in triple:
                    seen[g] |= marker
            starts += 1
    return seen, covered, starts


def effects(a, b, span_labels, known, by_support):
    dropped, wrong = set(), set()
    for glyph in (a, b):
        if glyph in span_labels:
            if by_support[glyph] > 1:
                dropped.add(glyph)
            else:
                wrong.add(glyph)
    collisions = set()
    if a in wrong and b in known and b not in span_labels:
        collisions.update((a, b))
    if b in wrong and a in known and a not in span_labels:
        collisions.update((a, b))
    return (dropped, wrong), (dropped | collisions, wrong - collisions)


def literal(given, truth, inv, span, pair):
    a, b = pair
    observed = [list(row) for row in given["labelled"]]
    changed = {a: inv[b], b: inv[a]}
    observed[span] = [
        [cell[0], changed.get(cell[0], cell[1])] if cell is not None else None
        for cell in observed[span]
    ]
    fit, trailing = predict.learn(observed, min_spans=1)
    counts = Counter(fit.values())
    valid = {g: value for g, value in fit.items() if counts[value] == 1}
    outputs = []
    for bindings in (fit, valid):
        predictions = [predict.predict_body(cipher, bindings, trailing) for cipher in given["holdouts"]]
        covered = sum(map(len, predictions))
        incorrect = sum(
            full != "".join(plaintext[i:i + 3])
            for body, plaintext in zip(predictions, truth) for i, full, _ in body
        )
        outputs.append((covered, incorrect))
    return outputs


def counts_of_mask(covered, effects_on_policy, by_glyph):
    dropped, wrong = effects_on_policy
    drop_mask, wrong_mask = 0, 0
    for g in dropped:
        drop_mask |= by_glyph[g]
    for g in wrong:
        wrong_mask |= by_glyph[g]
    kept = covered & ~drop_mask
    return popcount(kept), popcount(kept & wrong_mask)


def record(counter, is_active, starts, covered, incorrect):
    counter["draws"] += 1
    counter["active_draws"] += is_active
    counter["any_wrong"] += incorrect > 0
    at_20 = 5 * covered >= starts
    counter["both_exact_and_at_20_percent"] += incorrect == 0 and at_20
    counter["wrong_and_at_20_percent"] += incorrect > 0 and at_20
    if is_active:
        counter["active_any_wrong"] += incorrect > 0
        counter["active_exact_and_at_20_percent"] += incorrect == 0 and at_20
        counter["active_wrong_and_at_20_percent"] += incorrect > 0 and at_20


def analyze_packet(given, truth, inv, cohort_number):
    clean, _ = predict.learn(given["labelled"], 1)
    assert all(inv[g] == pair for g, pair in clean.items())
    found = [set(cell[0] for cell in row if cell is not None) for row in given["labelled"]]
    support = Counter(g for row in found for g in row)
    glyph_masks, clean_mask, starts = covered_masks(given["holdouts"], set(clean))
    metrics = {p: Counter() for p in GUARDS}
    witnesses = {p: {"incorrect": 0} for p in GUARDS}
    literal_checks = 0
    for span, labels in enumerate(found):
        categories = set()
        for index, (a, b) in enumerate(SWAPS):
            active = a in labels or b in labels
            impacted = effects(a, b, labels, clean, support)
            result = [counts_of_mask(clean_mask, state, glyph_masks) for state in impacted]
            category = (active,) + tuple((5 * coverage >= starts, errors > 0) for coverage, errors in result)
            if category not in categories or index in (0, len(SWAPS) // 2, len(SWAPS) - 1):
                assert result == literal(given, truth, inv, span, (a, b))
                literal_checks += 1
            categories.add(category)
            for policy, (coverage, errors) in zip(GUARDS, result):
                record(metrics[policy], active, starts, coverage, errors)
                if 5 * coverage >= starts and errors > witnesses[policy]["incorrect"]:
                    witnesses[policy] = {
                        "packet": cohort_number, "span": span + 1, "swap": [a, b],
                        "starts": starts, "covered": coverage, "incorrect": errors,
                    }
    return metrics, witnesses, literal_checks


def main():
    started, tick = utc(), time.monotonic()
    supplied, answers, anchor = map(read_json, (fresh.DISCLOSURES, fresh.ANSWERS, fresh.RESULT))
    assert digest(fresh.DISCLOSURES) == anchor["prediction_seal"]["disclosures_sha256"]
    assert digest(fresh.ANSWERS) == anchor["preparation"]["answers_sha256"]
    inventory = fresh.reserved_inputs()["books"]
    books = {}
    for language, cohort in supplied["packets"].items():
        pairs = [p for p, _ in inventory[language]["inventory"]]
        totals = {p: Counter() for p in GUARDS}
        strongest = {p: {"incorrect": 0} for p in GUARDS}
        literal_checks = 0
        packets = []
        for i, (packet, secret) in enumerate(zip(cohort, answers[language]), 1):
            inv = dict(zip(secret["chart"], pairs))
            counts, witnesses, validated = analyze_packet(
                packet["singleton64"], secret["pairs"][6:], inv, i,
            )
            for policy in GUARDS:
                totals[policy].update(counts[policy])
                if witnesses[policy]["incorrect"] > strongest[policy]["incorrect"]:
                    strongest[policy] = witnesses[policy]
            literal_checks += validated
            packets.append({"metrics": counts, "literal_replays": validated})
        books[language] = {
            "metrics": totals, "literal_replays": literal_checks, "packets": packets,
            "strongest_wrong_20_percent_witness": strongest,
            "sufficient_against_all_active": {p: m["active_any_wrong"] == 0 for p, m in totals.items()},
        }
    receipt = {
        "books": books, "single_span_transpositions": len(SWAPS),
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds": round(time.monotonic() - tick, 6),
        "protocol_sha256": section_hash(HEADING), "anchor_result_sha256": digest(fresh.RESULT),
        "script_sha256": digest(Path(__file__)),
        "command": "python3 -B scripts/work/W124/one_wrong_span.py",
    }
    write_json(RESULTS / "one_wrong_span.json", receipt)
    print({lang: row["metrics"] for lang, row in books.items()})


if __name__ == "__main__":
    main()
