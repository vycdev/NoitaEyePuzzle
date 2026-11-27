"""Measure the frozen practice crib designs and translate them to public Eye geometry."""

from collections import Counter
import json
import subprocess
import sys
from statistics import median

from ctw1873_practice import random_prefixes, seed as seed1873

from cw1891_intake import (CP, FL, LANGUAGE, OUT, ROOT, begin, check_bytes, clock, cpu, input_json,
                          pin, read, report)
from cw1891_metrics import (DESIGNS, DOSES, METRICS, QUOTAS, Geometry, concordance, distinct,
                           first_reaching, measure, shuffle)
from cw1891_precheck import archive_arm, eye_geometry, practice

CURVE_FIELDS = (*METRICS, "structural_pairs")
BULK = OUT / "generated/cw1891_CURVES.json"
LANGUAGES = tuple(dict.fromkeys(LANGUAGE.values()))
DEPENDENCIES = ("ctw1873_practice.py", "cr1768_geometry.py", "fs1883_geometry.py")


def freeze():
    assert read(OUT / "cw1891_STAGE0.json")["status"] == "PASS"
    scripts = ("intake", "metrics", "precheck", "run")
    return report("FREEZE", dict(
        **clock(), status="FROZEN_BEFORE_MEASUREMENT", scope="Opened synthetic W4 practice puzzles",
        cohort=LANGUAGE, quotas=QUOTAS, displayed_doses=DOSES, random_draws_per_deck_and_quota=20,
        random_rule=pin(ROOT / CP / "cp1876_ALLOCATION_RULE.json"),
        random_prefix_seeds="1873 seed(tag.lower(), f'cp1876/random/N{quota}/{i}') for i=0..19",
        placement={
            "tree_prefixes": "Visit depth then message index. Charge once per shared reset opening "
                             "class and extend every surviving branch in parallel.",
            "shortest_first": "Sort by full body length then standard message index. Charge whole "
                              "messages by length and then charge the next prefix by length.",
            "post_fork_blocks": "For each message start one cell after its deepest first-difference "
                                "position. Grow equally by relative depth then standard message index.",
        },
        propagation="Close each new practice allocation through glyph-derived opening classes and "
                    "the deck's trimmed-window edges. All those practice links were verified true "
                    "at intake. Archived measurements use their exact masks. Also keep the "
                    "historical window-only one-hop reference medians for comparison.",
        units={
            "cells": "All fixed cells, including the closure, counted once per physical position.",
            "distinct_pairs": "Unique ordered letter pairs with both neighboring cells fixed, no cross-message pair.",
            "adjacent_uses": "All physical occurrences with both adjacent cells fixed.",
            "min_adjacent_uses": "Minimum both-cell exposure over letters occurring before a next glyph.",
            "zero_adjacent_rows": "Number of those move rows with zero both-cell exposure.",
            "min_first_uses": "Minimum first-cell-only exposure over the same rows.",
            "zero_first_rows": "Number of those rows with zero first-cell exposure.",
            "structural_pairs": "Unique ordered pairs of fixed adjacent cell-class IDs.",
        },
        row_support="Count any row with a nonterminal application, including identity rows because "
                    "another move there can change replay. Exclude rows never applied before a glyph.",
        shuffle="One control per deck, matched ciphertext geometry/masks, same per-message letter "
                "counts and same hard and window equality classes. Clear original adjacent text "
                "doubles with seeded same-signature swaps that introduce zero conflicts, with at "
                "most 20 attempts per edge and one sweep of safe swaps after a failed attempt. For each "
                "class multiplicity signature, then try 30 seeded swaps per class, refusing any "
                "adjacent double or changed first-fork difference. Practice metrics use shuffled "
                "letters in the same fixed geometry.",
        comparisons="Sweep every integer dose from zero to the full design length. Report any "
                    "first crossing over 600 as outside the primary grid. Compare per-deck curves "
                    "with their own random medians. For each language compare the pointwise median "
                    "curve with the median of per-deck medians. Lower is better for zero-row counts.",
        archived_read_separation="Compare 10 keyed natural arms from 1876/1887 with rank concordance "
                                 "(read-versus-miss order, ties half), overall and within Finnish. "
                                 "Archived glyph shuffles have no planted-key row support and use a "
                                 "different shuffle construction. Do not include gated 360 arms.",
        eye_transfer="Use the exact opening closure from revised Eye supply as primary. Multiply "
                     "the Eye structural pair count by the language median of the matched "
                     "practice ratio distinct letter pairs / structural pairs at each design "
                     "and integer dose. Report first crossings without rounding the estimates "
                     "and deck-level sensitivity ranges. A separate optimistic count assumes "
                     "all 148 retained trimmed-window edges true. Keep post-fork ties retractable.",
        controls="Required 1876 and FA480 count replay, 45 planted message round trips, 918 "
                 "Eye classes, 42/85/110 legacy crib cells, no-double matched letter shuffles.",
        intake=pin(OUT / "cw1891_INTAKE.json"), precheck=pin(OUT / "cw1891_STAGE0.json"),
        prior_start=pin(OUT / "cw1891_STAGE1_ATTEMPT.json"),
        dependencies=[pin(ROOT / "scripts" / name) for name in DEPENDENCIES],
        code=[pin(ROOT / f"scripts/cw1891_{name}.py") for name in scripts]))


