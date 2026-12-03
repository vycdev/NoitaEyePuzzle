"""W108's exact single-shared-glyph check and matched false bridges."""

import json
from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import signal
from time import perf_counter

from affine_join import (
    BOOKS, GENERATED_DIR, MOVES, PROPOSAL_CAP, RESULT_DIR, Model, Plant,
    dump, encode_source, normalize, read_book, seed, start_pool, without_overlaps,
)
from exact_replay import P, Key, alias, alias_key, explicit_replay, key_id
from slope_ladder import CASE_IDS as SLOPE_CASES
from window_ladder import BASELINE, PRIMARY, draw_fresh, fit, forecast, known_key, traces_for


PRIOR_INPUTS = (BASELINE, RESULT_DIR / "window_ladder.json")
SLOPE_RECEIPT = RESULT_DIR / "slope_ladder.json"


def remove_prior(pool, stages, edition):
    for stage in stages:
        for record in stage["cases"]:
            if record["edition"] == edition:
                for window in record.get("plant", record)["windows"]:
                    pool = without_overlaps(pool, window["rune"], window["start"])
    return pool


def prior_stages():
    stages = [json.loads(path.read_text()) for path in PRIOR_INPUTS]
    reserved = []
    for edition in BOOKS:
        book = read_book(edition)
        pool = remove_prior(start_pool(book), stages, edition)
        for case in SLOPE_CASES:
            plant = draw_fresh(edition, case, book, pool)
            if plant is None:
                continue
            windows = [{"rune": w.rune, "start": w.start} for w in plant.windows]
            reserved.append({"edition": edition, "case": case, "windows": windows})
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
    if SLOPE_RECEIPT.exists():
        actual = json.loads(SLOPE_RECEIPT.read_text())["cases"]
        actual_locations = [(r["edition"], r["case"], [(w["rune"], w["start"]) for w in r["windows"]]) for r in actual]
        reserved_locations = [(r["edition"], r["case"], [(w["rune"], w["start"]) for w in r["windows"]])
                              for r in reserved]
        assert actual_locations == reserved_locations
    return [*stages, {"cases": reserved}]


def scales(left_g, right_g, moves, p):
    """Derive transport scales from the action displacement at the sole shared glyph."""
    forced = None
    for slope, left_offset, right_offset in moves:
        left_displacement = ((slope - 1) * left_g + left_offset) % p
        right_displacement = ((slope - 1) * right_g + right_offset) % p
        if right_displacement == 0:
            if left_displacement:
                return ()
            continue
        scale = left_displacement * pow(right_displacement, -1, p) % p
        if scale == 0 or forced is not None and forced != scale:
            return ()
        forced = scale
    return range(1, p) if forced is None else (forced,)


def brute_admissible_scales(left_g, right_g, moves, p, all_points=False):
    """Check transposed permutations at all points, or at 0 and 1 for affine maps."""
    tested = range(p) if all_points else (0, 1)
    passing = []
    for scale in range(1, p):
        shift = left_g - scale * right_g
        if all((scale * ((slope * x + right_offset) % p) + shift) % p
               == (slope * ((scale * x + shift) % p) + left_offset) % p
               for slope, left_offset, right_offset in moves for x in tested):
            passing.append(scale)
    return tuple(passing)


def tiny_audit():
    cases = {}
    for p in (3, 5, 7):
        counts = {"checked": 0, "none": 0, "one": 0, "all": 0}
        for left_g, right_g, slope, left_b, right_b in product(range(p), range(p), range(1, p), range(p), range(p)):
            move = [(slope, left_b, right_b)]
            inferred = tuple(scales(left_g, right_g, move, p))
            assert inferred == brute_admissible_scales(left_g, right_g, move, p, all_points=True)
            counts["checked"] += 1
            counts[{0: "none", 1: "one", p - 1: "all"}[len(inferred)]] += 1
        cases[str(p)] = counts
    return cases


def draw(edition, index, book, pool):
    seeds = {name: seed("single-bridge", edition, index, name)
             for name in ("source", "chart", "moves", "reset")}
    source, chart_rng, move_rng, reset = map(random.Random, seeds.values())
    for attempt in range(1, PROPOSAL_CAP + 1):
        left = source.choice(pool)
        right = source.choice(without_overlaps(pool, *left))
        chart = list(range(P))
        chart_rng.shuffle(chart)
        slopes = tuple(move_rng.sample(range(1, P), len(MOVES)))
        offsets = tuple(move_rng.randrange(P) for _ in MOVES)
        windows = tuple(encode_source(book, at, reset.randrange(P), chart, slopes, offsets)
                        for at in (left, right))
        first, second = traces_for(windows, PRIMARY)
        if len(first.support & second.support) == 1 and min(len(first.support), len(second.support)) >= 2:
            return Plant(edition, index, attempt, seeds, tuple(chart), slopes, offsets, windows)
    return None


