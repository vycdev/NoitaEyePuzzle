"""Exact fixed-margin tails and a held-out atomic-codebook challenge."""

import itertools
import json
import random
import time
from collections import Counter
from dataclasses import replace

from plants import CASES, build_packets, compile_atomic
from replay import ORDER, blocks, score, utc, valid_margins
from screen import HOLD, OUT, PANELS, TRAIN, eligible, evaluate, geometry, group_data, masks_for, observe, read_cores, read_csv, reassign_finals, training, write_json


def exact_tail(packet, sites):
    groups = group_data(sites)
    candidates, _, partners = training(groups)
    selected = set(candidates[:4])
    observed = observe(groups)

    def novelty(pairs):
        return [(b, a) for a, b in pairs if b in selected and a not in partners[b]]

    # A motif can recur in two panels, so combine bitsets by union rather
    # than adding panel-level novelty counts.
    flags = {}

    def mask(items):
        result = 0
        for item in items:
            if item not in flags:
                flags[item] = 1 << len(flags)
            result |= flags[item]
        return result

    states = Counter({(0, 0): 1})
    by_panel = {}
    for panel in HOLD:
        options = reassign_finals(packet[panel], sites[panel])
        by_panel[panel] = len(options)
        patterns = Counter(
            (mask(novelty(pairs)), mask(novelty([(b, a) for a, b in pairs])))
            for _, pairs in options
        )
        combined = Counter()
        for (f1, r1), first in states.items():
            for (f2, r2), second in patterns.items():
                combined[(f1 | f2, r1 | r2)] += first * second
        states = combined

    distribution = Counter()
    for (forward, reverse), count in states.items():
        distribution[bin(forward).count("1") - bin(reverse).count("1")] += count
    denominator = sum(distribution.values())
    numerator = sum(count for d, count in distribution.items() if d >= observed["D"])
    passing = sum(
        count
        for stat, count in distribution.items()
        if stat > 0 and 20 * sum(n for d, n in distribution.items() if d >= stat) <= denominator
    )
    return {
        "observed_D": observed["D"], "observed_T": observed["T"],
        "numerator": numerator, "denominator": denominator, "by_panel": by_panel,
        "null_D": dict(sorted(distribution.items())), "score_only_null_passing_mass": passing,
        "call": geometry(groups)["passes"] and observed["T"] >= 3 and observed["D"] > 0 and 20 * numerator <= denominator,
    }


def brute_distribution(packet, sites):
    values = {p: tuple(x for row in packet[p] for x in row.cells) for p in ORDER}
    absolute = {p: [(pt.row.number, pt.row.start + pt.head, pt.row.start + pt.tail) for pt in sites[p]] for p in ORDER}
    fixed = {panel: blocks(values[panel], absolute[panel]) for panel in TRAIN}
    options = [
        [groups for _, groups in valid_margins(values[p], absolute[p])]
        for p in HOLD
    ]
    total = Counter()
    for choice in itertools.product(*options):
        whole = dict(fixed)
        whole.update(zip(HOLD, choice))
        total[score(whole)["D"]] += 1
    return dict(total)


def challenge(packet, sites, seed):
    rng = random.Random(seed)
    rotated = {p: list(rows) for p, rows in packet.items()}
    for panel in HOLD:
        legal = reassign_finals(packet[panel], sites[panel])
        chosen, _ = rng.choice(legal)
        for ending, site in zip(chosen, sites[panel]):
            row = site.row
            cells = row.cells[:site.tail] + ending + row.cells[site.tail + 2:]
            rotated[panel][row.number] = replace(row, cells=cells)
        assert Counter(x for row in rotated[panel] for x in row.cells) == Counter(x for row in packet[panel] for x in row.cells)
    compiled, dictionary, repeated = compile_atomic(rotated)
    return compiled, dictionary, repeated


def main():
    start, tick = utc(), time.perf_counter()
    shape, cores = read_csv(), read_cores()
    main_masks = masks_for(cores)
    wide = masks_for(cores, False, False)
    conditions = json.loads((OUT / "controls.json").read_text())["profiles"]["wide"]["records"]
    eye_sites = eligible(shape, main_masks)
    eye = exact_tail(shape, eye_sites)
    assert eye["null_D"] == brute_distribution(shape, eye_sites)
    history, counts = [], Counter()
    for case in range(CASES):
        original = conditions[case]
        positive, negative, _ = build_packets(shape, wide, original["plant_seed"])
        row = {"case": case}
        for name, packet in (("positive", positive), ("negative", negative)):
            sites = eligible(packet, wide)
            result = exact_tail(packet, sites)
            if case < 2:
                assert result["null_D"] == brute_distribution(packet, sites)
            matches = result["call"] == original[name]["fixed_margins"]["call"]
            row[name] = {**result, "same_call_as_399_draws": matches}
            counts[f"exact_{name}"] += result["call"]
            counts[f"changed_{name}"] += not matches
        observed = eligible(negative, wide)
        seed = f"W309|novel-atomic|{case}"
        atomic, dictionary, repeated = challenge(negative, observed, seed)
        points = eligible(atomic, wide)
        for panel in PANELS:
            original_pairs = [pt.groups() for pt in observed[panel]]
            new_pairs = [pt.groups() for pt in points[panel]]
            assert [a for a, _ in original_pairs] == [a for a, _ in new_pairs]
            assert Counter(b for _, b in original_pairs) == Counter(b for _, b in new_pairs)
        swap = evaluate(atomic, points, f"W309|novel-atomic-swap|{case}")
        margins = exact_tail(atomic, points)
        learned_words = {pt.row.cells for panel in TRAIN for pt in points[panel]}
        held_rows = [pt.row.cells for panel in HOLD for pt in points[panel]]
        row["novel_atomic"] = {
            "seed": seed, "dictionary_size": dictionary, "reused_entries": repeated,
            "held_rows_with_unseen_types": sum(word not in learned_words for word in held_rows),
            "primary": swap, "fixed_margins": margins,
        }
        counts["novel_atomic_primary"] += swap["call"]
        counts["novel_atomic_fixed_margins"] += margins["call"]
        history.append(row)
    result = {
        "started_utc": start, "finished_utc": utc(), "wall_seconds": time.perf_counter() - tick,
        "eye_exact": eye, "calls": dict(counts), "brute_distribution_checks": 5,
        "cases": history,
    }
    write_json("margins.json", result)
    print(result["eye_exact"], result["calls"], result["wall_seconds"])


if __name__ == "__main__":
    main()
