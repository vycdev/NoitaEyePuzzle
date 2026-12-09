"""W441 unrestricted 30-cell interior and forecast-opportunity follow-up."""

import json
import random
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

import plants
import replay
import run
import screen


def starts(row):
    return range(24, len(row) - 29)


def index(body, mask):
    groups = defaultdict(list)
    for panel, glyphs in enumerate(body):
        for start in starts(glyphs):
            block = glyphs[start:start + 30]
            early = set(block[:20])
            forecasts = sum(g in early for g in block[20:])
            clear = mask[panel].isdisjoint(range(start + 20, start + 30))
            groups[screen.signature(block)].append((panel, start, forecasts, clear))
    return groups


def same_class_legs(groups):
    full, masked, opportunities = set(), set(), {}
    for entries in groups.values():
        for (r, s, predictions, left), (p, t, other_predictions, right) in permutations(entries, 2):
            if r < 6 and r != p:
                assert predictions == other_predictions
                leg = (r, s, p, t)
                opportunities[leg] = predictions
                full.add(leg)
                if left and right:
                    masked.add(leg)
    return full, masked, opportunities


def alternative(body, mask, exhaustive):
    partitions, grouped, forecasts, clear = {}, defaultdict(list), {}, set()
    for p, row in enumerate(body):
        for s in range(24, len(row) - 30 + 1):
            point = p, s
            profile = replay.bits_by_label(row[s:s + 30])
            partitions[point] = profile
            grouped[profile].append(point)
            early = (1 << 20) - 1
            forecasts[point] = sum(bin(group >> 20).count("1") for group in profile if group & early)
            if not any(s + 20 <= i < s + 30 for i in mask[p]):
                clear.add(point)
    legs, masked, predictions, menu = set(), set(), {}, 0
    for reference, profile in partitions.items():
        if reference[0] >= 6:
            continue
        choices = partitions if exhaustive else grouped[profile]
        for target in choices:
            if target[0] == reference[0]:
                continue
            menu += 1
            if partitions[target] == profile:
                leg = (*reference, *target)
                legs.add(leg)
                predictions[leg] = forecasts[reference]
                if reference in clear and target in clear:
                    masked.add(leg)
    return legs, masked, predictions, menu


def summarize(body, legs, forecasts, minimum):
    anchors = {(panel, s): set() for panel in range(6) for s in starts(body[panel])}
    for r, s, p, t in legs:
        if forecasts[r, s, p, t] >= minimum:
            anchors[r, s].add(p)
    coverage = Counter()
    selected = set()
    for anchor, panels in anchors.items():
        dev = sum(p < 6 for p in panels) + 1
        transfer = sum(p >= 6 for p in panels)
        coverage[dev, transfer] += 1
        if dev >= 4 and transfer >= 2:
            selected.add(anchor)
    return {"score": len(selected), "max_panels": max(sum(k) for k in coverage),
            "coverage": [[*k, n] for k, n in sorted(coverage.items())],
            "exact_legs": sum(forecasts[leg] >= minimum for leg in legs)}, selected


def evaluate(body, mask=run.EMPTY_MASK, exhaustive=False):
    groups = index(body, mask)
    full, masked, predictions = same_class_legs(groups)
    independent = alternative(body, mask, exhaustive)
    assert (full, masked, predictions) == independent[:3]
    views, selections = {}, {}
    for name, legs in (("unmasked", full), ("masked", masked), ("finite", full), ("finite_masked", masked)):
        minimum = 0 if name.startswith("finite") else 5
        views[name], selections[name] = summarize(body, legs, predictions, minimum)
    for leg in full:
        proof = replay.chart_witness(body, leg, minimum=0)
        assert len(proof["forecasts"]) == predictions[leg]
    return views, selections, groups, full, masked, predictions, independent[-1]