def local_signature(key, trace, slopes):
    local = Model({glyph: key.coords[glyph] for glyph in trace.support},
                  {action: key.offsets[action] for action in set(trace.training)})
    gauge = tuple(dict.fromkeys(trace.glyphs))[:2]
    normalized = normalize(local, gauge, slopes)
    return key_id(Key(normalized.coordinates, normalized.offsets))


def joined_pair_counts(common, traces, slopes):
    pairs = {tuple(local_signature(key, trace, slopes) for trace in traces) for key in common}
    return len(pairs), len(common) - len(pairs)


def sample_menu(keys, truth):
    assert key_id(truth) in {key_id(key) for key in keys}
    other = [key for key in keys if key != truth]
    return [truth, *other[:15]]


def audit_pairs(traces, menus, expected, slopes):
    shared, = traces[0].support & traces[1].support
    counts = {"pairs": 0, "zero_scales": 0, "one_scale": 0, "all_scales": 0, "legal_charts": 0,
              "extra_legal_scales": 0, "truth_offset_scale_choices": None}
    known_ids = {key_id(key) for key in expected}
    for left, right in product(*menus):
        left_g, right_g = left.coords[shared], right.coords[shared]
        moves = [(slopes[m], left.offsets[m], right.offsets[m])
                 for m in sorted(left.offsets.keys() & right.offsets.keys())]
        inferred = tuple(scales(left_g, right_g, moves, P))
        assert inferred == brute_admissible_scales(left_g, right_g, moves, P)
        counts[{0: "zero_scales", 1: "one_scale", P - 1: "all_scales"}[len(inferred)]] += 1
        if counts["pairs"] == 0:
            counts["truth_offset_scale_choices"] = len(inferred)
        counts["pairs"] += 1
        legal = 0
        for scale in inferred:
            shift = (left_g - scale * right_g) % P
            chart = {**left.coords, **{glyph: (scale * value + shift) % P for glyph, value in right.coords.items()}}
            if len(set(chart.values())) != len(chart):
                continue
            offsets = {**left.offsets, **{action: (scale * value + (1 - slopes[action]) * shift) % P
                                        for action, value in right.offsets.items()}}
            assert key_id(Key(chart, offsets)) in known_ids
            legal += 1
        counts["legal_charts"] += legal
        counts["extra_legal_scales"] += max(legal - 1, 0)
    return counts


def false_bridge(traces):
    left, right = traces
    original, = left.support & right.support
    spare = min(set(range(P)) - left.support - right.support)
    left_private = next(g for g in left.glyphs if g != original)
    right_private = next(g for g in right.glyphs if g != original)
    return (left, alias(alias(right, original, spare), right_private, left_private)), (
        (original, spare), (right_private, left_private),
    )


def screen(plant):
    traces = traces_for(plant.windows, PRIMARY)
    slopes = plant.slopes
    local, common, examined = fit(traces, slopes, audit_locals=True)
    assert key_id(known_key(plant, traces)) in {key_id(key) for key in common}
    local_truth = [known_key(plant, (trace,)) for trace in traces]
    menus = [sample_menu(keys, truth) for keys, truth in zip(local, local_truth)]
    audited = audit_pairs(traces, menus, common, slopes)
    pairs, extra = joined_pair_counts(common, traces, slopes)
    decoy_traces, renames = false_bridge(traces)
    decoy_local, decoy_common, decoy_examined = fit(decoy_traces, slopes, audit_locals=True)
    assert tuple(map(len, decoy_local)) == tuple(map(len, local))
    right_menu = menus[1]
    for old, new in renames:
        right_menu = [alias_key(key, old, new) for key in right_menu]
    assert {key_id(key) for key in right_menu} <= {key_id(key) for key in decoy_local[1]}
    decoy_audit = audit_pairs(decoy_traces, (menus[0], right_menu), decoy_common, slopes)
    decoy_pairs, decoy_extra = joined_pair_counts(decoy_common, decoy_traces, slopes)
    return {
        "edition": plant.edition, "case": plant.case, "proposals": plant.proposals,
        "locals": list(map(len, local)), "joint_charts": len(common), "joint_pairs": pairs,
        "extra_scales": extra, "examined": examined, "sample_audit": audited,
        "wrong_total": len(local[0]) * len(local[1]) - 1, "wrong_pruned": len(local[0]) * len(local[1]) - pairs,
        "predictions": [forecast(common, trace, slopes) for trace in traces],
        "separate": [forecast(keys, trace, slopes) for keys, trace in zip(local, traces)],
        "named_ceiling": [explicit_replay(known_key(plant, traces), trace, slopes)[-8:] for trace in traces],
        "decoy": {"rename": renames, "charts": len(decoy_common), "pairs": decoy_pairs,
                  "extra_scales": decoy_extra, "examined": decoy_examined, "sample_audit": decoy_audit},
    }


