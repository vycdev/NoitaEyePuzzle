"""Supplied-roster test of direction-specific cyclic gap prediction."""

from argparse import ArgumentParser
from itertools import combinations, permutations, repeat
from math import fsum, isfinite, log
from random import Random
from statistics import median
from time import process_time

import numpy as np

from audit import deck_emit, literal_key
from bench import ALPHABET, BULK, LENGTHS, RESULTS, encode, key_for, load, save, sha, utc
from population import binomial_wait, process_same

ARMS = ("visit", "panel", "clock")
BASE = 32750000


def canonical(block):
    j = block.index(min(block))
    return list(block[j:]) + list(block[:j])


def create(i, widths, replay=False):
    base = BASE + 8 * i
    rng = Random(base)
    rename = Random(base + 2)
    if replay:
        pools, initial = literal_key(widths, base + 1)
    else:
        pools, initial = key_for(widths, base + 1)
    labels = [a for a, copies in zip(ALPHABET, widths) for _ in repeat(None, copies)]
    arms = {k: [] for k in ARMS}
    truth = {k: [] for k in ARMS}
    for length in LENGTHS:
        plain = "".join(labels[rng.randrange(83)] for _ in range(length))
        if replay:
            visit = deck_emit(plain, pools, initial)
            clock = deck_emit(plain, pools, initial, clock=True)
        else:
            visit = encode(plain, pools, initial, ALPHABET, "visit")
            clock = encode(plain, pools, initial, ALPHABET, "clock")
        permuted = [rename.sample(block, len(block)) for block in pools]
        mapping = {g: h for a, b in zip(pools, permuted) for g, h in zip(a, b)}
        arms["visit"].append(visit)
        arms["panel"].append([mapping[g] for g in visit])
        arms["clock"].append(clock)
        for arm in ARMS:
            truth[arm].append([canonical(g) for g in (permuted if arm == "panel" else pools)])
    fits = {"index": i, "roster": sorted(sorted(x) for x in pools), "training": {k: v[:5] for k, v in arms.items()}}
    # Restore the same presentation order for all known and hidden rosters.
    order = sorted(range(len(pools)), key=lambda j: sorted(pools[j]))
    answers = {"index": i, "held": {k: v[5:] for k, v in arms.items()},
               "order": {k: [[row[j] for j in order] for row in v[5:]] for k, v in truth.items()}}
    return fits, answers


def laws(replay=False):
    waiting = process_same if replay else binomial_wait
    out = {}
    for m in (3, 4):
        for length in LENGTHS:
            joint = []
            grid = np.arange(1, length)
            for d in range(1, m):
                exact = waiting(d, m / 83, length) * (length - grid)
                joint.append(np.r_[exact[:31], exact[31:].sum()])
            raw = np.array(joint)
            neutral = raw.sum(axis=0)
            out[m, length] = {"conditional": raw / raw.sum(axis=1, keepdims=True),
                              "neutral": neutral / neutral.sum()}
    return out


def events(body, roster, replay=False):
    by_pool = []
    position = {x: [] for x in range(83)}
    for t, x in enumerate(body):
        position[x].append(t)
    for pool in roster:
        if replay:
            found = []
            for a, b in combinations(pool, 2):
                project = sorted([(p, a) for p in position[a]] + [(p, b) for p in position[b]])
                for (u, x), (v, y) in zip(project, project[1:]):
                    if x != y:
                        found.append((v, x, y, min(32, v - u)))
            outcomes = sorted(found)
        else:
            approximate = sorted((t, g) for g in pool for t in position[g])
            most_recent = {g: -1 for g in pool}
            outcomes = []
            for t, current in approximate:
                for other in pool:
                    if most_recent[other] > most_recent[current] and other != current:
                        outcomes.append((t, other, current, min(t - most_recent[other], 32)))
                most_recent[current] = t
        by_pool.append(outcomes)
    return by_pool


def encode_rank(pool):
    return {g: p for p, g in enumerate(pool)}