def tails(rng, middle, k):
    known = rng.sample(sorted(set(middle) - {middle[-1]}), k)
    new = iter(rng.sample(sorted(set(plants.LABELS) - set(middle)), 10 - k))
    positions = set(rng.sample(range(10), k))
    mask = [None if pos in positions else next(new) for pos in range(10)]
    result = []
    for shift in range(3):
        rotor = iter(known[shift:] + known[:shift])
        result.append([next(rotor) if g is None else g for g in mask])
    return result


def make_case(case):
    rng = random.Random(f"W441|all-starts|{case}")
    may_copy = sorted(rng.sample(range(6), 4) + rng.sample(range(6, 9), 2))
    ref = rng.choice(may_copy[:4])
    positions = [rng.choice(starts(range(n))) for n in screen.LENGTHS]
    far = rng.choice([p for p in may_copy if p != ref])
    positions[far] = rng.choice([s for s in starts(range(screen.LENGTHS[far])) if abs(s - positions[ref]) > 3])
    middle = plants.draw_training(rng)
    k = 7 if not case % 2 else 3
    options = tails(rng, middle, k)
    controls = defaultdict(list)
    charts = []
    for p, (n, start) in enumerate(zip(screen.LENGTHS, positions)):
        shared = p in may_copy
        training = middle if shared else plants.draw_training(rng)
        continuation = [options[0], options[may_copy.index(p) % 3]] if shared else [tails(rng, training, k)[0]] * 2
        opening = [0, *plants.random_row(rng, start - 2, (0,))]
        opening += plants.random_row(rng, 1, (opening[-1], training[0]))
        ending = plants.random_row(rng, n - start - 30, {row[-1] for row in continuation})
        chart = [66, *rng.sample([g for g in plants.LABELS if g != 66], 82)]
        charts.append(chart)
        for arm, tail in enumerate(continuation):
            plain = opening + training + tail + ending
            frame = plants.pack([82, *(chart[g] for g in plain)])
            physical = replay.physical_triangles(frame)
            decoded = bytes(record[-1] for record in physical)
            assert decoded[0] == 82 and len(plain) == n and plants.no_double(plain)
            assert [chart.index(g) for g in decoded[1:]] == plain
            assert tuple(chart.index(g) for g in decoded[start + 1:start + 31]) == tuple(training + tail)
            controls[arm].append(decoded[1:])
    for left, right in zip(controls[0], controls[1]):
        assert sorted(left) == sorted(right)
    true = {(ref, positions[ref], p, positions[p]) for p in may_copy if p != ref}
    for leg in true:
        r, _, p, _ = leg
        proof = replay.chart_witness(controls[0], leg, minimum=0)
        assert proof["training_chart"] == sorted((charts[r][g], charts[p][g]) for g in set(middle))
        assert len(proof["forecasts"]) == k
    return controls, true, (ref, positions[ref]), positions, k


def qualify():
    rows = []
    for case in range(24):
        arms, planted, anchor, positions, k = make_case(case)
        hits, selected, _, exact, _, _, _ = evaluate(arms[0])
        crossed = evaluate(arms[1])[0]
        assert anchor not in selected["unmasked"] or k == 7
        rows.append({"case": case, "starts": positions, "anchor": anchor, "forecast_count": k,
                     "true_legs": sorted(planted), "true_finite": anchor in selected["finite"] and planted <= exact,
                     "true_min5": k == 7 and anchor in selected["unmasked"] and planted <= exact,
                     "positive_scores": {key: view["score"] for key, view in hits.items()},
                     "crossed_scores": {key: view["score"] for key, view in crossed.items()},
                     "sha256": [run.packet_digest(rows) for rows in arms.values()]})
    dense = sum(row["true_min5"] for row in rows if row["forecast_count"] == 7)
    sparse = sum(row["true_finite"] for row in rows if row["forecast_count"] == 3)
    crossed = sum(any(row["crossed_scores"].values()) for row in rows)
    return {"dense_true_min5": dense, "sparse_true_finite": sparse, "crossed_calls": crossed,
            "cases": rows, "qualified": dense >= 10 and sparse >= 10 and crossed <= 2}