def verify_freeze():
    path = OUT / "cw1891_FREEZE.json"
    relative = str(path.relative_to(ROOT))
    revision = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT).decode().strip()
    committed = subprocess.check_output(["git", "show", f"{revision}:{relative}"], cwd=ROOT)
    assert committed == path.read_bytes()
    data = read(path)
    for spec in [*data["code"], *data["dependencies"], data["intake"],
                 data["precheck"], data["random_rule"]]:
        check_bytes((ROOT / spec["path"]).read_bytes(), spec)
    for item in read(OUT / "cw1891_INTAKE.json")["files"].values():
        spec = item["local"]
        check_bytes((ROOT / spec["path"]).read_bytes(), spec)
    return revision


def summary(values, fields=CURVE_FIELDS):
    return {field: median(row[field] for row in values) for field in fields}


def clip(record):
    return {field: record[field] for field in CURVE_FIELDS}


def reference(tag, text, geometry):
    medians, historical, raw = {}, {}, {}
    for quota in QUOTAS:
        rows, old_rows, draws = [], [], []
        for trial in range(20):
            cuts = random_prefixes(geometry.lengths, quota,
                                   seed1873(tag.lower(), f"cp1876/random/N{quota}/{trial}"))
            direct = geometry.prefix(cuts)
            assert len(direct) == quota and min(cuts) >= 1
            effective, old = geometry.close(direct), geometry.one_hop(direct)
            metric = clip(measure(text, geometry, direct, effective))
            rows.append(metric)
            old_rows.append(metric if old == effective else clip(measure(text, geometry, direct, old)))
            draws.append(dict(cuts=cuts, **metric))
        key = str(quota)
        medians[key], historical[key], raw[key] = summary(rows), summary(old_rows), draws
    return medians, historical, raw


def design_curves(text, geometry):
    curves = {}
    for name, order in geometry.orders().items():
        direct, effective = set(), set()
        curve = [clip(measure(text, geometry, direct, effective))]
        for i in order:
            direct.add(i)
            effective.update(geometry.classes[geometry.labels[i]])
            curve.append(clip(measure(text, geometry, direct, effective)))
        assert all(curve[a]["cells"] <= curve[a+1]["cells"] for a in range(len(curve)-1))
        assert all(curve[a]["distinct_pairs"] <= curve[a+1]["distinct_pairs"]
                   for a in range(len(curve)-1))
        curves[name] = curve
    return curves


def thresholds(curves, refs):
    return {design: {q: {field: first_reaching(curve, field, values[field]) for field in METRICS}
                     for q, values in refs.items()}
            for design, curve in curves.items()}


