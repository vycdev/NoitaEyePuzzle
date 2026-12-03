"""Enumerate the complete W148 linked pool menu using necessary span counts."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import comb
import sys
import time

from common import (
    CASES, GENERATED, LABELS, LENGTHS, OUTPUT, SOURCE, TRAIN_BODIES,
    case_directory, dump, load, sha,
)
from fit import copy_reduction, trial, verified_arrows


ARMS = ("linked", "permuted")
METHODS = ("copies", "widths")


def span_constraints(panel):
    pairs = []
    for left, right in zip(panel[:6:2], panel[1:6:2]):
        a, b = left["span"], right["span"]
        extra_left = a[1] - a[0] - left["width"]
        extra_right = b[1] - b[0] - right["width"]
        if extra_left % 2 == 0 and extra_right % 2 == 0:
            pairs.append((Counter(left["glyphs"][a[0]:a[1]]),
                          Counter(right["glyphs"][b[0]:b[1]]),
                          extra_left // 2, extra_right // 2))
    return pairs


def eligible(panel):
    pools = set()
    for left, right, needed_left, needed_right in span_constraints(panel):
        groups = defaultdict(list)
        for label in LABELS:
            groups[left[label], right[label]].append(label)
        for a, b in combinations(LABELS, 2):
            want = (needed_left - left[a] - left[b], needed_right - right[a] - right[b])
            pools.update((a, b, c) for c in groups.get(want, ()) if c > b)
    return sorted(pools)


def score(panel, pool):
    reductions = [copy_reduction(body, set(pool), "linked") for body in panel]
    if None in reductions:
        return (0, 0), (0, 0)
    widths, arrows = 0, []
    for i in range(0, 6, 2):
        a, b = reductions[i:i + 2]
        width = panel[i]["width"]
        widths += len(a["glyphs"]) == len(b["glyphs"]) == width
        arrows.append(verified_arrows(a, b, width))
    return (sum(arrow > 0 for arrow in arrows), sum(arrows)), (widths, 0)


def winners(rows):
    if not rows:
        return {"best": [0, 0], "top": [], "winner": None}
    best = max(item[1] for item in rows)
    top = [list(pool) for pool, points in rows if points == best]
    return {"best": list(best), "top": top, "winner": top[0] if len(top) == 1 else None}


def train(panel):
    scores = {"copies": [], "widths": []}
    pools = eligible(panel)
    for pool in pools:
        for method, points in zip(METHODS, score(panel, pool)):
            if points[0]:
                scores[method].append((pool, points))
    return {"shortlist": len(pools), "universe": comb(len(LABELS), 3),
            "fits": {method: winners(rows) for method, rows in scores.items()},
            "rows": scores}


def learned_path(experiment):
    return GENERATED / experiment / "wider_learned.json"


def prediction_path(experiment):
    return GENERATED / experiment / "wider_predicted.json"


def learn(experiment):
    results = []
    for case in range(CASES):
        path = case_directory(experiment, "training", case)
        results.append({arm: train(load(path / f"{arm}.json")) for arm in ARMS})
    return {"case": results}


def held_out(panel, fits):
    pools = {method: fits[method]["winner"] for method in METHODS}
    return {**{method: trial(panel, pool, "linked") for method, pool in pools.items()},
            "constant_copies_pool": trial(panel, pools["copies"], "constant")}


def predict(experiment):
    trained = load(learned_path(experiment))
    results = []
    for case in range(CASES):
        path = case_directory(experiment, "withheld", case)
        results.append({arm: held_out(load(path / f"{arm}.json"), trained["case"][case][arm]["fits"])
                        for arm in ARMS})
    return {"training_seal_sha256": sha(learned_path(experiment)), "case": results}


def replay_shortlist(panel):
    pairs = []
    for i in (0, 2, 4):
        body_a, body_b = panel[i:i + 2]
        lo_a, hi_a = body_a["span"]
        lo_b, hi_b = body_b["span"]
        delta_a, delta_b = hi_a - lo_a - body_a["width"], hi_b - lo_b - body_b["width"]
        if delta_a % 2 or delta_b % 2:
            continue
        a = [body_a["glyphs"][lo_a:hi_a].count(symbol) for symbol in LABELS]
        b = [body_b["glyphs"][lo_b:hi_b].count(symbol) for symbol in LABELS]
        pairs.append((a, b, delta_a // 2, delta_b // 2))
    found = set()
    trials = 0
    for a, b, x, y in pairs:
        for i in LABELS:
            for j in range(i + 1, len(LABELS)):
                need_x = x - a[i] - a[j]
                need_y = y - b[i] - b[j]
                for k in range(j + 1, len(LABELS)):
                    trials += 1
                    if a[k] == need_x and b[k] == need_y:
                        found.add((i, j, k))
    return found, trials


def audit_fits(panel, training_row):
    from replay import pair_arrows, reduced

    pools, trials = replay_shortlist(panel)
    assert len(pools) == training_row["shortlist"]
    assert pools == set(eligible(panel))
    replayed = {method: [] for method in METHODS}
    for pool in sorted(pools):
        reductions = [reduced(body, pool, "linked") for body in panel]
        if None in reductions:
            continue
        a = [pair_arrows(reductions[i], reductions[i + 1], panel[i]["width"])
             for i in (0, 2, 4)]
        exact_pairs = sum(bool(arrow) for arrow in a)
        if exact_pairs:
            replayed["copies"].append([list(pool), [exact_pairs, sum(a)]])
        width_pairs = sum(len(reductions[i]["positions"]) == panel[i]["width"]
                          and len(reductions[i + 1]["positions"]) == panel[i]["width"]
                          for i in (0, 2, 4))
        if width_pairs:
            replayed["widths"].append([list(pool), [width_pairs, 0]])
    assert replayed == training_row["rows"]
    for method, rows in replayed.items():
        rank = max((points for _, points in rows), default=[0, 0])
        top = [pool for pool, points in rows if points == rank]
        actual = training_row["fits"][method]
        assert actual == {"best": rank, "top": top, "winner": top[0] if len(top) == 1 else None}
    return trials


def counts_and_state(fit, pool):
    if not fit["top"]:
        return "no_support"
    if len(fit["top"]) != 1:
        return "tie_with_truth" if pool in fit["top"] else "tie_without_truth"
    return "right" if fit["winner"] == pool else "wrong"


def audit(experiment):
    from replay import audit_prediction, normalized_runes, replay_encoding

    base = GENERATED / experiment
    manifest = load(base / "manifest.json")
    assert manifest["source_sha256"] == sha(SOURCE)
    for file, digest in manifest["files_sha256"].items():
        assert sha(base / file) == digest
    learned = load(learned_path(experiment))
    withheld = load(prediction_path(experiment))
    assert withheld["training_seal_sha256"] == sha(learned_path(experiment))
    runes = normalized_runes()
    rows, tally = [], Counter()
    for case in range(CASES):
        truth = load(case_directory(experiment, "truth", case) / "key.json")
        pool = truth["pool"]
        case_row = {"case": case, "pool": pool}
        for arm in ARMS:
            training_panel, heldout_panel = [
                load(case_directory(experiment, split, case) / f"{arm}.json")
                for split in ("training", "withheld")]
            all_bodies = training_panel + heldout_panel
            assert len(training_panel) == TRAIN_BODIES
            truths = [replay_encoding(body, key, arm, {"body": i, "pool": pool}, runes, manifest)
                      for i, (body, key) in enumerate(zip(all_bodies, truth["bodies"]))]
            tally["encoding_cells"] += sum(LENGTHS)
            training = learned["case"][case][arm]
            tally["all_triple_width_checks"] += audit_fits(training_panel, training)
            held = withheld["case"][case][arm]
            counts = Counter(glyph for body in training_panel for glyph in body["glyphs"])
            ordered = sorted(counts, key=lambda glyph: (counts[glyph], glyph))
            ranks = [ordered.index(glyph) + 1 if glyph in counts else None for glyph in pool]
            case_row[arm] = {"shortlist": training["shortlist"],
                             "ranks": ranks, "support": {mode: len(training["rows"][mode])
                                                        for mode in METHODS}}
            for mode in METHODS:
                fit = training["fits"][mode]
                test = audit_prediction(heldout_panel, truths[-2:], fit["winner"], "linked", held[mode])
                test.update({"state": counts_and_state(fit, pool), "winner": fit["winner"],
                             "best": fit["best"], "ties": len(fit["top"]),
                             "qualify": fit["winner"] == pool and test["anonymous"] and test["exact"] == 2})
                case_row[arm][mode] = test
            case_row[arm]["constant"] = audit_prediction(
                heldout_panel, truths[-2:], training["fits"]["copies"]["winner"],
                "constant", held["constant_copies_pool"],
            )
        rows.append(case_row)
    summary = {}
    for arm in ARMS:
        summary[arm] = {}
        for mode in METHODS:
            mode_rows = [row[arm][mode] for row in rows]
            summary[arm][mode] = {"states": Counter(row["state"] for row in mode_rows),
                                  "qualify": sum(row["qualify"] for row in mode_rows),
                                  "anon": sum(row["anonymous"] for row in mode_rows),
                                  "exact_both": sum(row["exact"] == 2 for row in mode_rows)}
        summary[arm]["coverage"] = {
            limit: sum(all(rank is not None and rank <= limit for rank in row[arm]["ranks"])
                       for row in rows) for limit in (16, 24, 40)}
    wins = [i for i, row in enumerate(rows)
            if row["linked"]["copies"]["qualify"] and row["linked"]["constant"]["exact"] < 2]
    restored = summary["linked"]["copies"]["qualify"]
    negatives = summary["permuted"]["copies"]["qualify"]
    summary["linked_wins"] = wins
    summary["qualified"] = restored >= 18 and negatives <= 2 and len(wins) >= 12
    summary["net_copy_gain_over_widths"] = restored - summary["linked"]["widths"]["qualify"]
    return {"summary": summary, "checks": tally, "cases": rows,
            "fragments": manifest["fragments"], "manifest_sha256": sha(base / "manifest.json"),
            "training_sha256": sha(learned_path(experiment)), "predicted_sha256": sha(prediction_path(experiment))}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("generate", "learn", "predict", "audit"):
        raise SystemExit("usage: wider.py generate|learn|predict|audit main|wider")
    phase, experiment = sys.argv[1:]
    start = time.monotonic()
    if phase == "generate":
        from generate import generate

        assert experiment == "wider"
        generate(experiment, (2, 12, 22, 32), 2)
        return
    if phase == "learn":
        result, path = learn(experiment), learned_path(experiment)
    elif phase == "predict":
        result, path = predict(experiment), prediction_path(experiment)
    else:
        result, path = audit(experiment), OUTPUT / f"wider_{experiment}.json"
    duration = time.monotonic() - start
    if phase == "audit":
        result["seconds"] = duration
        print(json.dumps(result["summary"], sort_keys=True))
    dump(path, result)
    print(f"{experiment} wider {phase}: {duration:.3f}s, SHA-256 {sha(path)}")


if __name__ == "__main__":
    main()
