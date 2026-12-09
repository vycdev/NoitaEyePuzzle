"""Exact abstract guard-pair relaxation with physical coindexed swaps."""

import json
from collections import Counter
from fractions import Fraction
from math import factorial
from time import perf_counter

from model import probe, utc
from screen import (ARMS, FIRST_WIDTH, RESULTS, SIZE, candidates, dump,
                    load_inputs, make_plant)


def swap_name(value, a, b):
    if value == a:
        return b
    if value == b:
        return a
    return value


def left_to_right(glyph, guard, left, right):
    return swap_name(swap_name(glyph, guard, left), guard, right)


def coindexed_map(old_map, guard, left_output, right_output):
    """Use unrelated side-by-side card arrays in left naming at the entrance."""
    left = list(range(len(old_map)))
    right = list(old_map)
    left_read = left.index(left_output)
    right_read = right.index(right_output)
    left[guard], left[left_read] = left[left_read], left[guard]
    right[guard], right[right_read] = right[right_read], right[guard]
    observed = [None] * len(old_map)
    for a, b in zip(left, right):
        observed[a] = b
    return observed, left_read != right_read


def rule_table(left, right, head_count, n):
    identity = list(range(n))
    branch = head_count + FIRST_WIDTH
    crib1 = list(zip(left[head_count:branch], right[head_count:branch]))
    crib2 = list(zip(left[branch + 1:], right[branch + 1:]))
    table = {}
    stats = Counter()
    for g0 in (range(n) if head_count else (None,)):
        if head_count:
            delta = [left_to_right(x, g0, left[0], right[0]) for x in identity]
            physical_head, unequal_heads = coindexed_map(identity, g0, left[0], right[0])
            assert delta == physical_head and unequal_heads
        else:
            delta = identity
        if any(delta[a] != b for a, b in crib1):
            continue
        table[g0] = 0
        branch_left, branch_right = left[branch], right[branch]
        right_in_left = delta.index(branch_right)
        if branch_left == right_in_left:
            stats["same_reader_branch_guards"] += 1
        for g1 in range(n):
            physical, actually_unequal = coindexed_map(delta, g1, branch_left, branch_right)
            assert actually_unequal == (branch_left != right_in_left)
            if not actually_unequal:
                assert physical == delta
                continue
            symbolic = [delta[left_to_right(x, g1, branch_left, right_in_left)] for x in identity]
            assert symbolic == physical
            stats["active_branch_guards"] += 1
            if head_count:
                overlap = len({g0, left[0], right[0]} & {g1, branch_left, right_in_left})
                stats[f"active_branch_guard_overlap_{overlap}"] += 1
            if all(symbolic[a] == b for a, b in crib2):
                table[g0] |= 1 << g1
        stats["first_guards_with_no_joint_signature"] += table[g0] == 0
        stats["first_guards_with_all_joint_signatures"] += table[g0] == (1 << n) - 1
    return table, stats


def count_pairs(table):
    return sum(bin(mask).count("1") for mask in table.values())


def first_probability(table, reset, bank):
    if None in table:
        return Fraction(1)
    free = len(reset) - len(bank)
    top_in = reset[0] in table
    sites = len(table) - top_in
    return Fraction(top_in, free) + Fraction(sites * (free - 1), free * (len(reset) - 1))


def false_first_probability(table, reset, bank, generator_passed):
    population = (len(reset) - len(bank)) * factorial(len(reset) - 1)
    passing = first_probability(table, reset, bank) * population
    assert passing.denominator == 1
    return (passing - generator_passed) / (population - 1)


def main():
    start_utc, start = utc(), perf_counter()
    main_rows = json.loads((RESULTS / "main.json").read_text(encoding="utf-8"))["rows"]
    lengths, trie, depths, runes = load_inputs()
    summaries = {arm: Counter() for arm in ARMS}
    audit = Counter()
    rows = []
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        tables = {arm: rule_table(left, right, int(arm.startswith("raw")), SIZE)
                  for arm, (left, right) in plant.arms.items()}
        samples = {arm: {"first": 0, "joint": 0, "realized": set()} for arm in ARMS}
        for j, candidate in enumerate(candidates(plant, i)):
            for arm, (left, right) in plant.arms.items():
                table, _ = tables[arm]
                head_count = int(arm.startswith("raw"))
                scored = probe(candidate, plant.reset, left, right, head_count, FIRST_WIDTH)
                g0 = scored[2][0] if head_count else None
                g1 = scored[2][head_count + FIRST_WIDTH]
                first, _, joint = scored[5]
                assert first == (g0 in table)
                assert joint == bool(table.get(g0, 0) & (1 << g1))
                if j == 0:
                    assert first == main_rows[i]["arms"][arm]["generator"]["first"]
                    assert joint == main_rows[i]["arms"][arm]["generator"]["joint"]
                else:
                    samples[arm]["first"] += first
                    samples[arm]["joint"] += joint
                if joint:
                    samples[arm]["realized"].add((g0, g1))
                audit["fixed_candidate_signatures_checked"] += 1
        row = {}
        for arm, (table, stats) in tables.items():
            sample = samples[arm]
            expected_counts = main_rows[i]["arms"][arm]["false"]
            assert (sample["first"], sample["joint"]) == (expected_counts["first"], expected_counts["joint"])
            generator_passed = main_rows[i]["arms"][arm]["generator"]["first"]
            signatures = count_pairs(table)
            prior = first_probability(table, plant.reset, plant.bank)
            false_prior = false_first_probability(table, plant.reset, plant.bank, generator_passed)
            row[arm] = {"first_guards": len(table), "joint_signatures": signatures,
                        "physically_realized_signatures": len(sample["realized"]),
                        "first_probability_exact": str(prior), "false_first_expected_in_999": float(false_prior * 999),
                        "branch_stats": stats, "joint_bitsets_hex": {str(guard): f"{mask:x}" for guard, mask in table.items()}}
            sums = summaries[arm]
            sums["no_first_guard_packets"] += not table
            sums["no_joint_signature_packets"] += not signatures
            sums["first_guards"] += len(table)
            sums["joint_signatures"] += signatures
            sums["physically_realized_signatures"] += len(sample["realized"])
            sums["first_guards_with_no_joint_signature"] += stats["first_guards_with_no_joint_signature"]
        rows.append({"packet": i + 1, "arms": row})
        print(f"Packet {i + 1:02d}: raw positive {row['raw_true']['joint_signatures']} joint signatures; "
              f"wrong {row['raw_wrong']['joint_signatures']}", flush=True)
    receipt = {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
               "summaries": summaries, "audit": audit, "rows": rows}
    dump("guards.json", receipt)
    print(json.dumps({"summary": summaries, "audit": audit, "packets": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
