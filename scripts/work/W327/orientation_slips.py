"""Check whether directed gap timing adds to the visible projected-successor rule."""

from argparse import ArgumentParser
from itertools import permutations, repeat
from math import fsum
from random import Random
from statistics import median
from time import process_time

import numpy as np

from audit import deck_emit, literal_key
from bench import ALPHABET, BULK, LENGTHS, RESULTS, encode, key_for, load, save, sha, utc
from conditional import swap_at_boundaries
from conditional_audit import check_prefix, slip_replay
from orientation import canonical, cost, encode_rank, events, laws

BASE = 32760000
ARMS = ("slipped", "clean", "panel", "clock")
MODES = ("order", "timing", "tie_break", "support")


def create(i, widths, replay=False):
    base = BASE + 8 * i
    source, rename, swaps = map(Random, (base, base + 2, base + 3))
    pools, phases = (literal_key if replay else key_for)(widths, base + 1)
    alphabet = [c for c, k in zip(ALPHABET, widths) for _ in repeat(None, k)]
    branches = {k: [] for k in ARMS}
    true = {k: [] for k in ARMS}
    changes = []
    order = sorted(range(len(pools)), key=lambda j: sorted(pools[j]))
    for length in LENGTHS:
        plain = "".join(alphabet[source.randrange(83)] for _ in range(length))
        if replay:
            clean = deck_emit(plain, pools, phases)
            clock = deck_emit(plain, pools, phases, clock=True)
            slipped, n = slip_replay(plain, clean, ALPHABET, widths, swaps)
            check_prefix(slipped, pools, plain, ALPHABET, 2)
        else:
            clean = encode(plain, pools, phases, ALPHABET, "visit")
            clock = encode(plain, pools, phases, ALPHABET, "clock")
            slipped, n = swap_at_boundaries(plain, clean, widths, ALPHABET, swaps)
        altered = [rename.sample(block, len(block)) for block in pools]
        table = {a: b for first, last in zip(pools, altered) for a, b in zip(first, last)}
        renamed = [table[x] for x in slipped]
        for arm, body in zip(ARMS, (slipped, clean, renamed, clock), strict=True):
            branches[arm].append(body)
            true[arm].append([canonical((altered if arm == "panel" else pools)[j]) for j in order])
        changes.append(n)
    train = {"index": i, "roster": [sorted(pools[k]) for k in order],
             "bodies": {k: v[:5] for k, v in branches.items()}}
    held = {"index": i, "bodies": {k: v[5:] for k, v in branches.items()},
            "order": {k: v[5:] for k, v in true.items()}, "swaps": changes}
    return train, held


def smoothed(replay=False):
    table = laws(replay)
    for record in table.values():
        record["conditional"] = (15 * record["conditional"] + record["neutral"]) / 16
    return table


def orientations(block, projections, distributions, model):
    options = []
    for order in permutations(block[1:]):
        order = [block[0], *order]
        rank = encode_rank(order)
        width = len(order)
        wrong = sum((rank[b] - rank[a]) % width != 1
                    for row in projections for a, b in zip(row, row[1:]))
        impossible = sum(g < (rank[b] - rank[a]) % width
                         for row in distributions for _, a, b, g in row)
        nll = round(fsum(cost(row, length, order, model)
                         for row, length in zip(distributions, LENGTHS[:5], strict=True)) * 10**10)
        options.append((wrong, nll, impossible, order))
    return {
        "order": min(options, key=lambda x: (x[0], x[3]))[3],
        "timing": min(options, key=lambda x: (x[1], x[3]))[3],
        "tie_break": min(options, key=lambda x: (x[0], x[1], x[3]))[3],
        "support": min(options, key=lambda x: (x[2], x[3]))[3],
    }


def fit(case, model, replay=False):
    began = process_time()
    roster = case["roster"]
    output = {}
    for arm, bodies in case["bodies"].items():
        histogram = [events(body, roster, replay) for body in bodies]
        decisions = []
        active = []
        for j, block in enumerate(roster):
            allowed = set(block)
            projections = [[g for g in body if g in allowed] for body in bodies]
            distributions = [row[j] for row in histogram]
            decisions.append(orientations(block, projections, distributions, model))
            active.append(sum(len(set(row)) >= 2 for row in projections) >= 2)
        output[arm] = {"decisions": decisions, "eligible": active}
        if process_time() - began > 45:
            return {"index": case["index"], "status": "capped", "arms": output}
    return {"index": case["index"], "status": "complete", "arms": output,
            "cpu_seconds": process_time() - began}