def cost(block_events, length, order, model):
    m = len(order)
    source = encode_rank(order)
    density = model[m, length]["conditional"]
    values = [float(density[(source[b] - source[a]) % m - 1, distance - 1])
              for _, a, b, distance in block_events]
    if any(v == 0 for v in values):
        return float("inf")
    return fsum(-log(v) for v in values)


def neutral(block_events, length, width, model):
    freq = model[width, length]["neutral"]
    return fsum(-log(freq[g - 1]) for _, _, _, g in block_events)


def best_orientation(pool, by_body, model):
    feasible = []
    for tail in permutations(pool[1:]):
        order = [pool[0], *tail]
        terms = [cost(rows, length, order, model) for rows, length in zip(by_body, LENGTHS[:5], strict=True)]
        if all(isfinite(x) for x in terms):
            feasible.append((round(fsum(terms) * 10**10), order))
    return min(feasible)[1] if feasible else None


def fit(case, model, replay=False):
    begin = process_time()
    roster = case["roster"]
    rng = Random(BASE + 8 * case["index"] + 3)
    output = {}
    for arm in ARMS:
        bodies = case["training"][arm]
        identified = []
        shape_only = []
        blocks = [events(body, roster, replay) for body in bodies]
        for j, pool in enumerate(roster):
            entries = [b[j] for b in blocks]
            randomized = []
            for panel in entries:
                distances = [g for _, _, _, g in panel]
                rng.shuffle(distances)
                randomized.append([(*event[:3], g) for event, g in zip(panel, distances, strict=True)])
            identified.append(best_orientation(pool, entries, model))
            shape_only.append(best_orientation(pool, randomized, model))
        output[arm] = {"timing": identified, "permuted": shape_only,
                       "eligible": [sum(sum(g in set(body) for g in p) >= 2 for body in bodies) >= 2
                                    for p in roster]}
        if process_time() - begin > 45:
            return {"index": case["index"], "status": "capped", "options": output}
    return {"index": case["index"], "status": "complete", "options": output,
            "cpu_seconds": process_time() - begin}


def grade(case, solution, held, model, replay=False):
    assert case["index"] == solution["index"] == held["index"]
    row = {"index": case["index"], "status": solution["status"]}
    if solution["status"] != "complete":
        return row
    roster = case["roster"]
    row["arms"] = {}
    for arm, fitted in solution["options"].items():
        totals = {k: 0. for k in ("timing", "permuted", "neutral", "oracle")}
        correct = {"timing": 0, "permuted": 0}
        eligible = sum(fitted["eligible"])
        samples = 0
        for j, body in enumerate(held["held"][arm]):
            blocks = events(body, roster, replay)
            for k, (pool, observed, true) in enumerate(zip(roster, blocks, held["order"][arm][j], strict=True)):
                samples += len(observed)
                neutral_loss = neutral(observed, len(body), len(pool), model)
                totals["neutral"] += neutral_loss
                totals["oracle"] += cost(observed, len(body), true, model)
                for obj in correct:
                    orientation = fitted[obj][k]
                    totals[obj] += cost(observed, len(body), orientation, model) if orientation else neutral_loss
                    correct[obj] += int(fitted["eligible"][k] and orientation == true)
        accuracy = {k: correct[k] / (4 * eligible) if eligible else 0.0 for k in correct}
        loss = {k: v / samples if isfinite(v) else None for k, v in totals.items()}
        flagged = (accuracy["timing"] >= .80 and loss["timing"] is not None
                   and loss["timing"] < loss["neutral"])
        row["arms"][arm] = {"eligible_pools": eligible, "samples": samples, "accuracy": accuracy,
                            "loss": loss, "correct": correct, "flag": flagged}
    return row


