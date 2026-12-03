"""Certify out-of-dictionary type relabellings under the exact supplied bindings."""

import argparse
import time
from collections import Counter, defaultdict
from itertools import combinations

from anchors import (
    OUTPUT, RESIDUES, W012, Carriers, tagged, verse_menu, write_receipt,
)
from ask_bindings import OracleAudit
from price import read
from verify_receipts import literal_encode


def residue_moves(slots):
    letters = defaultdict(list)
    for letter, tag in slots:
        if tag == 0:
            letters[RESIDUES[letter]].append(letter)
    for group in letters.values():
        for a, b in combinations(group, 2):
            yield "swap", {a: b, b: a}
        for a, b, c in combinations(group, 3):
            yield "cycle", {a: b, b: c, c: a}
            yield "cycle", {a: c, b: a, c: b}


def certify(source, candidate, packet, constraints, slots, action):
    witnesses = []
    for observed, chart, host, anchors in zip(packet["observed"], packet["generating_charts"],
                                              packet["generating_carriers"], constraints):
        mapped = {(action.get(letter, letter), tag): label for (letter, tag), label in zip(slots, chart)}
        inventory_order = tuple(mapped[item] for item in slots)
        assert all(mapped[item] == label for item, label in anchors)
        text = host[:16] + candidate + host[16:]
        expected = tuple(mapped[item] for item in tagged(text))
        independent, _ = literal_encode(candidate, host, inventory_order, slots)
        assert list(expected) == independent and list(expected[16:48]) == observed
        # Source endpoints were fixed, so the two unchanged carriers remain legal.
        assert candidate[:3] == source[:3] and candidate[-3:] == source[-3:]
        witnesses.append({"chart": inventory_order, "body": expected, "carrier": host})
    return witnesses


def constraints_for(plan):
    return tuple(tuple((tuple(item), label) for side, item, label in plan if side == leg)
                 for leg in range(2))


def analyze(fresh, adaptive, confirmation, placements, slots):
    lexicon = {row.text for row in placements}
    fresh_plans = {row["source"]: row for row in adaptive["copy_cases"]["fresh"]}
    full_plans = {row["source"]: row for row in confirmation["confirmation"]["copy_cases"]["fresh"]}
    order = tuple(tuple(item) for item, _ in fresh["frequency_ranks"])
    order += tuple(item for item in slots if item not in order)
    locations = {row.text: row for row in reversed(placements)}
    bank = Carriers(row for row in placements if row.rune <= 25)
    tests = {
        "adaptive": OracleAudit(bank, locations, slots, order),
        "confirmation": OracleAudit(bank, locations, slots, order, fill_budget=True),
    }
    stats = Counter()
    moves = tuple(residue_moves(slots))
    out = []
    for row in fresh["roster"]:
        if not row["truth"]:
            continue
        source = row["truth"]["text"]
        row_plans = {"adaptive": fresh_plans[source], "confirmation": full_plans[source]}
        packet = row["copy"]
        binds = {name: constraints_for(plan["asked"]) for name, plan in row_plans.items()}
        binds["fixed_four"] = tuple(tuple((tuple(item), label) for item, label in leg)
                                    for leg in packet["bindings"]["fixed_four"])
        cases = {}
        for menu in ("fixed_four", "adaptive", "confirmation"):
            constraints = binds[menu]
            fixed = set(source[:3] + source[-3:]) | {
                item[0] for leg in constraints for item, _ in leg
            }
            variants = set()
            counts = Counter()
            example = None
            for kind, change in moves:
                if fixed.intersection(change):
                    continue
                assert all(RESIDUES[a] == RESIDUES[b] for a, b in change.items())
                candidate = "".join(change.get(letter, letter) for letter in source)
                if candidate == source or candidate in lexicon:
                    continue
                accepted = certify(source, candidate, packet, constraints, slots, change)
                stats["body_replays"] += 2
                counts[kind] += 1
                variants.add(candidate)
                if example is None:
                    example = {"plaintext": candidate, "letter_permutation": change, "witnesses": accepted}
            if menu in tests and example and stats[f"{menu}_trajectory_replays"] < 4:
                challenger = dict(packet)
                challenger["generating_charts"] = tuple(leg["chart"] for leg in example["witnesses"])
                response = tests[menu].both(challenger)
                original = row_plans[menu]
                assert response["asked"] == [(side, tuple(item), label) for side, item, label in original["asked"]]
                assert response["answer"] == tuple(original["answer"]) == (source,)
                stats[f"{menu}_trajectory_replays"] += 1
            cases[menu] = {"distinct_missing_sources": len(variants), "certifying_permutations": counts,
                           "example": example}
        out.append({"source": row["truth"], "settings": cases})
    summary = {}
    for menu in ("fixed_four", "adaptive", "confirmation"):
        counts = [row["settings"][menu]["distinct_missing_sources"] for row in out]
        summary[menu] = {"certified_packets": sum(n > 0 for n in counts),
                         "minimum": min(counts), "maximum": max(counts), "total": sum(counts)}
    return {"permutation_menu": len(moves), "results": out, "summary": summary, "audit": stats}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    fresh, adaptive, confirmation = (read(OUTPUT / f"{language}_{kind}.json", inputs)
                                     for kind in ("fresh", "adaptive", "confirmation"))
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    data = analyze(fresh, adaptive, confirmation, placements, slots)
    report = {"start": start, "finish": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, **data}
    write_receipt(language, "omitted", report)
    print(language, report["permutation_menu"], report["summary"], report["audit"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
