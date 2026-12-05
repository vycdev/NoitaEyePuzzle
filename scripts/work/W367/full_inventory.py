"""Full-inventory positive control with clustered visits and matched shuffles."""

from argparse import ArgumentParser
from collections import Counter
from itertools import pairwise, repeat
from math import fsum, isclose
from random import Random
from statistics import median
import subprocess

import numpy as np

from projected_order import STRATA, exposure_tallies, grade_arm, prediction
from projected_replay import body_data, independent_predictions, verify_exposure_sum
from replay import deck_emit, group_edges, literal_key, slip_replay
from study import ALPHABET, BULK, FRAME, LEFT, LENGTHS, MODES, N, PAIRS, RESULTS, RIGHT
from study import SCALE, TICKET_CAP, WIDTHS, distribution, encode, forecast_features, key_for, load
from study import native, pool_id, save, sha, swap_at_boundaries, total_cpu, utc
from conditional import shuffled_body


ARMS = ("slipped", "unclustered", "multiset")
FILES = (RESULTS / "full_calibration.json", BULK / "full_train.json", BULK / "full_held.json")


def packet(index, base, independent=False):
    seed = base + 16 * index
    pools, phases = (literal_key if independent else key_for)(WIDTHS, seed)
    draw, cluster_swaps, uniform_swaps, uniform_rng, glyph_rng = map(Random, (seed + 1, seed + 2, seed + 2, seed + 3, seed + 4))
    bodies = {k: [] for k in ARMS}
    changes = []
    for length in LENGTHS:
        extra, quads = length - N, (length - N) % 3
        triples = (extra - 4 * quads) // 3
        extras = set(draw.sample(range(25), triples)) | set(draw.sample(range(25, 27), quads))
        order = draw.sample(range(27), 27)
        if independent:
            phrase = "".join(ALPHABET[i] * (len(pools[i]) * (1 + (i in extras))) for i in order)
            mixed = sorted(phrase)
            uniform_rng.shuffle(mixed)
            explicit = deck_emit(phrase, pools, phases)
            shuffled_source = deck_emit("".join(mixed), pools, phases)
            a, changes_a = slip_replay(phrase, explicit, ALPHABET, WIDTHS, cluster_swaps)
            b, changes_b = slip_replay("".join(mixed), shuffled_source, ALPHABET, WIDTHS, uniform_swaps)
            for attempt in range(1, 10001):
                c = sorted(a)
                glyph_rng.shuffle(c)
                if sum(x == y for x, y in pairwise(c)) == 0:
                    break
            else:
                raise TimeoutError("independent full-inventory null shuffle")
        else:
            count = [w * (1 + (i in extras)) for i, w in enumerate(WIDTHS)]
            prime = [c for i in order for c in repeat(ALPHABET[i], count[i])]
            # The shuffle input has canonical character order, including space.
            mixed = sorted(prime)
            uniform_rng.shuffle(mixed)
            a, changes_a = swap_at_boundaries(prime, encode(prime, pools, phases, ALPHABET, "visit"),
                                              WIDTHS, ALPHABET, cluster_swaps)
            b, changes_b = swap_at_boundaries(mixed, encode(mixed, pools, phases, ALPHABET, "visit"),
                                              WIDTHS, ALPHABET, uniform_swaps)
            c, attempt = shuffled_body(a, glyph_rng)
        assert changes_a == changes_b and Counter(a) == Counter(b) == Counter(c)
        for arm, body in zip(ARMS, (a, b, c), strict=True):
            assert len(body) == length and len(set(body)) == N and all(x != y for x, y in pairwise(body))
            bodies[arm].append(body)
        changes.append({"extra_cycles": sorted(extras), "slips": changes_a, "shuffle_attempts": attempt})
    train = {"index": index, "marker": FRAME, "seed": seed + 5, "bodies": {k: v[:5] for k, v in bodies.items()}}
    held = {"index": index, "marker": FRAME, "bodies": {k: v[5:] for k, v in bodies.items()},
            "pools": pools, "phases": phases, "metadata": changes}
    return train, held


def physical_calibration(independent=False):
    for i in range(64):
        train, held = packet(i, 36740000, independent)
        roster = held["pools"]
        if independent:
            by_edge = {e: len(p) for p in roster for e in group_edges([p])}
            widths = np.array([by_edge.get(p, 0) for p in PAIRS])
        else:
            ids = pool_id(roster)
            widths = np.where(ids[LEFT] == ids[RIGHT], np.asarray(WIDTHS)[ids[LEFT]], 0)
        for b in train["bodies"]["slipped"] + held["bodies"]["slipped"]:
            yield b, widths


