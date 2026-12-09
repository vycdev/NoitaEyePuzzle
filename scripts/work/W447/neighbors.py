"""Exhaust same-bank one-exchange perturbations of each synthetic base."""

import json
from collections import Counter
from itertools import combinations
from statistics import median
from time import perf_counter

from model import inverse, probe, utc, verify
from screen import FIRST_WIDTH, SIZE, dump, evidence, load_inputs, make_plant

ARMS = ("raw_true", "raw_wrong", "headless_true", "headless_wrong")
STRATA = ("global_bank", "prefix_bank", "prefix_bank_changed_readers")
FLAGS = ("menu", "first", "second", "joint", "first_eliminated_by_joint")


def neighborhood(base):
    for i, j in combinations(range(SIZE), 2):
        candidate = list(base)
        candidate[i], candidate[j] = candidate[j], candidate[i]
        yield i, j, candidate


def summarize(rows):
    summary = {}
    for arm in ARMS:
        by_stratum = {}
        for stratum in STRATA:
            records = [row["arms"][arm][stratum] for row in rows]
            medians = {flag: median(record[flag] for record in records) for flag in FLAGS}
            by_stratum[stratum] = {
                "totals": {flag: sum(record[flag] for record in records) for flag in FLAGS},
                "medians": medians,
                "packets_with_additional_rejections": sum(record["first_eliminated_by_joint"] > 0 for record in records),
                "twofold": medians["first"] > 0 and medians["first"] >= 2 * medians["joint"],
            }
        summary[arm] = by_stratum
    return summary


def main():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, runes = load_inputs()
    rows = []
    witnesses = {}
    audit = Counter()
    for packet, (rune, text) in enumerate(runes):
        plant = make_plant(packet, lengths, trie, depths, rune, text)
        back_reset = inverse(plant.reset)
        back_true = inverse(plant.base)
        bank = set(plant.bank)
        baseline = {}
        for arm in ARMS:
            raw = int(arm.startswith("raw"))
            left, right = plant.arms[arm]
            scored = probe(plant.base, plant.reset, left, right, raw, FIRST_WIDTH)
            verify(plant.base, back_true, plant.reset, back_reset, left, right, raw, FIRST_WIDTH, scored)
            baseline[arm] = scored[:2]
        legal_count = 0
        counts = {arm: {stratum: dict.fromkeys(FLAGS, 0) for stratum in STRATA} for arm in ARMS}
        for i, j, alternative in neighborhood(plant.base):
            audit["possible_exchanges"] += 1
            if alternative.index(0) in bank:
                continue
            legal_count += 1
            back_base = inverse(alternative)
            for arm in ARMS:
                raw = int(arm.startswith("raw"))
                left, right = plant.arms[arm]
                scored = probe(alternative, plant.reset, left, right, raw, FIRST_WIDTH)
                first, second, joint = scored[5]
                legal = all(r in bank for r in scored[0] + scored[1])
                changed = scored[:2] != baseline[arm]
                if legal or not joint:
                    verify(alternative, back_base, plant.reset, back_reset, left, right, raw, FIRST_WIDTH, scored)
                    audit["independent_pair_traces"] += 1
                    audit["independent_cells_reencoded"] += len(left) + len(right)
                audit["joint_failures_replayed"] += not joint
                audit["prefix_legal_cases_replayed"] += legal
                for stratum, include in zip(STRATA, (True, legal, legal and changed)):
                    if include:
                        for flag, value in zip(FLAGS, (True, first, second, joint, first and not joint)):
                            counts[arm][stratum][flag] += value
                if arm.endswith("true") and first and legal and changed:
                    name = arm + ("_changed_joint_survivor" if joint else "_changed_second_rejection")
                    if name not in witnesses:
                        witness = evidence(alternative, plant, arm, left, right, scored, [i, j])
                        witness["generating_reader_pairs"] = list(zip(*baseline[arm]))
                        witnesses[name] = witness
        rows.append({"packet": packet + 1, "globally_legal_exchanges": legal_count, "arms": counts})
        print(f"Packet {packet + 1:02d}: raw bank-legal first/joint "
              f"{counts['raw_true']['prefix_bank']['first']}/{counts['raw_true']['prefix_bank']['joint']}; "
              f"headless {counts['headless_true']['prefix_bank']['first']}/{counts['headless_true']['prefix_bank']['joint']}",
              flush=True)
    summary = summarize(rows)
    transfer = {stratum: summary["raw_true"][stratum]["twofold"] and not summary["headless_true"][stratum]["twofold"]
                for stratum in STRATA}
    dump("neighbors.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                            "summary": summary, "transfer_twofold": transfer, "audit": audit,
                            "rows": rows, "witnesses": witnesses})
    print(json.dumps({"summary": summary, "transfer_twofold": transfer, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