def grade(record, plant):
    truth = [window.path[-8:] for window in plant.windows]
    full = Key(dict(zip(plant.chart, range(P))), dict(enumerate(plant.offsets)))
    for trace, window in zip(traces_for(plant.windows, PRIMARY), plant.windows):
        assert explicit_replay(full, trace, plant.slopes) == window.path[PRIMARY + 1:]
    for field in ("predictions", "separate", "named_ceiling"):
        pairs = [(value, target) for guess, actual in zip(record[field], truth)
                 for value, target in zip(guess, actual)]
        record[field + "_correct"] = sum(y == goal for y, goal in pairs)
        record[field + "_errors"] = sum(y is not None and y != goal for y, goal in pairs)
    record["truth"] = truth
    record["seeds"], record["slopes"], record["chart"], record["offsets"] = (
        plant.seeds, plant.slopes, plant.chart, plant.offsets,
    )
    record["windows"] = [{"rune": w.rune, "start": w.start, "line": w.line,
                          "actions": w.moves, "path": w.path} for w in plant.windows]


def summarize(records, missing):
    summary = {
        "packets": len(records), "missing": missing,
        "wrong_packets": sum(r["wrong_total"] > 0 for r in records),
        "wrong_total": sum(r["wrong_total"] for r in records),
        "wrong_pruned": sum(r["wrong_pruned"] for r in records),
        "unique_joins": sum(r["joint_charts"] == 1 for r in records),
        "extra_legal_scales": sum(r["extra_scales"] for r in records),
        "holdout_total": sum(r["predictions_correct"] for r in records),
        "errors": sum(r["predictions_errors"] for r in records),
        "separate_correct": sum(r["separate_correct"] for r in records),
        "named_ceiling": sum(r["named_ceiling_correct"] for r in records),
        "holdout_passes": sum(r["predictions_correct"] >= 4 and r["predictions_errors"] == 0 for r in records),
        "false_bridges_rejected": sum(r["decoy"]["charts"] == 0 for r in records),
        "sample_audit_pairs": sum(r["sample_audit"]["pairs"] + r["decoy"]["sample_audit"]["pairs"]
                                 for r in records),
    }
    if missing or summary["wrong_packets"] < 12:
        summary["verdict"] = "UNCLEAR"
    elif (summary["errors"] or summary["holdout_passes"] < 12 or summary["false_bridges_rejected"] < 12
          or summary["wrong_pruned"] * 4 < summary["wrong_total"] * 3):
        summary["verdict"] = "MISSED"
    else:
        summary["verdict"] = "QUALIFIED"
    return summary


def main():
    signal.alarm(900)
    began = perf_counter()
    tiny = tiny_audit()
    prior = prior_stages()
    selected, plants, missing = [], [], []
    for edition in BOOKS:
        book = read_book(edition)
        pool = remove_prior(start_pool(book), prior, edition)
        for index in range(8):
            plant = draw(edition, index, book, pool)
            if plant is None:
                missing.append((edition, index))
                continue
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
            selected.append(screen(plant))
            plants.append(plant)
    sealed = GENERATED_DIR / "single_bridge_predictions.json"
    dump(sealed, [{key: record[key] for key in ("edition", "case", "predictions", "separate")} for record in selected])
    for record, plant in zip(selected, plants):
        grade(record, plant)
    summary = summarize(selected, missing)
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(),
               "runtime_seconds": perf_counter() - began, "tiny_audit": tiny, "summary": summary, "cases": selected}
    dump(RESULT_DIR / "single_bridge.json", receipt)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
