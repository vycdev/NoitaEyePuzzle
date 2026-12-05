"""Reconsider the phase-mask selector using absolute pooled training likelihood."""

import argparse
from collections import Counter
from math import fsum, log
from pathlib import Path
from shutil import copyfile
from statistics import mean
from time import perf_counter

import starts395


DRIVER = starts395.DRIVER
PARENT_BULK, PARENT_RESULTS, NOTE = starts395.BULK, starts395.RESULTS, starts395.NOTE
BULK, RESULTS = PARENT_BULK / "absolute", PARENT_RESULTS / "absolute"
PREVIOUS_BULK, PREVIOUS_RESULTS = PARENT_BULK / "exposure3", PARENT_RESULTS / "exposure3"
FIT = 6
SCALE = 1_000_000
STAGES = ("training", "registration", "holdout")


def augment(matrix, baseline):
    adjusted = [row.copy() for row in matrix]
    for r in range(1, len(matrix)):
        adjusted[0][r] += baseline
        adjusted[r][0] += baseline
    return adjusted


def orientations(rules, mask):
    return rules.starts(mask << 3)[:FIT]


def local_histograms(rows, rules, predictor):
    return [predictor.histograms([body], [0], [rules.PREFIX]) for body in rows]


def local_baseline(banks, phases, labels):
    count = []
    for r in range(len(banks[0])):
        columns = [row[(r - start) % len(row)] for row, start in zip(banks, phases)]
        totals = list(map(sum, zip(*columns)))
        amount = sum(totals)
        for hold in columns:
            divisor = amount - sum(hold) + labels
            for existing, out in zip(totals, hold):
                if out:
                    count.append(out * log((existing - out + 1) / divisor))
    return fsum(count)