def calibrate():
    freq = np.zeros((2, 91), dtype=np.int64)
    order = np.zeros((2, 91, 2), dtype=np.int64)
    rows = list(physical_calibration())
    for body, widths in rows:
        bins, kinds, _ = forecast_features(body)
        for cls in (0, 1):
            marked = (widths > 0) == bool(cls)
            freq[cls] += np.bincount(bins[marked], minlength=91)
            np.add.at(order[cls], bins[marked], kinds[marked])
    return {"counts": {"marginal": freq.tolist(), "order": order.tolist()}, "residual": exposure_tallies(rows)}


def fit(train, bank, multipliers):
    start = total_cpu()
    weights = {}
    for arm, bodies in train["bodies"].items():
        observed = [prediction(b, bank, multipliers) for b in bodies]
        order = sum(r[0] for r in observed)
        timing = order + sum(r[1] for r in observed)
        weights[arm] = [np.rint(SCALE * vals).astype(np.int64) for vals in (order, timing)]
    shared = max(TICKET_CAP - total_cpu() + start, 0) / (len(ARMS) * len(MODES))
    picked = {k: {} for k in ARMS}
    for arm, pair in weights.items():
        for mode, score in zip(MODES, pair, strict=True):
            budget = min(shared, TICKET_CAP - total_cpu() + start)
            if budget > 0:
                try:
                    picked[arm][mode] = native(score, train["seed"], budget)
                except subprocess.TimeoutExpired:
                    picked[arm][mode] = {"status": "capped", "cause": "owned child watchdog"}
    elapsed = total_cpu() - start
    complete = elapsed < TICKET_CAP and all(picked[a].get(m, {}).get("status") == "complete" for a in ARMS for m in MODES)
    return {"index": train["index"], "status": "complete" if complete else "capped",
            "picks": picked, "cpu_seconds": elapsed, "per_fit_cap": shared}


def grade(picks, held, bank, multipliers):
    rows = []
    for fit, blind in zip(picks, held, strict=True):
        assert fit["index"] == blind["index"]
        scores = {a: grade_arm(blind["bodies"][a], [blind["pools"]] * 4, fit["picks"][a], bank, multipliers)
                  for a in ARMS} if fit["status"] == "complete" else {}
        rows.append({"index": fit["index"], "status": fit["status"], "arms": scores})
    return rows


def summarize(rows):
    out = {}
    for arm in ARMS:
        data = [r["arms"][arm]["models"] for r in rows if r["status"] == "complete"]
        if not data:
            out[arm] = {"n": 0}
            continue
        f1 = {m: median(r[m]["f1"] for r in data) for m in data[0]}
        wins = [r for r in data if r["timing"]["loss"] < r["order"]["loss"]]
        out[arm] = {"n": len(data), "median_f1": f1, "f1_gain": f1["timing"] - f1["order"],
                    "held_loss_wins": len(wins),
                    "median_prediction_loss": {m: median(r[m]["loss"] for r in data) for m in data[0]},
                    "flags": sum(r["timing"]["tp"] - r["order"]["tp"] >= 35 for r in wins)}
    positive = out["slipped"]
    passed = (all(a["n"] == 24 for a in out.values()) and positive["f1_gain"] >= .10
              and positive["held_loss_wins"] >= 18 and all(out[k]["flags"] <= 2 for k in ARMS[1:]))
    return {"arms": out, "positive_control_passed": passed}


def audit_bank(cal, seen):
    counts = {k: np.zeros_like(v) for k, v in cal["counts"].items()}
    hits = np.zeros_like(cal["residual"]["hits"], dtype=np.int64)
    exposures = np.zeros_like(hits, dtype=np.float64)
    terms = np.zeros(exposures.shape[:2], dtype=np.int64)
    completed = 0
    for tape, widths in physical_calibration(independent=True):
        hist, bins, kinds, invoked, q = body_data(tape, seen)
        full_q = np.zeros_like(hist, dtype=np.float64)
        full_q[invoked] = q * kinds[invoked, 1, None]
        for i, width in enumerate(STRATA):
            for b in np.unique(bins[widths == width]):
                marked = (bins == b) & (widths == width)
                counts["marginal"][int(width > 0), b] += marked.sum()
                counts["order"][int(width > 0), b] += kinds[marked].sum(axis=0)
                exposures[i, b] += full_q[marked].sum(axis=0)
                hits[i, b] += hist[marked].sum(axis=0)
                terms[i, b] += int((marked & (kinds[:, 1] > 0)).sum())
        completed += 1
    assert completed == cal["residual"]["bodies"]
    assert {k: v.tolist() for k, v in counts.items()} == cal["counts"]
    assert hits.tolist() == cal["residual"]["hits"]
    error = verify_exposure_sum(exposures, cal["residual"]["exposures"], terms)
    return (*(distribution(counts[k]) for k in ("marginal", "order")), None, None), (hits + 1) / (exposures + 1), error


