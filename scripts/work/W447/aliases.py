"""Count and replay reset-preserving site-conjugacy orbits for the raw pair."""

import json
from collections import Counter, defaultdict
from itertools import permutations, product
from math import factorial, log2, prod
from random import Random
from statistics import median
from time import perf_counter

from model import emit_physical, inverse, read_trace, utc
from screen import PANELS, dump, load_inputs, make_plant, seed


def conjugate(base, change):
    output = [None] * len(base)
    for domain, image in enumerate(base):
        output[change[domain]] = change[image]
    return tuple(output)


def colors_for(n, bank, fixed):
    return tuple((0, i) if i in fixed else (1 + (i in bank), 0) for i in range(n))


def color_groups(colors):
    groups = defaultdict(list)
    for site, color in enumerate(colors):
        groups[color].append(site)
    return list(groups.values())


def colored_orbit(base, colors):
    class_counts = Counter()
    seen = set()
    for start in range(len(base)):
        if start in seen:
            continue
        word = []
        site = start
        while site not in seen:
            seen.add(site)
            word.append(colors[site])
            site = base[site]
        assert site == start
        rotations = [tuple(word[i:] + word[:i]) for i in range(len(word))]
        representative = min(rotations)
        class_counts[representative, rotations.count(representative)] += 1
    centralizer = prod(factorial(k) * period_count ** k for (_, period_count), k in class_counts.items())
    group_size = prod(factorial(len(group)) for group in color_groups(colors))
    assert group_size % centralizer == 0
    return group_size // centralizer, centralizer, group_size


def brute():
    audit = Counter()
    for n in range(2, 6):
        permutations_n = list(permutations(range(n)))
        for labels in product(range(3), repeat=n - 1):
            colors = tuple((label, 0) if label else (0, i) for i, label in enumerate((0,) + labels))
            group = [change for change in permutations_n
                     if all(colors[i] == colors[change[i]] for i in range(n))]
            for base in permutations_n:
                orbit = [conjugate(base, change) for change in group]
                actual = (len(set(orbit)), orbit.count(base), len(group))
                assert colored_orbit(base, colors) == actual
                audit["tiny_color_and_base_cases"] += 1
                audit["tiny_explicit_conjugations"] += len(orbit)
    return audit


def draw_change(groups, n, rng):
    change = list(range(n))
    for group in groups:
        if len(group) > 1:
            for site, replacement in zip(group, rng.sample(group, len(group))):
                change[site] = replacement
    return change


def physical_replay(plant, base, packets):
    back_base, back_reset = inverse(base), inverse(plant.reset)
    recovered = [read_trace(back_base, back_reset, wire) for wire in packets]
    for readers, wire in zip(recovered, packets):
        assert emit_physical(base, plant.reset, readers) == list(wire)
    return recovered


def suffix_witness(plant, alternative, change, prefix_len):
    wires = [plant.raw_true[p] for p in PANELS]
    true = physical_replay(plant, plant.base, wires)
    changed = physical_replay(plant, alternative, wires)
    bank = set(plant.bank)
    cases = []
    for panel, before, after in zip(PANELS, true, changed):
        different = next((t for t in range(prefix_len, len(after)) if before[t] != after[t]), None)
        illegal = next((t for t, r in enumerate(after) if r not in bank), None)
        assert illegal is None or illegal >= prefix_len
        cases.append({"panel": panel, "first_reader_change_after_prefix": different,
                      "reader_pair_at_change": None if different is None else [before[different], after[different]],
                      "first_bank_violation": illegal,
                      "first_bank_violation_reader": None if illegal is None else after[illegal]})
    return {"changed_base": alternative, "site_relabeling": change, "base": plant.base,
            "reset": plant.reset, "bank": plant.bank, "cases": cases}


def analyze(index, plant, audit):
    raw_pair = plant.arms["raw_true"]
    disclosed = list(raw_pair) + [[head] for i, head in enumerate(plant.source["heads"]) if i not in PANELS]
    true_readers = physical_replay(plant, plant.base, disclosed)
    back_reset = inverse(plant.reset)
    bank = set(plant.bank)
    n = len(plant.base)
    pinned = {0} | {back_reset[x] for packet in disclosed for x in packet}
    used = {site for packet in true_readers for site in packet}
    result = {}
    for arm, pins, role in (("bank_fixed", pinned, 4), ("readers_fixed", pinned | used, 5)):
        colors = colors_for(n, bank, pins)
        groups = color_groups(colors)
        orbit_size, centralizer, group_size = colored_orbit(plant.base, colors)
        result[arm] = {"orbit_size": orbit_size, "centralizer": centralizer,
                       "group_size": group_size, "free_group_sizes": [len(g) for g in groups if len(g) > 1],
                       "pinned_sites": len(pins)}
        sample = Random(seed(index, role))
        verified = set()
        for _ in range(32):
            change = draw_change(groups, n, sample)
            alternative = conjugate(plant.base, change)
            assert alternative.index(0) not in bank
            actual_readers = physical_replay(plant, alternative, disclosed)
            expected_readers = [[change[reader] for reader in packet] for packet in true_readers]
            assert actual_readers == expected_readers
            assert all(reader in bank for pack in actual_readers for reader in pack)
            if arm == "readers_fixed":
                assert actual_readers == true_readers
            if alternative != plant.base and "witness" not in result[arm]:
                result[arm]["witness"] = suffix_witness(plant, alternative, change, len(raw_pair[0]))
            verified.add(alternative)
            audit["full_size_disclosed_replays"] += 1
            audit["full_size_cells_replayed"] += sum(map(len, disclosed))
            audit["full_size_replays_with_changed_readers"] += actual_readers != true_readers
        assert len(verified) <= orbit_size
        result[arm]["verified_distinct_bases_in_draws"] = len(verified)
    assert result["bank_fixed"]["centralizer"] == result["readers_fixed"]["centralizer"]
    result["prefix_alternatives_lower_bound"] = result["bank_fixed"]["orbit_size"] - 1
    result["same_reader_alternatives_lower_bound"] = result["readers_fixed"]["orbit_size"] - 1
    result["changed_reader_bases_lower_bound"] = (result["bank_fixed"]["orbit_size"]
                                                  - result["readers_fixed"]["orbit_size"])
    return result


def main():
    start_utc, start = utc(), perf_counter()
    audit = brute()
    lengths, trie, depths, runes = load_inputs()
    rows = []
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        result = analyze(i, plant, audit)
        rows.append({"packet": i + 1, **result})
    summary = {}
    for arm in ("bank_fixed", "readers_fixed"):
        sizes = [row[arm]["orbit_size"] for row in rows]
        witnesses = [row[arm]["witness"] for row in rows if "witness" in row[arm]]
        summary[arm] = {"median_log2_distinct_bases": median(map(log2, sizes)),
                        "minimum_orbit_size": min(sizes), "maximum_orbit_size": max(sizes),
                        "witnesses_with_suffix_changes": sum(any(case["first_reader_change_after_prefix"] is not None
                                                                 for case in w["cases"]) for w in witnesses),
                        "witnesses_with_bank_violation": sum(any(case["first_bank_violation"] is not None
                                                                  for case in w["cases"]) for w in witnesses),
                        "witnesses": len(witnesses)}
    summary["packets_with_changed_reader_alternatives"] = sum(row["changed_reader_bases_lower_bound"] > 0 for row in rows)
    dump("aliases.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                          "summary": summary, "audit": audit, "rows": rows})
    print(json.dumps({"summary": summary, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