def prepare(drivers):
    rules, checker = drivers["protocol"], drivers["replay395"]
    content = NOTE.read_text(encoding="utf-8").split("### Follow-up H", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    frozen = {"utc": DRIVER["stamp"](), "protocol": "### Follow-up H" + content,
              "code_sha256": rules.sha(Path(__file__)), "primary_freeze_sha256": rules.sha(PARENT_RESULTS / "freeze.json"),
              "exposure_audit_sha256": rules.sha(PREVIOUS_RESULTS / "audit.json")}
    rules.store(RESULTS / "freeze.json", frozen)
    panels, _ = checker.read_sealed(PREVIOUS_BULK, PREVIOUS_RESULTS)
    hashes = {}
    for stage in STAGES:
        filename = f"transfer_{stage}.json"
        copyfile(PREVIOUS_BULK / filename, BULK / filename)
        hashes[filename] = rules.sha(BULK / filename)
    given = len(panels["training"])
    rules.store(RESULTS / "generation.json", {"sha256": hashes, "tickets": given})
    rules.store(RESULTS / "transfer_registration_input.json", {"sha256": hashes["transfer_registration.json"], "tickets": given})


def check_frozen(rules):
    expected = rules.read(RESULTS / "freeze.json")
    assert rules.sha(Path(__file__)) == expected["code_sha256"]
    assert rules.sha(PREVIOUS_RESULTS / "audit.json") == expected["exposure_audit_sha256"]
    original = PARENT_RESULTS / "freeze.json"
    assert rules.sha(original) == expected["primary_freeze_sha256"]
    for kind in ("inputs", "source"):
        for name, digest in rules.read(original)[kind].items():
            assert rules.sha(DRIVER["ROOT"] / name) == digest
    for name, digest in rules.read(original)["binaries"].items():
        assert rules.sha(PARENT_BULK / name) == digest


def select(drivers):
    began = perf_counter()
    rules, predictor = drivers["protocol"], drivers["predictor"]
    path = BULK / "transfer_training.json"
    expected = rules.read(RESULTS / "generation.json")["sha256"]
    assert rules.sha(path) == expected[path.name]
    picks = {}
    for row in rules.read(path):
        started = predictor.cpu()
        deadline = started + predictor.CPU_CAP
        panels = row["panels"]
        try:
            weights, digest = predictor.matrices(panels + [[], [], []], rules.PHASES, rules.LABELS,
                                                 rules.PREFIX, rules.OFFSET, deadline)
            banks = local_histograms(panels, rules, predictor)
            baselines = []
            for mask in range(32):
                predictor.remaining(deadline)
                baselines.append(round(SCALE * local_baseline(banks, orientations(rules, mask), rules.LABELS)))
            matrices = [augment(weight, constant) for weight, constant in zip(weights[::8], baselines)]
            pick = predictor.joint(matrices, deadline)
            pick.update(status="complete", weights_sha256=digest, baselines=baselines)
        except predictor.Capped as error:
            pick = {"status": "cap", "reason": str(error)}
        pick["cpu_seconds"] = predictor.cpu() - started
        picks[row["id"]] = pick
    choice = BULK / "transfer_selection.json"
    rules.store(choice, picks)
    rules.store(RESULTS / "transfer_selection_seal.json",
                {"train_sha256": rules.sha(path), "selection_sha256": rules.sha(choice), "tickets": len(picks),
                 "complete": sum(row["status"] == "complete" for row in picks.values()),
                 "aggregate_cpu": sum(row["cpu_seconds"] for row in picks.values()),
                 "seconds": perf_counter() - began})


def position_factors(panels, mask, rules, replay):
    """Rebuild training likelihoods from integer frequency-factor counts."""
    starts = orientations(rules, mask)
    phase = [replay.phase_counts([row], [start], [rules.PREFIX], rules.PHASES) for row, start in zip(panels, starts)]
    totals = [replay.sum_counters(banks[r] for banks in phase) for r in range(rules.PHASES)]
    matched = [(r, r + rules.OFFSET) for r in range(rules.OFFSET)]
    singles = [(r,) for r in range(rules.PHASES)]
    separate, antipodal = Counter(), Counter()
    for hold in phase:
        counts = [total - seen for total, seen in zip(totals, hold)]
        separate.update(replay.symbolic(counts, hold, singles, rules.LABELS))
        antipodal.update(replay.symbolic(counts, hold, matched, rules.LABELS))
    return separate, {term: exponent for term, exponent in antipodal.items() if exponent}


def details(panels, selected, registered, scored, earlier, truth, drivers):
    rules, replay, independent = (drivers[name] for name in ("protocol", "replay", "replay395"))
    fit, prefixes, test = panels
    mask, pairs = selected["start_mask"], selected["matching"]
    bases, invariants = zip(*(position_factors(fit, m, rules, replay) for m in range(32)))
    assert all(value == invariants[0] for value in invariants)
    rounded = [round(SCALE * replay.log_value(terms)) for terms in bases]
    assert rounded == selected["baselines"]
    raw, digest = replay.replay_matrices(fit + [[], [], []], rules.PHASES, rules.LABELS, rules.PREFIX, rules.OFFSET)
    assert digest == selected["weights_sha256"]
    assert replay.literal_weights(fit, orientations(rules, mask), [rules.PREFIX] * FIT, rules.PHASES, rules.LABELS) == raw[mask << 3]
    matrices = [augment(rows, rounded[m >> 3]) for m, rows in enumerate(raw)]
    translated = dict(selected, start_mask=mask << 3, roots=[proof for proof in selected["roots"] for _ in range(8)])
    checked = replay.proof_nodes(matrices, translated)
    counts = independent.fitted_counts(fit, orientations(rules, mask))
    independent.check_registration(prefixes, counts, pairs, registered)
    views = {}
    max_error = 0.0
    actual = rules.starts(truth["mask"])
    for width in independent.WIDTHS:
        learned = registered["widths"][width]["pooled"]["starts"]
        separate_starts = registered["widths"][width]["separate"]["starts"]
        terms = [independent.score_terms(test, starts, counts, grouping)
                 for starts, grouping in ((learned, pairs), (learned, independent.SINGLETONS),
                                          (separate_starts, independent.SINGLETONS))]
        signals = [replay.log_value(term) for term in terms]
        original = scored["widths"][width]
        max_error = max(max_error, *(abs(x - y) for x, y in zip(signals, original)))
        pooled, separate, independently_registered = signals
        gain = (pooled - separate) / 140
        views[width] = {"gain": gain, "call": independent.verify_call(terms[0], terms[1], 140, gain),
                        "pooled_nats": pooled / 140, "separately_registered_nats": independently_registered / 140,
                        "correct_starts": sum(a == b for a, b in zip(learned, actual[6:]))}
    assert max_error < 1e-10
    oracle = [replay.log_value(independent.score_terms(test, actual[6:], counts, group)) / 140
              for group in (independent.SINGLETONS, pairs)]
    oracle_fit = independent.fitted_counts(fit, actual[:6])
    oracle_scores = [replay.log_value(independent.score_terms(test, actual[6:], oracle_fit, group)) / 140
                     for group in (independent.SINGLETONS, truth["pairing"])]
    true_pairs = len(set(map(tuple, pairs)) & set(map(tuple, truth["pairing"])))
    old_mask, old_pairs = earlier["start_mask"], earlier["matching"]
    assert selected["objective"] >= sum(raw[old_mask << 3][a][b] for a, b in old_pairs) + rounded[old_mask]
    ideal = truth["mask"] >> 3
    return {"status": "complete", "nodes": checked, "cpu_seconds": selected["cpu_seconds"], "max_error": max_error,
            "widths": views, "correct_pairs": true_pairs, "paired_call": views["24"]["call"] and true_pairs >= 12,
            "exact_fit_mask": mask == ideal, "earlier_exact_fit_mask": old_mask == ideal,
            "earlier_fit_errors": sum(a != b for a, b in zip(orientations(rules, old_mask), actual[:6])),
            "earlier_antipodal": sum(b - a == rules.OFFSET for a, b in old_pairs),
            "absolute_antipodal": sum(b - a == rules.OFFSET for a, b in pairs),
            "change_separate_training_nats": (rounded[mask] - rounded[old_mask]) / SCALE,
            "oracle_test_starts": {"pooled_nats": oracle[1], "gain": oracle[1] - oracle[0]}, "oracle_scores": oracle_scores}


def audit(drivers):
    began = perf_counter()
    rules, checker, packets = (drivers[name] for name in ("protocol", "replay395", "packets395"))
    panels, current = checker.read_sealed(BULK, RESULTS)
    heldout, previous = checker.read_sealed(PREVIOUS_BULK, PREVIOUS_RESULTS)
    assert panels == heldout
    expected_cases = rules.read(PARENT_BULK / "quartets.json")["cases"]
    census = []
    seen = set()
    for case in expected_cases:
        lang, index = case["language"], case["index"]
        row = {"language": lang, "index": index, "status": case["status"]}
        census.append(row)
        if case["status"] != "complete":
            continue
        for arm in packets.ARMS:
            token = rules.ticket("W395|exposure|dose3", lang, index, arm)
            if token not in current["selection"]:
                continue
            seen.add(token)
            selected = current["selection"][token]
            row[arm] = {"status": selected["status"]}
            if selected["status"] == "complete":
                earlier = previous["selection"][token]
                assert earlier["status"] == "complete"
                row[arm] = details([panels[stage][token] for stage in STAGES], selected, current["registration"][token],
                                   current["score"][token], earlier, case, drivers)
    assert seen == current["selection"].keys()
    scores = checker.grade(census)
    statistics = {}
    for lang in packets.EDITIONS:
        scores_by_arm = {}
        for arm in packets.ARMS:
            rows = [r[arm] for r in census if r["language"] == lang and r.get(arm, {}).get("status") == "complete"]
            scores_by_arm[arm] = {"exact_training_masks": sum(row["exact_fit_mask"] for row in rows),
                "earlier_exact_training_masks": sum(row["earlier_exact_fit_mask"] for row in rows),
                "earlier_all_antipodal": sum(row["earlier_antipodal"] == 17 for row in rows),
                "absolute_all_antipodal": sum(row["absolute_antipodal"] == 17 for row in rows),
                "mean_separate_training_nats_increase": mean(row["change_separate_training_nats"] for row in rows) if rows else None}
        statistics[lang] = scores_by_arm
    gains = {lang: scores[lang]["arms"]["paired"].get("n_ge12_scaffold_pairs", 0) for lang in packets.EDITIONS}
    old = rules.read(PREVIOUS_RESULTS / "audit.json")["summary"]
    rescued = all(gains[lang] - old[lang]["arms"]["paired"].get("n_ge12_scaffold_pairs", 0) >= 6
                  and statistics[lang]["paired"]["exact_training_masks"]
                      - statistics[lang]["paired"]["earlier_exact_training_masks"] >= 6 for lang in packets.EDITIONS)
    rules.store(RESULTS / "audit.json", {"summary": scores, "mask_diagnostics": statistics,
                "pairing_rescue": rescued, "cases": census, "wall_seconds": perf_counter() - began})
    print({"pairing_rescue": rescued, "qualified": {lang: scores[lang]["qualification"] for lang in packets.EDITIONS},
           "mask_diagnostics": statistics})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "select", "register", "score", "audit"))
    stage = parser.parse_args().stage
    BULK.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    drivers["predictor"].BULK = drivers["replay"].BULK = PARENT_BULK
    transfer = drivers["transfer"]
    transfer.LENGTHS = tuple(n + 306 if i < FIT else n for i, n in enumerate(transfer.LENGTHS))
    if stage == "prepare":
        prepare(drivers)
    else:
        check_frozen(drivers["protocol"])
        if stage in ("select", "audit"):
            (select if stage == "select" else audit)(drivers)
        else:
            getattr(transfer, stage)()


if __name__ == "__main__":
    main()