def audit(train, held, picks, rows, cal):
    result = Counter()
    seen = set()
    bank, multipliers, exposure_error = audit_bank(cal, seen)
    for first, tail, selected, report in zip(train, held, picks, rows, strict=True):
        assert first["index"] == tail["index"] == selected["index"] == report["index"]
        assert (first, tail) == packet(first["index"], 36750000, independent=True)
        result["swapped_boundaries"] += sum(r["slips"] for r in tail["metadata"])
        result["verified_full_inventory_bodies"] += len(ARMS) * len(LENGTHS)
        if report["status"] != "complete":
            continue
        truth = group_edges(tail["pools"])
        for arm in ARMS:
            choices = {"oracle": truth, "all_different": set()}
            spent = [independent_predictions(b, bank, multipliers, seen) for b in first["bodies"][arm]]
            order = sum(row[0] for row in spent)
            timing = order + sum(row[1] - row[2] for row in spent)
            for mode, score in zip(MODES, (order, timing), strict=True):
                picked = selected["picks"][arm][mode]
                roster = picked["groups"]
                assert sorted(map(len, roster)) == list(WIDTHS)
                assert sorted(g for b in roster for g in b) == list(range(N))
                choices[mode] = group_edges(roster)
                assert sum(round(float(w) * SCALE) for p, w in zip(PAIRS, score, strict=True) if p in choices[mode]) == picked["score"]
                result["rosters"] += 1
            reserved = [independent_predictions(b, bank, multipliers, seen) for b in tail["bodies"][arm]]
            events = sum(row[-1] for row in reserved)
            assert events == report["arms"][arm]["events"]
            result["held_gaps"] += events
            for model, chosen in choices.items():
                expected = report["arms"][arm]["models"][model]
                assert expected["tp"] == 4 * len(chosen & truth)
                assert expected["f1"] == len(chosen & truth) / 87
                tally = fsum(equal[i] if p in chosen else different[i] for _, different, equal, _ in reserved
                             for i, p in enumerate(PAIRS))
                assert isclose(expected["loss"], tally / events, rel_tol=1e-12)
    return {**result, "exact_conditioned_rows_checked": len(seen), "expected_gap_sum_rounding": exposure_error}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "select", "grade", "audit"))
    phase = parser.parse_args().phase
    start, cpu = utc(), total_cpu()
    receipt = RESULTS / "full_draw.json"
    if phase == "prepare":
        train, held = zip(*(packet(i, 36750000) for i in range(24)), strict=True)
        for path, data in zip(FILES, (calibrate(), train, held), strict=True):
            save(path, data)
        out = {"commitments": {p.name: sha(p) for p in FILES}}
        path = receipt
    else:
        hashes = load(receipt)["commitments"]
        assert hashes[FILES[0].name] == sha(FILES[0])
        cal = load(FILES[0])
        freq, order = (distribution(cal["counts"][k]) for k in ("marginal", "order"))
        params = ({"marginal": np.log(freq[1] / freq[0]), "order": np.log(order[1] / order[0])},
                  (np.array(cal["residual"]["hits"]) + 1) / (np.array(cal["residual"]["exposures"]) + 1))
        selection, grades = (RESULTS / out for out in ("full_selection.json", "full_grade.json"))
        if phase == "select":
            assert hashes[FILES[1].name] == sha(FILES[1])
            path = selection
            out = {"train_sha256": hashes[FILES[1].name], "picks": [fit(t, *params) for t in load(FILES[1])]}
        else:
            assert hashes[FILES[2].name] == sha(FILES[2])
            fit_doc = load(selection)
            assert fit_doc["train_sha256"] == hashes[FILES[1].name]
            if phase == "grade":
                rows = grade(fit_doc["picks"], load(FILES[2]), *params)
                out = {"selection_sha256": sha(selection), "rows": rows, "summary": summarize(rows)}
                path = grades
            else:
                assert hashes[FILES[1].name] == sha(FILES[1])
                scored = load(grades)
                assert scored["selection_sha256"] == sha(selection)
                out = audit(load(FILES[1]), load(FILES[2]), fit_doc["picks"], scored["rows"], cal)
                path = RESULTS / "full_audit.json"
    save(path, {"utc_started": start, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **out})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
