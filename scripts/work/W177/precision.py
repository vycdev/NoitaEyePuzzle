"""Measure registration when a receiver endpoint is independently supplied."""

import argparse
import random
from collections import Counter
from itertools import product

import boundary_screen as sc
from audit import independent_index, literal_source, mask_contains, replay_closure, summarize_mode
from scripts.work.W154.replay import within
from crop import no_adjacent_equal

PUBLIC = sc.WORK / "precision_public.json"
PRIVATE = sc.WORK / "precision_truth.json"
SELECTION = sc.WORK / "precision_selection.json"
OUTPUT = sc.RESULTS / "precision.json"
BEGIN = 202612031800000
ORDER = 202612031809999
STRATA = ("unrestricted", "no_double")
MODES = ("bucket", "width", "start", "end", "both")


def eligible_encoded(name, encoded):
    return name != "no_double" or all(no_adjacent_equal(rows) for rows, _ in encoded.values())


def generate():
    received, counters = [], {}
    geometry = sc.plant_menu()
    for trial, stratum in enumerate(STRATA):
        counters[stratum] = []
        for idx, periods in enumerate(sc.PERIODS):
            kept = 0
            statuses = Counter()
            for number in range(sc.DRAW_CAP):
                seed = BEGIN + (trial * len(sc.PERIODS) + idx) * sc.DRAW_CAP + number
                absent = 2 - kept % 2
                statuses["attempted"] += 1
                packet = sc.draw(geometry, seed, absent)
                if packet is None:
                    statuses["unmatched"] += 1
                    continue
                tracts, bank, sources, match = packet
                encoded = {arm: sc.encode(source, periods, (0, 0, 0), seed)
                           for arm, source in sources.items()}
                if not eligible_encoded(stratum, encoded):
                    statuses["adjacent"] += 1
                    continue
                annotation = [[b, b + width] for _, b, width in tracts]
                for arm, (rows, chart) in encoded.items():
                    received.append(({"rows": rows, "annotation": annotation},
                                     {"seed": seed, "stratum": stratum, "arm": arm, "tracts": tracts,
                                      "tuple_index": idx, "bank": bank, "source": sources[arm],
                                      "absent": None if arm == "two" else absent,
                                      "chart": chart, "match": match}))
                kept += 1
                if kept == sc.N_PER_TUPLE:
                    break
            counters[stratum].append({"tuple": periods, "kept": kept, **statuses})
    random.Random(ORDER).shuffle(received)
    sc.write(PUBLIC, [{"id": n, **packet} for n, (packet, _) in enumerate(received)])
    sc.write(PRIVATE, {"counts": counters, "packets": [
        {"id": n, **truth} for n, (_, truth) in enumerate(received)]})
    return {"draws": counters, "packets": len(received)}


def annotation_admits(window, mode, annotation):
    if not sc.accepts(window, "hinted"):
        return False
    if mode == "bucket":
        return True
    b, width = window[1:]
    if width > 18:
        return False
    if mode in ("start", "both") and b != annotation[0]:
        return False
    if mode in ("end", "both") and b + width != annotation[1]:
        return False
    return True


def seal():
    index = sc.compile_index()
    output = []
    for packet in sc.read(PUBLIC):
        rows = packet["rows"]
        options = [sc.aliases.matching_candidates(rows[0], row, hypothesis)
                   for row, hypothesis in zip(rows[1:], index)]
        modes = {}
        for mode in MODES:
            choices = [sc.aliases.propose([item for item in candidates if annotation_admits(item[2], mode, hints)],
                                          "narrow") for hints, candidates in zip(packet["annotation"], options)]
            windows = [choice[2] if choice else None for choice in choices]
            modes[mode] = {"choices": choices, "closure": sc.prior.score_windows(rows, windows, sc.PERIODS)}
        output.append({"id": packet["id"], "modes": modes})
    sc.write(SELECTION, {"public": sc.digest(PUBLIC), "packets": output})
    return {"sealed": sc.digest(SELECTION), "packets": len(output),
            "alias_index_checks": len(output) * sum(map(len, index)),
            "closure_stages": len(output) * len(MODES) * len(sc.PERIODS) * 3}