def decision(rows):
    results = {}
    complete = all(r["status"] == "complete" for r in rows)
    for arm in ARMS:
        checked = [r["arms"][arm] for r in rows if r["status"] == "complete"]
        if not checked:
            results[arm] = {"n": 0}
            continue
        acc = {k: median([r["accuracy"][k] for r in checked]) for k in ("timing", "permuted")}
        results[arm] = {"n": len(checked), "accuracy": acc, "median_accuracy_delta": acc["timing"] - acc["permuted"],
                        "flags": sum(r["flag"] for r in checked),
                        "lower_held_loss": sum(r["loss"]["timing"] is not None and
                                               r["loss"]["timing"] < r["loss"]["neutral"] for r in checked),
                        "invalid_timing_loss": sum(r["loss"]["timing"] is None for r in checked)}
    s = results["visit"]
    passed = (complete and s["median_accuracy_delta"] >= .10 and s["lower_held_loss"] >= 18
              and all(results[k]["flags"] <= 2 for k in ARMS[1:]))
    return {"threshold_met": passed, "arms": results}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("draw", "fit", "grade", "audit"))
    action = parser.parse_args().phase
    begin = utc()
    widths = load(RESULTS / "calibration.json")["widths"]
    training_file = BULK / "orientation_train.json"
    held_file = BULK / "orientation_held.json"
    draw_file = RESULTS / "orientation_draw.json"
    fit_file = RESULTS / "orientation_fit.json"
    grade_file = RESULTS / "orientation_grade.json"
    if action == "draw":
        fit_rows, held_rows = zip(*(create(i, widths) for i in range(24)))
        save(training_file, fit_rows)
        save(held_file, held_rows)
        save(draw_file, {"utc_started": begin, "train_sha256": sha(training_file), "held_sha256": sha(held_file)})
    elif action == "fit":
        assert load(draw_file)["train_sha256"] == sha(training_file)
        model = laws()
        selection = [fit(tr, model) for tr in load(training_file)]
        save(fit_file, {"utc_started": begin, "utc_finished": utc(), "selection": selection,
                        "train_sha256": sha(training_file)})
    elif action == "grade":
        assert load(draw_file)["held_sha256"] == sha(held_file)
        selected = load(fit_file)
        assert selected["train_sha256"] == sha(training_file)
        model = laws()
        rows = [grade(tr, choose, hold, model) for tr, choose, hold in zip(
            load(training_file), selected["selection"], load(held_file), strict=True)]
        summary = decision(rows)
        save(grade_file, {"utc_started": begin, "selection_sha256": sha(fit_file),
                          "rows": rows, "summary": summary})
        print(summary, flush=True)
    else:
        model = laws(True)
        baseline = laws()
        assert all(np.allclose(value[k], baseline[key][k], atol=1e-12)
                   for key, value in model.items() for k in value)
        selected = load(fit_file)["selection"]
        packet_result = load(grade_file)
        checked = 0
        received = zip(load(training_file), load(held_file), selected, packet_result["rows"], strict=True)
        for i, (tr, ho, fit_row, grade_row) in enumerate(received):
            verify_tr, verify_ho = create(i, widths, replay=True)
            assert verify_tr == tr and verify_ho == ho
            selected = fit(tr, model, replay=True)
            assert selected["status"] == fit_row["status"] and selected["options"] == fit_row["options"]
            checked_row = grade(tr, selected, ho, model, replay=True)
            for arm, reading in checked_row["arms"].items():
                expected = grade_row["arms"][arm]
                assert all(expected[k] == reading[k] for k in ("accuracy", "eligible_pools", "samples", "flag"))
                for obj, loss in reading["loss"].items():
                    other = expected["loss"][obj]
                    assert (loss is None and other is None) or (abs(loss - other) < 1e-12)
                checked += reading["samples"]
        assert packet_result["summary"] == decision(packet_result["rows"])
        receipt = {"utc_started": begin, "utc_finished": utc(), "packets": 24, "held_gap_events_checked": checked}
        save(RESULTS / "orientation_audit.json", receipt)
        print(receipt, flush=True)


if __name__ == "__main__":
    main()