def grade(train, fitted, held, model, replay=False):
    assert train["index"] == fitted["index"] == held["index"]
    row = {"index": train["index"], "status": fitted["status"]}
    if fitted["status"] != "complete":
        return row
    row["arms"] = {}
    for arm, method in fitted["arms"].items():
        roster = train["roster"]
        accuracy = {k: 0 for k in MODES}
        loss = {k: [] for k in (*MODES, "oracle")}
        samples = 0
        for b, true in zip(held["bodies"][arm], held["order"][arm], strict=True):
            blocks = events(b, roster, replay)
            for predicted, counts, planted, ok in zip(method["decisions"], blocks, true, method["eligible"], strict=True):
                samples += len(counts)
                loss["oracle"].append(cost(counts, len(b), planted, model))
                for k, order in predicted.items():
                    accuracy[k] += int(order == planted and ok)
                    loss[k].append(cost(counts, len(b), order, model))
        groups = sum(method["eligible"])
        row["arms"][arm] = {"accuracy": {k: v / (groups * 4) for k, v in accuracy.items()},
                            "loss": {k: fsum(v) / samples for k, v in loss.items()},
                            "gaps": samples, "eligible": groups}
    return row


def decision(records):
    outcomes = {}
    for arm in ARMS:
        data = [r["arms"][arm] for r in records if r["status"] == "complete"]
        if not data:
            outcomes[arm] = {"n": 0}
            continue
        acc = {k: median([r["accuracy"][k] for r in data]) for k in MODES}
        delta = [r["accuracy"]["tie_break"] - r["accuracy"]["order"] for r in data]
        better = [r["loss"]["tie_break"] < r["loss"]["order"] for r in data]
        outcomes[arm] = {"n": len(data), "medians": acc, "tie_break_gain": acc["tie_break"] - acc["order"],
                         "held_loss_wins": sum(better), "combined": sum(d >= .10 and w for d, w in zip(delta, better))}
    slip = outcomes["slipped"]
    return {"outcomes": outcomes, "qualified": (all(r["n"] == 24 for r in outcomes.values())
             and slip["tie_break_gain"] >= .10 and slip["held_loss_wins"] >= 18
             and max(outcomes[k]["combined"] for k in ("panel", "clock")) <= 2)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("draw", "fit", "grade", "audit"))
    args = parser.parse_args()
    start = utc()
    widths = load(RESULTS / "calibration.json")["widths"]
    training_file = BULK / "orientation_slips_train.json"
    held_file = BULK / "orientation_slips_held.json"
    select_file = RESULTS / "orientation_slips_fit.json"
    draw_file = RESULTS / "orientation_slips_draw.json"
    grade_file = RESULTS / "orientation_slips_grade.json"
    if args.phase == "draw":
        first, held = zip(*(create(i, widths) for i in range(24)))
        save(training_file, first)
        save(held_file, held)
        save(draw_file, {"utc_started": start, "train_sha256": sha(training_file), "held_sha256": sha(held_file)})
    elif args.phase == "fit":
        assert load(draw_file)["train_sha256"] == sha(training_file)
        model = smoothed()
        fitted = [fit(tr, model) for tr in load(training_file)]
        save(select_file, {"utc_started": start, "train_sha256": sha(training_file), "selected": fitted})
    elif args.phase == "grade":
        assert load(draw_file)["held_sha256"] == sha(held_file)
        picked = load(select_file)
        assert picked["train_sha256"] == sha(training_file)
        model = smoothed()
        observed = [
            grade(t, f, h, model) for t, f, h in zip(load(training_file), picked["selected"], load(held_file), strict=True)
        ]
        summary = decision(observed)
        save(grade_file, {"utc_started": start, "selection_sha256": sha(select_file),
                          "rows": observed, "summary": summary})
        print(summary, flush=True)
    else:
        model = smoothed(True)
        baseline = smoothed()
        assert all(np.allclose(value[k], baseline[key][k], atol=1e-12)
                   for key, value in model.items() for k in value)
        selected = load(select_file)["selected"]
        graded = load(grade_file)
        pairs = zip(load(training_file), selected, load(held_file), graded["rows"], strict=True)
        total = swaps = 0
        for i, (tr, chosen, ho, expected) in enumerate(pairs):
            whole = create(i, widths, replay=True)
            assert whole == (tr, ho)
            pick = fit(tr, model, replay=True)
            assert pick["status"] == chosen["status"] and pick["arms"] == chosen["arms"]
            estimate = grade(tr, pick, ho, model, replay=True)
            for arm, compare in estimate["arms"].items():
                actual = expected["arms"][arm]
                assert all(compare[k] == actual[k] for k in ("accuracy", "eligible", "gaps"))
                assert all(abs(compare["loss"][k] - v) < 1e-12 for k, v in actual["loss"].items())
                total += actual["gaps"]
            swaps += sum(ho["swaps"])
        assert decision(graded["rows"]) == graded["summary"]
        receipt = {"utc_started": start, "utc_finished": utc(), "held_gaps_checked": total,
                   "boundary_swaps_checked": swaps, "packets": 24}
        save(RESULTS / "orientation_slips_audit.json", receipt)
        print(receipt, flush=True)


if __name__ == "__main__":
    main()
