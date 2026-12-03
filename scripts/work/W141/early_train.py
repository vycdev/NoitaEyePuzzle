"""Learn palettes within early verse and audit missing-source false singletons."""

import argparse
import time
from collections import Counter
from dataclasses import asdict
from fractions import Fraction

from anchors import (
    OUTPUT, ROOT, W012, Carriers, Catalogue, Filter, Placement, audit_menu,
    last_thirty, pattern, verse_menu, write_receipt,
)
from binding_screen import Controls
from leg_palettes import TwoPalettes, optimize, separated_requirements
from population_scan import Compare, bin_outcome, new_counts
from price import clauses, read, train


def build_training(early, independent, later_texts, carriers, slots, order):
    candidates = [row for row in early if row.text not in later_texts]
    audit = [row for row in independent if row.rune <= 25 and row.text not in later_texts]
    assert candidates == audit
    counts = Counter(physical_placements=len(candidates))
    catalogue = Catalogue(candidates, audit)
    comparison = Compare(Filter(catalogue, carriers, slots), {"zero": ()}, slots)
    stages = {"shared": [], "dual": []}
    aliases = []
    for text, rows in catalogue.locations.items():
        counts["distinct_texts"] += 1
        if not carriers.support.pair(text, text):
            continue
        counts["clean_texts"] += 1
        counts["clean_placements"] += len(rows)
        if len(catalogue.tails[pattern(last_thirty(text))]) < 2:
            continue
        result, profile = comparison.query((text, text))
        if len(result["zero"]) < 2:
            assert result["zero"] == (text,)
            continue
        assert profile and text in result["zero"]
        counts["ambiguous_texts"] += 1
        counts["ambiguous_placements"] += len(rows)
        stages["shared"].append(clauses(profile, text, (1 << len(slots)) - 1))
        stages["dual"].append(separated_requirements(profile, text, len(slots)))
        aliases.append({"source": text, "placements": len(rows), "answers": result["zero"]})
    shared, shared_effects, shared_clauses = train(stages["shared"], order)
    dual = optimize(stages["dual"], order, len(slots), (4, 4), 300)
    palettes = {
        "early_shared_four": (tuple(slots[i] for i in shared[4]["indices"]),) * 2,
        "early_dual_four": tuple(tuple(slots[i] for i in leg) for leg in dual["indices"]),
    }
    return palettes, {"population": counts, "shared": shared, "dual": dual,
                      "shared_effects": shared_effects, "shared_clauses": shared_clauses,
                      "cases": aliases, "replay_digest": comparison.witness_digest.hexdigest(),
                      "audit": {**comparison.audit, **comparison.filter.audit}}


def evaluate(catalogue, carriers, slots, menus, cohort, fresh):
    comparison = TwoPalettes(Filter(catalogue, carriers, slots), menus, slots)
    by_placement = []
    disjoint_truths = {}
    absent = {"text_only": Counter(), "rune_also": Counter()}
    for row in cohort["ambiguous_cases"]:
        truth = row["source"]["text"]
        rune = row["source"]["rune"]
        answers, _ = comparison.query((truth, truth))
        outcome = {name: answer == (truth,) for name, answer in answers.items()}
        disjoint_truths[truth] = outcome
        assert list(answers["zero"]) == row["answers"]["zero"]
        by_placement.append(outcome)
        for name, answer in answers.items():
            assert truth in answer
            redacted = tuple(text for text in answer if text != truth)
            rune_held = tuple(text for text in redacted if any(
                location.rune != rune for location in catalogue.locations[text]
            ))
            assert all(text in answers["zero"] for text in rune_held)
            assert all(catalogue.locations[text] for text in redacted)
            absent["text_only"][name] += len(redacted) == 1
            absent["rune_also"][name] += len(rune_held) == 1
    roster = [row["truth"]["text"] for row in fresh["roster"] if row["truth"]
              and len(row["copy"]["answers"]["zero"]) > 1]
    controls = Controls(catalogue, carriers)
    control_stats = []
    for reference in cohort["matched_cases"]:
        truth = Placement(**reference["source"])
        pairs = controls.match(truth)
        assert len(pairs) == reference["pairs"]
        buckets = {name: new_counts() for name in menus}
        for a, b in pairs:
            answers, _ = comparison.query((a.text, b.text))
            for name, answer in answers.items():
                buckets[name][bin_outcome(answer)] += 1
        control_stats.append({"source": asdict(truth), "pair_count": len(pairs), "settings": buckets})
    grades = {}
    for name in menus:
        false = sum(row["settings"][name]["singleton"] for row in control_stats)
        plant_prob = (sum(Fraction(row["settings"][name]["singleton"], row["pair_count"])
                          for row in control_stats) / len(control_stats) if control_stats else None)
        grades[name] = {
            "resolved_fresh_roster": sum(disjoint_truths[text][name] for text in roster),
            "resolved_distinct": sum(row[name] for row in disjoint_truths.values()),
            "resolved_placements": sum(row[name] for row in by_placement),
            "control_false_singletons": false,
            "mean_plant_control_probability": str(plant_prob) if plant_prob is not None else None,
            "removed_truth_false_singletons": {variant: scores[name] for variant, scores in absent.items()},
        }
    return {
        "test_menus": menus, "grades": grades,
        "all_eligible_placements": cohort["eligible_population"]["eligible"],
        "ambiguous_placements": len(by_placement), "ambiguous_distinct": len(disjoint_truths),
        "ambiguous_roster": len(roster), "control_plants": len(control_stats),
        "control_pairs": sum(row["pair_count"] for row in control_stats),
        "audit": comparison.audit, "witness_sha256": comparison.witness_digest.hexdigest(),
        "control_cases": control_stats,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    fresh, cohort, history = (read(OUTPUT / f"{language}_{kind}.json", inputs)
                              for kind in ("fresh", "population", "price"))
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    audited, letters = audit_menu(language, ROOT / path)
    assert placements == audited and letters == set(alphabet)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    order = [slots.index(tuple(item)) for item, _ in fresh["frequency_ranks"]]
    order += [i for i in range(len(slots)) if i not in order]
    early = [row for row in placements if row.rune <= 25]
    later_texts = {row.text for row in placements if row.rune >= 26}
    carriers = Carriers(early)
    palettes, training = build_training(early, audited, later_texts, carriers, slots, order)
    print(language, "training", training["population"], training["shared"][4],
          training["dual"], flush=True)
    fixed = (tuple(map(tuple, fresh["fixed_types"])),) * 2
    trained = (tuple(map(tuple, history["menus"]["4"]["types"])),) * 2
    menus = {"zero": ((), ()), "fixed_four": fixed, "historical_four": trained, **palettes}
    outcome = evaluate(Catalogue(placements, audited), carriers, slots, menus, cohort, fresh)
    report = {"start": start, "finish": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, "early_only_training": training, **outcome}
    write_receipt(language, "early_train", report)
    print(language, "transfer", report["grades"], report["test_menus"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