def validate_sampling(public, private):
    """Regenerate input draws and verify their stopping conditions and annotations."""
    by_seed = {}
    saved_rows = {case["id"]: case["rows"] for case in public}
    for record in private["packets"]:
        arms = by_seed.setdefault(record["seed"], {})
        assert record["arm"] not in arms
        arms[record["arm"]] = record
    assert len(by_seed) == sum(record["kept"] for stratum in private["counts"].values() for record in stratum)
    for trial, stratum in enumerate(STRATA):
        for idx, counts in enumerate(private["counts"][stratum]):
            retained = 0
            omissions = Counter()
            periods = sc.PERIODS[idx]
            for num in range(counts["attempted"]):
                seed = BEGIN + (trial * len(sc.PERIODS) + idx) * sc.DRAW_CAP + num
                absent = 2 - retained % 2
                expected = sc.draw(sc.plant_menu(), seed, absent)
                if expected is None:
                    assert seed not in by_seed
                    omissions["unmatched"] += 1
                    continue
                tracts, bank, sources, match = expected
                encoded = {arm: sc.encode(source, periods, (0, 0, 0), seed)
                           for arm, source in sources.items()}
                if stratum == "no_double":
                    repeated = any(row[pos - 1] == row[pos] for rows, _ in encoded.values()
                                   for row in rows for pos in range(1, len(row)))
                    if repeated:
                        assert seed not in by_seed
                        omissions["adjacent"] += 1
                        continue
                assert set(by_seed[seed]) == set(sc.ARMS)
                for arm, item in by_seed[seed].items():
                    rows, chart = encoded[arm]
                    assert rows == saved_rows[item["id"]]
                    assert item["chart"] == list(map(list, chart)) and item["bank"] == list(map(list, bank))
                    assert item["tracts"] == list(map(list, tracts)) and item["match"] == match
                    assert item["absent"] == (None if arm == "two" else absent)
                    assert item["stratum"] == stratum and item["tuple_index"] == idx
                    assert item["source"] == [[list(cell) for cell in row] for row in sources[arm]]
                retained += 1
                if retained == sc.N_PER_TUPLE:
                    assert num + 1 == counts["attempted"]
            assert retained == counts["kept"]
            for field in ("adjacent", "unmatched"):
                assert omissions[field] == counts.get(field, 0)


def replay_options(rows, maps):
    results = []
    for target, index in enumerate(maps, 1):
        eq = {(i, j) for i, j in product(range(26), repeat=2) if rows[0][i] == rows[target][j]}
        options = []
        for (setting, window), ties in index.items():
            if len(ties) < 2 or not eq.issuperset(ties):
                continue
            labels = {rows[0][i] for i, _ in ties}
            if len(labels) >= 2:
                options.append([len(labels), len(ties), list(window), setting])
        results.append(sorted(options, key=lambda x: (-x[0], -x[1], x[2][2], x[2], x[3])))
    return results


def replay_admits(window, mode, hint):
    if not mask_contains(window, "hinted"):
        return False
    positions = [window[1], window[1] + window[2]]
    return ((mode == "bucket" or window[2] <= 18)
            and all(positions[axis] == hint[axis] for axis in {
                "bucket": (), "width": (), "start": (0,), "end": (1,), "both": (0, 1)
            }[mode]))


