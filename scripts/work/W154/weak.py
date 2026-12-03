"""Test composite evidence on fresh copy tracts with only one exact alias."""

import argparse
import json
import random
import signal
from collections import Counter, defaultdict
from functools import lru_cache
from math import fsum, log, log1p
from pathlib import Path
from time import perf_counter

import aliases
import coverage as extended
import register as run
from phase import encode, phase_protocol, physical_wires, shifted_weave
from probability import event_key, exact_probability, validation
from scripts.work.W154.replay import describe, replay_scores, within


TITLE = "### Follow-up 4 — Try partial coordinate overlap when only one exact alias is available"
MENU = extended.MENU
MODES = ("composite", "exact_two", "exact_one")
TRAIN = range(2026120316200, 2026120316392)
TEST = range(2026120316400, 2026120316496)
PUBLIC = run.WORK / "weak_public.json"
PRIVATE = run.WORK / "weak_truth.json"
CALIBRATION = run.WORK / "weak_calibration.json"
LOCK = run.WORK / "weak_cutoff.json"
PROPOSED = run.WORK / "weak_selection.json"


def weak_declarations(index):
    one_pair = [[tuple(w for i, w, pairs in leg if i == k and len(pairs) == 1)
                 for k in range(len(MENU))] for leg in index]
    for phase, seeds in (("calibrate", TRAIN), ("test", TEST)):
        for i, seed in enumerate(seeds):
            k = i % len(MENU)
            rng = random.Random(seed + 500000)
            tracts = tuple(rng.choice(windows[k]) for windows in one_pair)
            yield phase, seed, MENU[k], tracts, 2 - (i // len(MENU)) % 2


def generate():
    index, _ = extended.compile_index()
    test = []
    train = []
    for phase, seed, periods, tracts, absent in weak_declarations(index):
        for arm, source, match in extended.sources(seed, tracts, absent):
            if phase == "calibrate" and arm != "one":
                continue
            rows, chart = encode(source, periods, (0, 0, 0), seed)
            if phase == "calibrate":
                assert match and abs(match["target_pairs"] - match["actual_pairs"]) <= 1
                train.append({"seed": seed, "anchor": rows[0], "noncopy": rows[absent]})
            else:
                test.append((rows, {"stratum": "weak", "seed": seed, "arm": arm, "periods": periods,
                                    "tracts": tracts, "absent": None if arm == "two" else absent,
                                    "match": match, "source": source, "chart": chart}))
    random.Random(2026120316599).shuffle(test)
    run.write(CALIBRATION, train)
    run.write(PUBLIC, [{"id": i, "rows": rows} for i, (rows, _) in enumerate(test)])
    run.write(PRIVATE, [{"id": i, **truth} for i, (_, truth) in enumerate(test)])
    return {"calibration_legs": len(train), "test_packets": len(test)}


def translated_compares(anchor, receiver):
    """Index all cross pairs sharing at least one source cell at each translation."""
    affected = defaultdict(list)
    for i, a in enumerate(anchor):
        left = tuple((pos, axis) for pos, axis in a)
        for j, b in enumerate(receiver):
            right = tuple((26 + pos, axis) for pos, axis in b)
            baseline = exact_probability(event_key(left, right))
            translations = {pos2 - pos1 for pos1, _ in a for pos2, _ in b
                            if -11 <= pos2 - pos1 <= 11}
            for offset in translations:
                shared = {q for q, _ in b if any(q - offset == p for p, _ in a)}
                affected[offset].append((1 << (26 * i + j), left, b, baseline, shared))
    return affected


@lru_cache(maxsize=None)
def pair_index(left_p, right_p):
    anchor, receiver = physical_wires(left_p, 0), physical_wires(right_p, 0)
    active = translated_compares(anchor, receiver)
    scores = []
    changed_terms = 0
    for a, b, width in extended.LAYOUTS:
        translation = b - a
        all_base_terms = []
        changed = {}
        hard = 0
        for bit, left, right, baseline, shared in active[translation]:
            mapped = shared.intersection(range(b, b + width))
            if not mapped:
                continue
            transferred = tuple((pos - translation if pos in mapped else pos + 26, axis)
                                for pos, axis in right)
            alternative = exact_probability(event_key(left, transferred))
            if alternative == baseline:
                continue
            present = log(alternative / baseline)
            if alternative == 1:
                hard |= bit
                all_base_terms.append(present)
            else:
                absent = log((1 - alternative) / (1 - baseline))
                all_base_terms.append(absent)
                changed[bit] = present - absent
            changed_terms += 1
        scores.append((fsum(all_base_terms), changed, hard))
    return scores, changed_terms


def score_index():
    per_row = [[], []]
    for idx, (p, *other) in enumerate(MENU):
        for n, q in enumerate(other):
            values, _ = pair_index(p, q)
            for window, (base, terms, hard) in zip(extended.LAYOUTS, values):
                mask = sum(terms)
                per_row[n].append((idx, window, base, terms, mask, hard))
    return per_row


def observed_mask(anchor, receiver):
    by_label = defaultdict(list)
    for j, label in enumerate(receiver):
        by_label[label].append(j)
    return sum(1 << (i * 26 + j) for i, label in enumerate(anchor) for j in by_label[label])


def best_composite(anchor, receiver, hypotheses):
    observed = observed_mask(anchor, receiver)
    best = None
    for index, window, base, terms, mask, hard in hypotheses:
        if observed & hard != hard:
            continue
        hits = observed & mask
        increments = []
        while hits:
            bit = hits & -hits
            increments.append(terms[bit])
            hits ^= bit
        value = round(base + fsum(increments), 12)
        rank = (-value, window[-1], window, index)
        if best is None or rank < best[0]:
            best = (rank, [value, list(window), index])
    return best[1] if best else None


def independent_score(anchor, receiver, window, periods, chosen_row):
    """Use literal weaving of cell IDs and sum all 676 likelihood terms."""
    start, right, width = window
    left_source = [tuple((i, axis) for axis in range(3)) for i in range(26)]
    right_source = [tuple((26 + i, axis) for axis in range(3)) for i in range(26)]
    without = shifted_weave(right_source, periods[chosen_row], 0)
    right_source[right:right + width] = left_source[start:start + width]
    with_copy = shifted_weave(right_source, periods[chosen_row], 0)
    weave_left = shifted_weave(left_source, periods[0], 0)
    log_terms = []
    for i, left_word in enumerate(weave_left):
        for j, (right_plain, right_copy) in enumerate(zip(without, with_copy)):
            p = exact_probability(event_key(left_word, right_plain))
            q = exact_probability(event_key(left_word, right_copy))
            if p == q:
                continue
            if anchor[i] == receiver[j]:
                log_terms.append(log(q) - log(p))
            elif q == 1:
                return None
            else:
                log_terms.append(log1p(-float(q)) - log1p(-float(p)))
    return fsum(log_terms)


def audit_candidate(anchor, right, candidate, n):
    if candidate is not None:
        score, window, idx = candidate
        raw = independent_score(anchor, right, window, MENU[idx], n)
        assert raw is not None and abs(raw - score) <= 1e-10


def calibrate():
    probability_checks = validation()
    index = score_index()
    assert len(index[0]) == len(index[1]) == len(MENU) * len(extended.LAYOUTS)
    witnesses = []
    for i, packet in enumerate(run.read(CALIBRATION)):
        absent = 2 - (i // len(MENU)) % 2
        proposal = best_composite(packet["anchor"], packet["noncopy"], index[absent - 1])
        audit_candidate(packet["anchor"], packet["noncopy"], proposal, absent)
        witnesses.append({"seed": packet["seed"], "row": absent, "proposal": proposal})
    scores = sorted((entry["proposal"][0] for entry in witnesses if entry["proposal"]), reverse=True)
    threshold = scores[min(4, len(scores) - 1)] if scores else 0
    data = {"training_input_sha256": run.digest(CALIBRATION),
            "protocol_sha256": phase_protocol(TITLE), "threshold": threshold,
            "calibration_false_positive": sum(score > threshold for score in scores),
            "finite_probability_checks": probability_checks,
            "calibration_legs": len(witnesses), "witnesses": witnesses}
    run.write(LOCK, data)
    return {key: data[key] for key in ("threshold", "calibration_false_positive", "finite_probability_checks")}


def one_label_candidates(anchor, receiver, hypotheses, minimum):
    hits = []
    for idx, window, pairs in hypotheses:
        if len(pairs) >= minimum and all(anchor[i] == receiver[j] for i, j in pairs):
            reps = len({anchor[i] for i, _ in pairs})
            if reps >= minimum:
                hits.append((reps, len(pairs), window, idx))
    return hits


def choose():
    locked = run.read(LOCK)
    assert locked["training_input_sha256"] == run.digest(CALIBRATION)
    assert locked["protocol_sha256"] == phase_protocol(TITLE)
    threshold = locked["threshold"]
    alias_index, _ = extended.compile_index()
    probability_index = score_index()
    output = []
    for packet in run.read(PUBLIC):
        anchor, *receivers = packet["rows"]
        peaks = [best_composite(anchor, row, idx) for row, idx in zip(receivers, probability_index)]
        picks = {"composite": [[peak[1], peak[2]] if peak and peak[0] > threshold else None for peak in peaks]}
        for minimum, name in ((2, "exact_two"), (1, "exact_one")):
            picks[name] = []
            for row, idx in zip(receivers, alias_index):
                result = aliases.propose(one_label_candidates(anchor, row, idx, minimum), "narrow")
                picks[name].append([result[2], result[3]] if result else None)
        output.append({"id": packet["id"], "peaks": peaks, **picks})
    run.write(PROPOSED, {"calibration_sha256": run.digest(LOCK), "test_input_sha256": run.digest(PUBLIC),
                         "threshold": threshold, "choices": output})
    return {"test_packets": len(output), "hypotheses_per_packet": 2 * len(probability_index[0])}


def confirm():
    locked = run.read(LOCK)
    sealed = run.read(PROPOSED)
    assert sealed["calibration_sha256"] == run.digest(LOCK)
    assert sealed["test_input_sha256"] == run.digest(PUBLIC)
    assert sealed["threshold"] == locked["threshold"]
    master, _ = extended.compile_index()
    declarations = {seed: ("weak", seed, p, w, absent)
                    for stage, seed, p, w, absent in weak_declarations(master) if stage == "test"}
    output = []
    counts = {mode: {arm: Counter() for arm in extended.ARMS} for mode in MODES}
    paths = []
    audit_count = 0
    for packet, expected, proposal in zip(run.read(PUBLIC), run.read(PRIVATE), sealed["choices"]):
        assert packet["id"] == expected["id"] == proposal["id"]
        seed = expected["seed"]
        rows = packet["rows"]
        chart = extended.check_input(rows, expected, declarations[seed])
        true = MENU.index(tuple(expected["periods"]))
        arm = expected["arm"]
        for n, peak in enumerate(proposal["peaks"], 1):
            audit_candidate(rows[0], rows[n], peak, n)
            audit_count += peak is not None
            # Audit a fixed alternative distinct from the chosen tuple/window.
            alternative_index = (peak[2] + 1) % len(MENU) if peak else 0
            offset = (seed + n) % len(extended.LAYOUTS)
            alternative_window = extended.LAYOUTS[offset]
            entries, _ = pair_index(MENU[alternative_index][0], MENU[alternative_index][n])
            base, extra, hard = entries[offset]
            observed = observed_mask(rows[0], rows[n])
            direct = independent_score(rows[0], rows[n], alternative_window, MENU[alternative_index], n)
            if observed & hard != hard:
                assert direct is None
            else:
                replay_value = base + fsum(value for bit, value in extra.items() if bit & observed)
                assert direct is not None and abs(replay_value - direct) <= 1e-10
            audit_count += 1

        for mode in MODES:
            choices = proposal[mode]
            windows = [pick[0] if pick else None for pick in choices]
            fast = run.score_windows(rows, windows, MENU)
            checks, certificates = replay_scores(rows, windows, chart, MENU,
                                                  expected=json.loads(json.dumps(fast)))
            paths.extend({"id": packet["id"], "mode": mode, **cert} for cert in certificates)
            status = describe(checks)
            correct = [expected["absent"] != n and within(win, actual)
                       for n, (win, actual) in enumerate(zip(windows, expected["tracts"]), 1)]
            shifts = [expected["absent"] != n and win is not None and
                      win[1] - win[0] == actual[1] - actual[0]
                      for n, (win, actual) in enumerate(zip(windows, expected["tracts"]), 1)]
            kept = status["union"]
            tally = counts[mode][arm]
            tally["packets"] += 1
            tally["both_selected"] += all(choices)
            tally["both_correct_shift"] += all(shifts)
            tally["both_correct"] += all(correct)
            tally["correct_legs"] += sum(correct)
            tally["correct_shifts"] += sum(shifts)
            tally["correct_dual_unique_true"] += all(correct) and kept == [true]
            tally["unique_true"] += kept == [true]
            tally["unique_wrong"] += len(kept) == 1 and kept[0] != true
            tally["rejects_true"] += true not in kept
            tally["match_caps"] += bool(expected["match"] and abs(
                expected["match"]["target_pairs"] - expected["match"]["actual_pairs"]) > 1)
            for n, is_correct in enumerate(correct):
                if is_correct:
                    assert checks[true]["mismatches"][n] == 0
                    tally["true_correct_exclusions"] += checks[true]["reject"][n]
            if all(correct):
                tally["true_correct_exclusions"] += checks[true]["reject"][2]
            output.append({"id": packet["id"], "seed": seed, "mode": mode, "arm": arm,
                           "true": true, "selected": choices, "correct": correct,
                           "shifts_correct": shifts, "status": status, "composite_peaks": proposal["peaks"]})

    assert len(output) == len(TEST) * len(extended.ARMS) * len(MODES)
    passed = {mode: data["two"]["correct_dual_unique_true"] >= 32
              and all(data[arm]["both_selected"] <= 8 for arm in ("one", "renamed"))
              and not any(t["true_correct_exclusions"] or t["match_caps"] for t in data.values())
              for mode, data in counts.items()}
    report = {"counts": counts, "qualified": passed, "threshold": locked["threshold"],
              "calibration_false_positive": locked["calibration_false_positive"],
              "finite_probability_checks": locked["finite_probability_checks"],
              "direct_scores_audited": audit_count,
              "replayed_closure_stages": len(output) * len(MENU) * 3,
              "reencoded_source_cells": len(TEST) * len(extended.ARMS) * 78,
              "protocol_sha256": phase_protocol(TITLE), "pins": {path.name: run.digest(path) for path in
                       (LOCK, CALIBRATION, PUBLIC, PRIVATE, PROPOSED, Path(__file__),
                        Path(__file__).with_name("probability.py"))}}
    run.write(run.ROOT / "results/work/W154/weak_packets.json", output)
    run.write(run.ROOT / "results/work/W154/weak_paths.json", paths)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "calibrate", "choose", "confirm"))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    tasks = {"generate": generate, "calibrate": calibrate, "choose": choose, "confirm": confirm}
    output = tasks[args.stage]()
    elapsed = perf_counter() - started
    if args.stage == "confirm":
        run.write(run.ROOT / "results/work/W154/weak.json", {**output, "seconds": elapsed})
    print(json.dumps({**output, "seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
