"""Finite-menu training-source checks with natural and common-prefix arms."""

from collections import Counter
import sys
from time import process_time

import replay
import samples
import selector
from model import (
    A_VALUES, BASE_KEYS, BULK, CELLS, OUT, PALETTES, RADIX, TRAIN, hamming,
    rng_for, utc, write,
)


def assess_aliases(plant, census, counts, distances):
    planted = tuple(plant["key"])
    text = plant["plain"]
    for key, other in census.items():
        if key == planted:
            continue
        distance = hamming(text, other)
        if key[1:3] != planted[1:3]:
            alias = "different_taps"
        else:
            distinct = set()
            by_parity = [set(), set()]
            a = key[1]
            for body, candidate in zip(text, other):
                previous = (candidate[0] - body[0]) % RADIX
                assert previous == (key[-1] - planted[-1]) % RADIX
                for index, (old, new) in enumerate(zip(body, candidate)):
                    delta = new - old
                    if index:
                        assert delta % RADIX == (-a * previous + planted[0] - key[0]) % RADIX
                    previous = delta
                    distinct.add(delta)
                    by_parity[index % 2].add(delta)
            if distance == 0:
                alias = "same_text"
            elif len(distinct) == 1:
                alias = "uniform_shift"
            elif all(len(shifts) == 1 for shifts in by_parity):
                alias = "nonconstant_parity_shift"
            else:
                alias = "other_same_taps"
        counts[alias] += 1
        distances[alias, distance] += 1


def scan(language):
    begin = process_time()
    books = samples.load_books()
    counts = samples.counts_for(books)
    tables, models = selector.tables_for(counts), replay.model_for(counts)
    starts = samples.Starts(books[language], TRAIN)
    small_sample = set()
    for a in A_VALUES:
        triples = [key for key in BASE_KEYS if key[1] == a]
        small_sample.update(rng_for("pressure", language, a, "null-keys").sample(triples, 8))
    by_arm = {}
    exceptions, null_offers = [], []
    for arm in ("natural", "shared"):
        by_arm[arm] = {"cases": Counter(), "hamming": Counter(), "key_census": Counter(),
                       "text_census": Counter(), "alias_types": Counter(),
                       "alias_distances": Counter(), "proposals": Counter(),
                       "nulls": Counter(), "null_distances": [],
                       "first_branch_counts": Counter(), "cpu_seconds": 0.0}

    def inspect(arm, trial, parent, ordinal, null_index=None):
        arm_stats = by_arm[arm]
        stats = arm_stats["nulls"] if null_index is not None else arm_stats["cases"]
        stats["attempted"] += 1
        wire = trial["wire"]
        solved = selector.solve(wire, tables)
        arm_stats["cpu_seconds"] += solved["cpu_seconds"]
        if solved["decision"] == "cap":
            stats["capped"] += 1
            exceptions.append([arm, ordinal, null_index, "cap"])
            return
        census = replay.check(wire, solved, models)
        stats[solved["decision"]] += 1
        offer = solved["offer"]
        if null_index is not None:
            arm_stats["null_distances"].append(samples.check_null(parent["wire"], wire))
            if offer:
                null_offers.append({"id": [arm, ordinal, null_index], "offer": offer})
            return
        samples.check_source(trial, books[language], language)
        assert census[tuple(trial["key"])] == trial["plain"]
        arm_stats["key_census"][len(census)] += 1
        arm_stats["text_census"][solved["classes"]] += 1
        arm_stats["proposals"][trial["proposal"]] += 1
        # All prefixes are generated under one reset; count the first shared
        # branch that gives any nontrivial early key constraint.
        first_branch = next((t for t in range(min(map(len, wire)))
                             if len({body[t] for body in wire}) > 1), -1)
        arm_stats["first_branch_counts"][first_branch] += 1
        assess_aliases(trial, census, arm_stats["alias_types"], arm_stats["alias_distances"])
        if offer is not None:
            distance = hamming(trial["plain"], offer["text"])
            assert 0 <= distance < CELLS
            arm_stats["hamming"][distance] += 1
            stats["exact"] += int(distance == 0)
            stats["original_key"] += int(tuple(trial["key"]) == offer["key"])
            if distance:
                exceptions.append([arm, ordinal, None, distance, trial["key"], offer["key"],
                                   trial["windows"], trial.get("donor")])

    for ordinal, base in enumerate(BASE_KEYS):
        seed = ("pressure", language, ordinal)
        try:
            natural = samples.plant(starts, seed, base=base)
        except samples.Exhausted as exc:
            exceptions.append(["natural", ordinal, None, str(exc)])
            by_arm["natural"]["cases"]["source_cap"] += 1
            by_arm["shared"]["cases"]["parent_cap"] += 1
            continue
        companions = {"natural": natural}
        try:
            companions["shared"] = samples.shared_opening(natural, starts, seed)
        except samples.Exhausted as exc:
            by_arm["shared"]["cases"]["source_cap"] += 1
            exceptions.append(["shared", ordinal, None, str(exc)])
        for arm, trial in companions.items():
            inspect(arm, trial, None, ordinal)
            if base not in small_sample:
                continue
            different = [trial["wire"]]
            for null_index in (1, 2):
                try:
                    null = samples.null_wire(trial["wire"], different, (*seed, arm, null_index))
                except (samples.Exhausted, RuntimeError) as exc:
                    by_arm[arm]["nulls"]["source_cap"] += 1
                    exceptions.append([arm, ordinal, null_index, str(exc)])
                    continue
                different.append(null["wire"])
                inspect(arm, null, trial, ordinal, null_index)
        if ordinal % 123 == 122:
            print(f"{language}: {ordinal + 1}/{len(BASE_KEYS)} base keys", flush=True)

    for stats in by_arm.values():
        for key in ("hamming", "key_census", "text_census", "alias_distances",
                    "proposals", "first_branch_counts"):
            stats[key] = sorted(stats[key].items())
    write(BULK / f"pressure_null_offers_{language}.json", null_offers)
    write(OUT / f"pressure_{language}.json", {
        "utc": utc(), "cpu_seconds": process_time() - begin,
        "arms": by_arm, "exceptions": exceptions, "null_base_keys": sorted(small_sample),
    })


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PALETTES:
        raise SystemExit("Supply EN or FI.")
    scan(sys.argv[1])


if __name__ == "__main__":
    main()
