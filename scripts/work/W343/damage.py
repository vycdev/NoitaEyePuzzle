"""Exact erasure bounds for keeping two independently predicted preambles."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, groupby, product
import json
from pathlib import Path
from random import Random
from time import perf_counter

import homophones as homo
import replay
import run
import screen


SEED = 343226610
HOLDOUT_PAIRS = tuple(combinations(range(6, 9), 2))


def census(equations):
    total = defaultdict(Counter)
    train = defaultdict(Counter)
    forecasts = defaultdict(lambda: [Counter(), Counter()])
    for rank, letter, panel_role, is_preamble in equations:
        total[rank][letter] += 1
        if panel_role == 0:
            train[rank][letter] += 1
        elif is_preamble:
            forecasts[rank][panel_role - 1][letter] += 1
    return total, train, forecasts


def optimum(equations, minimum):
    total, train, forecasts = census(equations)
    training_loss = sum(sum(ch.values()) - max(ch.values()) for ch in train.values())
    baseline, options = 0, []
    for rank, letters in total.items():
        peak = max(letters.values())
        baseline += sum(letters.values()) - peak
        ranks = {
            (forecasts[rank][0][c], forecasts[rank][1][c], peak - n) if train[rank][c] else (0, 0, peak - n)
            for c, n in letters.items()
        }
        if any(first or second for first, second, _ in ranks):
            options.append(ranks)

    feasible = {(0, 0): 0}
    for alternatives in options:
        replacement = {}
        for (u, v), previous in feasible.items():
            for n_first, n_second, cost in alternatives:
                cell = (min(u + n_first, minimum), min(v + n_second, minimum))
                new = previous + cost
                if cell not in replacement or new < replacement[cell]:
                    replacement[cell] = new
        feasible = replacement
    selected = feasible.get((minimum, minimum))
    return training_loss, baseline, None if selected is None else baseline + selected


def bitset_replay(equations, threshold):
    """Build choices by sorting cells. A bit is an exact attainable loss."""
    grouped = sorted(equations)
    states = {(0, 0): 1}
    training_cost, baseline = 0, 0
    for _, rank in groupby(grouped, key=lambda x: x[0]):
        cells = list(rank)
        width = len(cells)
        choices = []
        train_largest = 0
        for _, name in groupby(cells, key=lambda x: x[1]):
            bindings = list(name)
            n_train = sum(x[2] == 0 for x in bindings)
            train_largest = max(train_largest, n_train)
            first = sum(x[2] == 1 and x[3] for x in bindings) if n_train else 0
            second = sum(x[2] == 2 and x[3] for x in bindings) if n_train else 0
            choices.append((first, second, width - len(bindings)))
        training_cost += sum(x[2] == 0 for x in cells) - train_largest
        baseline += min(spent for _, _, spent in choices)
        merged = defaultdict(int)
        for (u, v), reachable in states.items():
            for a, b, cost in choices:
                next_state = (min(threshold, u + a), min(threshold, v + b))
                merged[next_state] |= reachable << cost
        states = merged
    supported = states.get((threshold, threshold), 0)
    least = None if not supported else (supported & -supported).bit_length() - 1
    return training_cost, baseline, least


def brute(equations, floor):
    # A finite oracle for toy sheets, including the option to erase a whole rank.
    axes = {rank: {name for seen, name, _, _ in equations if seen == rank}
            for rank in set(e[0] for e in equations)}
    minima = [len(equations), len(equations), None]
    for named in product(*([None, *sorted(values)] for values in axes.values())):
        labels = dict(zip(axes, named))
        kept = [row for row in equations if row[1] == labels[row[0]]]
        training = {(rank, letter) for rank, letter, role, _ in kept if role == 0}
        training_erasures = sum(role == 0 for _, _, role, _ in equations) - sum(
            role == 0 for _, _, role, _ in kept
        )
        minima[0] = min(minima[0], training_erasures)
        drops = len(equations) - len(kept)
        minima[1] = min(minima[1], drops)
        scores = [sum(pre and r == target and (g, c) in training for g, c, r, pre in kept)
                  for target in (1, 2)]
        if min(scores) >= floor:
            minima[2] = drops if minima[2] is None else min(minima[2], drops)
    return tuple(minima)


def toy_controls():
    rng = Random(SEED)
    recorded = Counter()
    for k in range(192):
        mode = k // 64
        if mode == 0:
            rows = [(rng.randrange(4), rng.choice("ABC"), rng.randrange(3), rng.choice((True, False)))
                    for _ in range(rng.randrange(3, 10))]
        else:
            labels = rng.sample("ABCDEFG", 3)
            a, b, c = labels
            g, h = rng.sample(range(20), 2)
            if mode == 1:
                rows = [(g, a, 0, False), (g, b, 0, False)]
                rows += [(g, a, 1, True)] * 2 + [(g, b, 2, True)] * 2
            else:
                rows = [(g, a, 0, False)] + [(g, b, 0, False)] * rng.randrange(4, 8)
                rows += [(g, a, 1, True)] * 2 + [(h, c, 0, False)] + [(h, c, 2, True)] * 2
        rng.shuffle(rows)
        expected = brute(rows, 2)
        assert expected == optimum(rows, 2) == bitset_replay(rows, 2)
        if mode == 1:
            assert expected[-1] is None
        if mode == 2:
            assert expected[-1] is not None and expected[-1] > expected[1]
        recorded[(mode, "obstructed" if expected[-1] is None else
                  "extra-loss" if expected[-1] > expected[1] else "baseline")] += 1
    return [{"case_family": family, "result": state, "cases": n}
            for (family, state), n in sorted(recorded.items())]


def eye_trials(packet, physical):
    menu = homo.catalog(packet)
    assert menu == homo.catalog(physical)
    direct, alternate = {}, {}
    compact = screen.normalize(screen.LITERALS)
    for name, cells in menu.items():
        direct[name] = homo.bindings(packet, cells, compact)
        alternate[name] = homo.bindings(physical, cells, tuple("".join(s.split()) for s in screen.LITERALS))
    rows = []
    alphabet = tuple(range(screen.SIZE))
    width = max(map(len, packet)) - 1
    for a in range(screen.SIZE):
        rotations = replay.rotation_views(alphabet, width, a)
        for name, placements in direct.items():
            for held in HOLDOUT_PAIRS:
                panels = tuple(range(6)) + held
                if any(index not in placements for index in panels):
                    continue
                roles = {index: 0 if index < 6 else held.index(index) + 1 for index in panels}
                raw_equations = [
                    ((g - a * t) % screen.SIZE, c, roles[n], pre)
                    for n in panels for t, g, c, pre in placements[n]
                ]
                via_rotation = [
                    (rotations[t].index(g), c, roles[n], pre)
                    for n in panels for t, g, c, pre in alternate[name][n]
                ]
                assert raw_equations == via_rotation
                train, all_valid, predicted = optimum(raw_equations, 6)
                assert (train, all_valid, predicted) == bitset_replay(via_rotation, 6)
                rows.append(dict(
                    geometry=name, advance=a, heldouts=tuple(screen.SHORT_NAMES[n] for n in held),
                    training_min_erasures=train, joint_min_erasures=all_valid,
                    min_with_six_each=predicted,
                ))
    return rows


def summary(rows):
    by_geometry = {}
    for geometry in sorted({r["geometry"] for r in rows}):
        matched = [r for r in rows if r["geometry"] == geometry]
        feasible = [r["min_with_six_each"] for r in matched if r["min_with_six_each"] is not None]
        by_geometry[geometry] = {
            "trials": len(matched),
            "min_training_erasures": min(r["training_min_erasures"] for r in matched),
            "min_joint_erasures": min(r["joint_min_erasures"] for r in matched),
            "min_with_six_each": min(feasible, default=None),
            "support_impossible": len(matched) - len(feasible),
            "within_total_eight": sum(depth <= 8 for depth in feasible),
        }
    return by_geometry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 5 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 5 outcome", 1)[0]
    packet = screen.load_csv()
    physical, _, _ = replay.load_physical()
    assert packet == physical
    checks = toy_controls()
    observed = eye_trials(packet, physical)
    result = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "seed": SEED, "controls": checks, "summary": summary(observed), "trials": observed,
    }
    run.write_receipt("damage.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "trials"}))


if __name__ == "__main__":
    main()