def range_with_censoring(values):
    seen = [value for value in values if value is not None]
    return dict(min=min(seen, default=None), max=max(seen, default=None),
                never=len(values)-len(seen), outside_600=sum(x > 600 for x in seen))


def language_cohorts(cases):
    languages = {}
    for lang in LANGUAGES:
        tags = [tag for tag in cases if LANGUAGE[tag] == lang]
        curves = {}
        for design in DESIGNS:
            arms = [cases[tag]["curves"][design] for tag in tags]
            curves[design] = [summary(rows) for rows in zip(*arms)]
        targets = {str(quota): summary([cases[tag]["reference"][str(quota)] for tag in tags])
                   for quota in QUOTAS}
        languages[lang] = dict(tags=tags, reference=targets, thresholds=thresholds(curves, targets),
                               grid={d: {k: rows[k] for k in DOSES} for d, rows in curves.items()})
    for lang, group in [*languages.items(), ("all_five", {"tags": list(cases)})]:
        tags = group["tags"]
        group["deck_ranges"] = {
            d: {str(q): {
                field: range_with_censoring([cases[tag]["thresholds"][d][str(q)][field] for tag in tags])
                for field in METRICS} for q in QUOTAS}
            for d in DESIGNS}
        if lang == "all_five":
            languages[lang] = group
    return languages


def archive_outcomes():
    archive = []
    cp = read(ROOT / CP / "cp1876_STAGE1.json")["grades"]
    for tag in ("EN0", "EN1", "FI0"):
        for arm in ("untied", "tied"):
            metric, prefix = archive_arm(tag, arm)
            result = cp[tag.lower()][arm]["certificate"]
            archive.append(dict(tag=tag, allocation=arm, quota=600,
                                read=bool(result and 100 * result["correct"] >= 98 * 1027),
                                prefix=prefix, **clip(metric)))
    for quota in (480, 600):
        fl = read(ROOT / FL / f"fl1887_RUNG_{quota}.json")["grades"]
        for tag in ("FA", "FB"):
            metric, prefix = archive_arm(tag, quota)
            archive.append(dict(tag=tag, allocation="copy-count optimized", quota=quota,
                                read=fl[tag]["read"], prefix=prefix, **clip(metric)))
    return dict(arms=archive,
                all={field: concordance(archive, field) for field in METRICS},
                finnish={field: concordance([row for row in archive
                                             if LANGUAGE[row["tag"]] == "Finnish"], field)
                         for field in METRICS})


def run_practice():
    begin("STAGE1")
    revision = verify_freeze()
    cohorts = {"natural": {}, "shuffle": {}}
    changes = {}
    for tag in LANGUAGE:
        letters, geometry = practice(tag)
        shuffled, changed = shuffle(letters, geometry, tag)
        changes[tag] = changed
        for cohort, text in (("natural", letters), ("shuffle", shuffled)):
            targets, old, draws = reference(tag, text, geometry)
            curves = design_curves(text, geometry)
            cohorts[cohort][tag] = dict(reference=targets, reference_one_hop=old, draws=draws,
                                      curves=curves, thresholds=thresholds(curves, targets))
        clock()
    for tag in LANGUAGE:
        natural, null = (cohorts[cohort][tag] for cohort in ("natural", "shuffle"))
        for design in DESIGNS:
            assert all((x["cells"], x["structural_pairs"], x["adjacent_uses"]) ==
                       (y["cells"], y["structural_pairs"], y["adjacent_uses"])
                       for x, y in zip(natural["curves"][design], null["curves"][design], strict=True))
    BULK.write_text(json.dumps(cohorts, separators=(",", ":"), allow_nan=False) + "\n")
    results = {}
    for cohort, cases in cohorts.items():
        results[cohort] = dict(languages=language_cohorts(cases), decks={
            tag: {k: case[k] for k in ("reference", "reference_one_hop", "thresholds")}
            | {"grid": {d: {k: rows[k] for k in DOSES} for d, rows in case["curves"].items()}}
            for tag, case in cases.items()})
    archives = archive_outcomes()
    report("STAGE1", dict(**clock(), status="MEASURED", freeze_visible_at=revision,
                          cpu_seconds=round(cpu(), 6), changed_letters=changes, curves=pin(BULK),
                          results=results, archives=archives))


