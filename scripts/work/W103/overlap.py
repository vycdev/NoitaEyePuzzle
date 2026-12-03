"""Pair synthetic copy layouts with the same rival menu at different overlaps."""

import argparse
import hashlib
import json
import signal
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

from independent_shifts import (MENU, certify_added, expanded, independently_measure,
                                reason_for, replay_stages, score_stages, settings_report)
import registration as reg
from registration_replay import (coordinate_edges, has_direct, reproduce_plant, symbolic_words,
                                 wire_by_source_slot)


START = 2026120310700
PAIRS = 24
TITLE = "### Follow-up 6 — Match rival menus across low and high anchor overlap\n"
RECEIPT = reg.ROOT / "results/work/W103/overlap.json"


def geometry_menu():
    windows = reg.windows()
    a, b = reg.base_masks(windows)
    for pair in product((w for w in windows if a[w][0]), (w for w in windows if b[w][0])):
        x, y = pair
        indexes = expanded(a[x][0], b[y][0])
        if len(indexes) != 2:
            continue
        aliases = reg.true_aliases(pair)
        if all(not reg.direct_pairs(a[x][1][MENU[i][2][0]] + b[y][1][MENU[i][2][1]], aliases)
               for i in indexes):
            yield pair, tuple(indexes)


def replay_geometry_menu():
    windows = sorted((a, b, w) for w in range(12, 24)
                     for a, b in product(range(min(12, reg.SIZE + 1 - w)), repeat=2))
    rows = [list(range(r * reg.SIZE, (r + 1) * reg.SIZE)) for r in range(3)]
    slots = [[wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
             for periods, _ in reg.MENU]
    classes = [defaultdict(list), defaultdict(list)]
    parallel = {}
    for n, window in product((1, 2), windows):
        indexes = []
        for i, (_, shift) in enumerate(reg.MENU):
            edges = coordinate_edges(slots[i], window, n, shift)
            same_axis = sorted((a, b, 1 << u) for (a, u), (b, v) in edges if u == v)
            if not has_direct(same_axis):
                indexes.append(i)
                parallel[n, window, i] = same_axis
        classes[n - 1][frozenset(indexes)].append(window)
    for (a, xs), (b, ys) in product(classes[0].items(), classes[1].items()):
        indexes = tuple(i for i, (_, _, (x, y)) in enumerate(MENU) if x in a and y in b)
        if len(indexes) != 2:
            continue
        for pair in product(xs, ys):
            x, y = pair
            names = symbolic_words(pair)
            if all(not has_direct(parallel[1, x, MENU[i][2][0]] + parallel[2, y, MENU[i][2][1]], names)
                   for i in indexes):
                yield pair, indexes


def rank_layouts(geometries):
    digest = hashlib.sha256()
    for pair, menu in geometries:
        digest.update((json.dumps([pair, menu], separators=(",", ":")) + "\n").encode())
    group_counts = []
    selected = None
    for match_translation in (True, False):
        groups = defaultdict(list)
        for pair, indexes in geometries:
            widths = tuple(w for _, _, w in pair)
            translations = tuple(b - a for a, b, _ in pair) if match_translation else ()
            spans = [set(range(a, a + w)) for a, _, w in pair]
            overlap = len(spans[0] & spans[1])
            groups[(widths, translations, indexes)].append((overlap, pair))
        contenders = []
        for key, entries in groups.items():
            low, a = min(entries)
            high, b = min(entries, key=lambda x: (-x[0], x[1]))
            if high > low:
                contenders.append((-(high - low), a, b, key, low, high))
        group_counts.append({"groups": len(groups), "with_contrast": len(contenders),
                             "match_translation": match_translation})
        if contenders:
            _, a, b, (widths, translations, indexes), low, high = min(contenders)
            selected = {"windows": [a, b], "overlaps": [low, high], "widths": widths,
                        "translations_matched": translations, "indexes": indexes}
            break
    return {"geometry_count": len(geometries), "geometry_sha256": digest.hexdigest(),
            "group_counts": group_counts, "selected": selected}


def draw_arm(seed, windows, indexes):
    source, chart, rows = reg.make_plant(seed, windows)
    true, decoded = settings_report(rows, chart, reg.PERIODS, windows, (0, 0))
    true["known_chart_matches_source"] = decoded == source
    rivals = {}
    for i in indexes:
        periods, shifts, _ = MENU[i]
        report, _ = settings_report(rows, chart, periods, windows, shifts)
        rivals[i] = {**report, "ineligible_reasons": reason_for(report)}
    return {"ciphertext": rows, "true": true, "rivals": rivals}


def score_pairs(frozen):
    if not frozen:
        return []
    cases = []
    retained = 0
    for seed in range(START, START + 128):
        arms = [draw_arm(seed, windows, frozen["indexes"]) for windows in frozen["windows"]]
        kept = all(not r["ineligible_reasons"] for arm in arms for r in arm["rivals"].values())
        cases.append({"seed": seed, "kept": kept, "arms": arms})
        retained += kept
        if retained == PAIRS:
            break
    for case in cases:
        for arm, windows in zip(case["arms"], frozen["windows"]):
            rows = arm["ciphertext"]
            arm["true"]["stages"] = score_stages(rows, reg.PERIODS, windows, (0, 0))
            if case["kept"]:
                for i, record in arm["rivals"].items():
                    periods, shifts, _ = MENU[i]
                    record["stages"] = score_stages(rows, periods, windows, shifts)
    return cases


def audit_arm(seed, arm, windows, indexes, kept):
    rows = tuple(map(tuple, arm["ciphertext"]))
    source, chart = reproduce_plant(seed, windows, rows)
    diag, decoded, edges = independently_measure(rows, chart, reg.PERIODS, windows, (0, 0))
    assert decoded == source and arm["true"]["known_chart_matches_source"]
    assert diag == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
    assert all(arm["true"][k] == v for k, v in diag.items())
    truth = not any(s["rejected"] for s in replay_stages(edges, arm["true"]["stages"]))
    eligible = 0
    witnesses = []
    assert set(arm["rivals"]) == {str(i) for i in indexes}
    for i in indexes:
        record = arm["rivals"][str(i)]
        periods, shifts, _ = MENU[i]
        report, _, ties = independently_measure(rows, chart, periods, windows, shifts)
        assert all(record[k] == v for k, v in report.items())
        reasons = [f"known_chart_window_{n}_fits"
                   for n, count in enumerate(report["known_chart_mismatches"], 1) if not count]
        if report["all_direct_pairs"]:
            reasons.append("label_direct")
        assert record["ineligible_reasons"] == reasons
        eligible += not reasons
        assert ("stages" in record) == kept
        if kept:
            first, union = replay_stages(ties, record["stages"])
            if union["rejected"] and not first["rejected"]:
                witnesses.append(certify_added(seed, i, ties, union["colliding_labels"]))
    return truth, eligible, witnesses


def verify_cases(frozen, cases):
    true = Counter()
    eligibility = Counter()
    discordance = Counter()
    paths = []
    retained = 0
    for seed, case in enumerate(cases, START):
        assert seed == case["seed"] < START + 128 and retained < PAIRS
        arms = [audit_arm(seed, arm, windows, frozen["indexes"], case["kept"])
                for arm, windows in zip(case["arms"], frozen["windows"])]
        eligibility[tuple(eligible for _, eligible, _ in arms)] += 1
        keep = all(eligible == 2 for _, eligible, _ in arms)
        assert keep == case["kept"]
        for name, (valid, _, witnesses) in zip(("low", "high"), arms):
            true[name] += valid
            paths.extend({"arm": name, **path} for path in witnesses)
        if keep:
            retained += 1
            discordance[tuple(bool(witnesses) for _, _, witnesses in arms)] += 1
    if frozen:
        assert retained == PAIRS or len(cases) == 128
    else:
        assert not cases
    low = sum(n for (a, _), n in discordance.items() if a)
    high = sum(n for (_, b), n in discordance.items() if b)
    tested = retained == PAIRS and all(true[arm] == len(cases) for arm in ("low", "high"))
    return {"drawn_pairs": len(cases), "retained": retained, "true_survived": true,
            "eligibility_counts": sorted([a, b, n] for (a, b), n in eligibility.items()),
            "paired_hits": sorted([a, b, n] for (a, b), n in discordance.items()),
            "low_hits": low, "high_hits": high, "directional_contrast": (
                "present" if high - low >= 8 else "not demonstrated") if tested else "UNCLEAR",
            "witnesses": paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    context = reg.NOTE.read_text().split(TITLE, 1)[1]
    context = context.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    pins = {"protocol_sha256": hashlib.sha256(context.encode()).hexdigest(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if args.replay:
        receipt = json.loads(RECEIPT.read_text())
        assert all(receipt[k] == v for k, v in pins.items())
        geometry = rank_layouts(sorted(replay_geometry_menu()))
        assert json.loads(json.dumps(geometry)) == receipt["geometry"]
        after_geometry = perf_counter()
        result = {**pins, **verify_cases(geometry["selected"], receipt["cases"])}
    else:
        geometry = rank_layouts(sorted(geometry_menu()))
        after_geometry = perf_counter()
        result = {**pins, "geometry": geometry, "cases": score_pairs(geometry["selected"])}
    result["geometry_seconds"] = after_geometry - started
    result["wall_seconds"] = perf_counter() - started
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