def verify():
    public, truths, sealed = map(sc.read, (PUBLIC, PRIVATE, SELECTION))
    assert sealed["public"] == sc.digest(PUBLIC)
    assert len(public) == len(truths["packets"]) == len(sealed["packets"])
    validate_sampling(public, truths)
    index = independent_index()
    boards = {stratum: {mode: {arm: Counter() for arm in sc.ARMS} for mode in MODES}
              for stratum in STRATA}
    oracle = {stratum: {mode: Counter() for mode in MODES} for stratum in STRATA}
    menu_counts = {stratum: {mode: Counter() for mode in MODES} for stratum in STRATA}
    records = []
    for packet, expected, truth in zip(public, sealed["packets"], truths["packets"]):
        assert packet["id"] == expected["id"] == truth["id"]
        annotation = packet["annotation"]
        assert annotation == [[b, b + width] for _, b, width in truth["tracts"]]
        setting = truth["tuple_index"]
        stratum = truth["stratum"]
        rows = packet["rows"]
        options = replay_options(rows, index)
        chart = tuple(map(tuple, truth["chart"]))
        source = literal_source(rows, sc.PERIODS[setting], chart, tuple(map(tuple, truth["bank"])))
        assert source == [list(map(tuple, row)) for row in truth["source"]]
        outcomes = {}
        for mode in MODES:
            filtered = [[item for item in leg if replay_admits(item[2], mode, hint)]
                        for hint, leg in zip(annotation, options)]
            choices = [leg[0] if leg else None for leg in filtered]
            assert choices == expected["modes"][mode]["choices"]
            survivors, mismatches = replay_closure(rows, choices, chart, expected["modes"][mode]["closure"])
            tally = boards[stratum][mode][truth["arm"]]
            outcomes[mode] = summarize_mode(tally, truth["arm"], {"choices": choices}, truth,
                                            survivors, mismatches[setting])
            if truth["arm"] == "two":
                correct = [any(within(item[2], tract) for item in leg)
                           for tract, leg in zip(truth["tracts"], filtered)]
                exact = [any(item[2] == tract and item[3] == setting for item in leg)
                         for tract, leg in zip(truth["tracts"], filtered)]
                oracle[stratum][mode].update({"exact_legs": sum(exact), "exact_dual": all(exact),
                                             "contained_legs": sum(correct), "contained_dual": all(correct)})
                count_by_width = menu_counts[stratum][mode]
                for hint in annotation:
                    for window in sc.GEOMETRIES:
                        if replay_admits(window, mode, hint):
                            count_by_width[window[2]] += 1
        records.append({"id": packet["id"], "stratum": stratum, "arm": truth["arm"],
                        "tuple_index": setting, "tracts": truth["tracts"], "outcomes": outcomes})
    qualifying = {}
    for mode in ("start", "end"):
        qualifying[mode] = all(
            group[mode]["two"]["correct_dual_unique_true"] >= 40
            and group[mode]["two"]["true_rejected_at_correct_dual"] == 0
            and group[mode]["two"]["packets"] == 48
            and all(group[mode][arm]["false_dual"] <= 4 and group[mode][arm]["packets"] == 48
                    for arm in ("one", "renamed"))
            for group in boards.values())
    summary = {"draws": truths["counts"], "boards": boards, "oracle": oracle,
               "summed_geometry_counts_by_width_over_plant_legs": menu_counts,
               "qualification": qualifying, "reencoded_cells": len(public) * 78,
               "closure_stages_replayed": len(public) * len(MODES) * len(sc.PERIODS) * 3}
    sc.write(OUTPUT, {"pins": {path.name: sc.digest(path) for path in (PUBLIC, PRIVATE, SELECTION)},
                      **summary, "packets": records})
    return {"draws": summary["draws"], "qualification": qualifying,
            "reencoded_cells": summary["reencoded_cells"],
            "closure_stages_replayed": summary["closure_stages_replayed"],
            "qualified_duals": {stratum: {mode: boards[stratum][mode]["two"]["correct_dual_unique_true"]
                                         for mode in MODES} for stratum in STRATA},
            "exact_duals": {stratum: {mode: boards[stratum][mode]["two"]["exact_dual_unique_true"]
                                     for mode in MODES} for stratum in STRATA}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "seal", "verify"))
    args = parser.parse_args()
    sc.run_stage(f"precision_{args.stage}", {"generate": generate, "seal": seal, "verify": verify}[args.stage])