def rate(row):
    geom = row["structural_pairs"]
    return row["distinct_pairs"] / geom if geom else 0


def eye_curves(order_geometry, supply_geometry, study, refs):
    output = {}
    for design, order in order_geometry.orders().items():
        curve = []
        for k in range(len(order)+1):
            fixed = supply_geometry.close(order[:k])
            pairs = len(distinct(fixed, supply_geometry.edges, supply_geometry.labels))
            curve.append(dict(cells=len(fixed), structural_pairs=pairs))
        main = {}
        for lang, summary_rows in refs.items():
            if lang not in LANGUAGES:
                continue
            tags = summary_rows["tags"]
            estimate = []
            by_deck = {tag: [] for tag in tags}
            practice_curves = {tag: study[tag]["curves"][design] for tag in tags}
            for k, row in enumerate(curve):
                observed = {tag: rate(rows[min(k, len(rows) - 1)])
                            for tag, rows in practice_curves.items()}
                pairs = row["structural_pairs"]
                for tag, value in observed.items():
                    by_deck[tag].append({"distinct_pairs": pairs * value})
                estimate.append(row | {"distinct_pairs": pairs * median(observed.values())})
            comparisons = {}
            for q, values in summary_rows["reference"].items():
                target = values["distinct_pairs"]
                crossings = [first_reaching(by_deck[tag], "distinct_pairs",
                             study[tag]["reference"][q]["distinct_pairs"]) for tag in tags]
                comparisons[q] = dict(
                    random_distinct_pairs=target, random_cells=values["cells"],
                    crib_for_distinct_pairs=first_reaching(estimate, "distinct_pairs", target),
                    crib_for_cells=first_reaching(estimate, "cells", values["cells"]),
                    paired_deck_range=range_with_censoring(crossings),
                    max_through_50=max(row["distinct_pairs"] for row in estimate[:51]))
            main[lang] = dict(grid={k: estimate[k] for k in DOSES}, thresholds=comparisons)
        output[design] = main
    return output


def run_eye():
    begin("STAGE2")
    verify_freeze()
    previous = read(OUT / "cw1891_STAGE1.json")
    check_bytes(BULK.read_bytes(), previous["curves"])
    study = read(BULK)["natural"]
    refs = previous["results"]["natural"]["languages"]
    hard, windows, _ = eye_geometry()
    optimistic = Geometry(hard.lengths, hard.forks, windows)
    hard_result = eye_curves(hard, hard, study, refs)
    conditional_result = eye_curves(hard, optimistic, study, refs)
    predecessors = {}
    for a, b in hard.edges:
        predecessors.setdefault(hard.labels[b], set()).add(hard.labels[a])
    assert max(map(len, predecessors.values())) == 1
    assert all(hard.cells[a][1] < hard.cells[b][1]
               for b, prev in predecessors.items() for a in prev)
    max_cell_count = sum(sorted(map(len, hard.classes.values()), reverse=True)[:50])
    bound = 49
    assert all(bound * 2 < refs[lang]["reference"]["480"]["distinct_pairs"] for lang in LANGUAGES)
    report("STAGE2", dict(**clock(), status="MEASURED", cpu_seconds=round(cpu(), 6),
                          hard_classes=len(hard.classes), hard=hard_result,
                          conditional_window_classes=len(optimistic.classes),
                          all_148_windows_assumed_true=conditional_result,
                          any_50_hard_bound=dict(cells=max_cell_count, distinct_pairs=bound,
                                                within_half_random_480=False)))


if __name__ == "__main__":
    {"freeze": freeze, "practice": run_practice, "eye": run_eye}[sys.argv[1]]()