def null_draw(body, mask, arm, case, euler):
    if arm != "atlas-fixed":
        return run.null_packet(body, arm, case, euler)[0]
    rng = random.Random(f"W441|atlas-fixed|{case}")
    result = []
    for row, protected in zip(body, mask):
        move = tuple(p for p in range(run.PREFIX, len(row)) if p not in protected)
        shuffled, _ = run.restricted_shuffle(row, rng, pools=(move,))
        assert all(shuffled[i] == row[i] for i in {*range(run.PREFIX), *protected})
        assert sorted(shuffled) == sorted(row) and plants.no_double(shuffled)
        result.append(shuffled)
    return tuple(result)


def main():
    start = run.tick()
    qualification = qualify()
    if not qualification["qualified"]:
        run.save("all_starts_qualification.json", {**qualification, "runtime": run.elapsed(start)})
        raise RuntimeError("all-starts controls did not qualify; Eye evaluation withheld")
    body, physical = run.read_eyes()
    mask, _ = run.read_atlas(body)
    seen, _, groups, exact, masked, predicted, menu = evaluate(body, mask, exhaustive=True)
    published = json.loads((run.RESULTS / "null_draws.json").read_bytes())
    sampler = [run.EulerSampler(row[run.PREFIX - 1:]) for row in body]
    controls = {}
    for arm in ("histogram", "euler", "atlas-fixed"):
        arm_start = run.tick()
        scores, coverage, hashes, distances = defaultdict(list), defaultdict(Counter), [], []
        for case in range(run.REPLICATES):
            trial = null_draw(body, mask, arm, case, sampler)
            sha256 = run.packet_digest(trial)
            if arm in published:
                assert sha256 == published[arm][case]["sha256"]
            hashes.append(sha256)
            distances.append(sum(x != y for a, b in zip(body, trial) for x, y in zip(a, b)))
            views = evaluate(trial, mask)[0]
            for key, view in views.items():
                scores[key].append(view["score"])
                coverage[key][view["max_panels"]] += 1
        controls[arm] = {"scores": scores, "max_panels_histogram": {k: sorted(c.items()) for k, c in coverage.items()},
                         "tails": {k: run.tail(seen[k]["score"], scores[k]) for k in ("unmasked", "masked")},
                         "unique_packets": len(set(hashes)), "packets_sha256": run.digest(run.canonical_json(hashes)),
                         "changed_cells": sorted(distances), "runtime": run.elapsed(arm_start)}
        print(arm, controls[arm]["tails"], controls[arm]["max_panels_histogram"], flush=True)
    rows = []
    for leg in sorted(exact):
        r, s, p, t = leg
        rows.append({"leg": leg, "forecast_count": predicted[leg], "atlas_clear": leg in masked,
                     "in_primary_menu": 28 <= s <= 65 and abs(s - t) <= 3,
                     "physical_starts": [physical[r][s][2], physical[p][t][2]]})
    copied = [entries for entries in groups.values() if len({r for r, *_ in entries}) > 1]
    signal = {k: bool(seen[k]["score"]) and all(arm["tails"][k]["p"] <= .05 for arm in controls.values())
              for k in ("unmasked", "masked")}
    protocol = run.REPORT.read_bytes().split(b"\n### Follow-up A", 1)[1].split(b"\n### Follow-up", 1)[0].split(b"\n## ", 1)[0]
    run.save("all_starts.json", {"primary_commitments": run.commitments(), "runtime": run.elapsed(start),
                               "source_sha256": run.digest(Path(__file__).read_bytes()),
                               "protocol_sha256": run.digest(protocol.rstrip()), "qualification": qualification,
                               "window_count": sum(map(len, groups.values())), "directed_leg_menu": menu,
                               "eye": seen, "eye_cross_panel_classes": copied, "eye_exact_legs": rows,
                               "controls": controls, "signal": signal})
    print({"eye": seen, "signal": signal, "menu": menu, "classes": len(copied)}, flush=True)


if __name__ == "__main__":
    main()
