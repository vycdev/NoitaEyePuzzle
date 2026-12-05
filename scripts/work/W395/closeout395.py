"""Verify the clean primary rebuild and record the scoped artifact inventory."""

import argparse
import ast
from copy import deepcopy
from pathlib import Path

import starts395


DRIVER = starts395.DRIVER
ROOT = DRIVER["ROOT"]
BULK, RESULTS = starts395.BULK, starts395.RESULTS
TIMING = {"seconds", "cpu_seconds", "wall_seconds", "aggregate_cpu"}
REPORTED_DIRECTORIES = ("exposure1", "exposure2", "exposure3", "dual", "absolute", "absolute_primary")


def scientific(value):
    if isinstance(value, dict):
        return {key: scientific(item) for key, item in value.items() if key not in TIMING}
    if isinstance(value, list):
        return [scientific(item) for item in value]
    return value


def compare(rules):
    rebuild = BULK / "rebuild"
    receipts = rebuild / "receipts"
    exact_bulk = ("quartets.json", "transfer_training.json", "transfer_registration.json", "transfer_holdout.json",
                  "transfer_registered.json")
    exact_compact = ("transfer_scores.json", "small_audit.json", "transfer_registration_input.json")
    for name in exact_bulk:
        assert rules.sha(BULK / name) == rules.sha(rebuild / name), name
    for name in exact_compact:
        assert rules.sha(RESULTS / name) == rules.sha(receipts / name), name
    pairs = ((BULK, rebuild, "transfer_selection.json"), (RESULTS, receipts, "generation.json"),
             (RESULTS, receipts, "audit.json"))
    for left, right, name in pairs:
        assert scientific(rules.read(left / name)) == scientific(rules.read(right / name)), name
    for home, data in ((RESULTS, BULK), (receipts, rebuild)):
        study = rules.read(home / "transfer_selection_seal.json")
        registration = rules.read(home / "transfer_registration_seal.json")
        score = rules.read(home / "transfer_score_seal.json")
        assert study["selection_sha256"] == registration["selection_sha256"] == rules.sha(data / "transfer_selection.json")
        assert registration["sha256"] == score["registrations_sha256"] == rules.sha(data / "transfer_registered.json")
        assert score["sha256"] == rules.sha(home / "transfer_scores.json")
    return {"exact": [*exact_bulk, *exact_compact], "scientific_without_timing": [name for _, _, name in pairs]}


def rejected(function):
    try:
        function()
    except AssertionError:
        return
    raise AssertionError("altered in-memory input passed verification")


def mutation_checks(drivers):
    rules, replay, independent, transfer = (drivers[name] for name in ("protocol", "replay", "replay395", "transfer"))
    panels, sealed = independent.read_sealed(BULK, RESULTS)
    sample = rules.read(BULK / "quartets.json")["cases"][0]
    token = sample["tickets"]["paired"]
    training = panels["training"][token]
    registration = panels["registration"][token]
    holdout = panels["holdout"][token]
    pick = sealed["selection"][token]
    choices = sealed["registration"][token]
    score = sealed["score"][token]
    fit_starts = replay.origins(pick["start_mask"] << 3, rules.OFFSET)[:6]
    counts = independent.fitted_counts(training, fit_starts)
    pairings = pick["matching"]
    altered = deepcopy(choices)
    altered["widths"]["24"]["pooled"]["starts"][0] ^= rules.OFFSET
    rejected(lambda: independent.check_registration(registration, counts, pairings, altered))
    changed_score = deepcopy(score)
    changed_score["widths"]["24"][0] += 1
    rejected(lambda: transfer.verify_ticket(training, registration, holdout, pick, choices, changed_score, sample))
    corrupted = deepcopy(sample["euler_panels"])
    corrupted[0][-1] = (corrupted[0][-1] + 1) % rules.LABELS
    rejected(lambda: replay.audit_twin(sample["wires"]["paired"], corrupted))
    cut = deepcopy(sample["wires"]["paired"])
    cut[0][0] = 65
    rejected(lambda: drivers["packets395"].assert_anatomy(cut))
    # A different global naming, with 66 fixed, leaves the fit and score unchanged.
    deck = list(range(83))
    free = [g for g in deck if g != 66]
    shuffled = free[9:] + free[:9]
    relabel = dict(zip(free, shuffled))
    relabel[66] = 66
    changed = lambda rows: [[relabel[g] for g in body] for body in rows]
    new_fit, new_test, new_guide = map(changed, (training, holdout, registration))
    _, weights_hash = replay.replay_matrices(new_fit + [[], [], []], rules.PHASES, rules.LABELS, rules.PREFIX, rules.OFFSET)
    assert weights_hash == pick["weights_sha256"]
    again = transfer.verify_ticket(new_fit, new_guide, new_test, pick, choices, score, sample)
    assert again["status"] == "complete"
    return {"rejected_edits": ["registered start", "sealed score", "Euler endpoint", "frame glyph"],
            "global_relabeling_test": "replayed weights, exact choices, registrations and three untouched panels"}


def inventory(rules):
    scripts = sorted(Path(__file__).parent.glob("*.py"))
    for path in scripts:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    paths = [path for place in (RESULTS, *(RESULTS / sub for sub in REPORTED_DIRECTORIES))
             for path in sorted(place.glob("*.json")) if path.name != "artifact_manifest.json"]
    results = {str(path.relative_to(ROOT)): {"bytes": path.stat().st_size, "sha256": rules.sha(path)} for path in paths}
    maximum = max(record["bytes"] for record in results.values())
    total = sum(record["bytes"] for record in results.values())
    assert maximum < 2 ** 20 and total < 5 * 2 ** 20
    code = {str(path.relative_to(ROOT)): rules.sha(path) for path in scripts}
    path = RESULTS / "artifact_manifest.json"
    rules.store(path, {"utc": DRIVER["stamp"](), "results_before_manifest_bytes": total,
                       "maximum_result_before_manifest_bytes": maximum, "results": results, "source_sha256": code})
    assert path.stat().st_size < 2 ** 20 and total + path.stat().st_size < 5 * 2 ** 20
    print({"results": len(results) + 1, "bytes": total + path.stat().st_size,
           "max_bytes": max(maximum, path.stat().st_size), "scripts": len(scripts)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("verify", "inventory"))
    stage = parser.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    rules = drivers["protocol"]
    if stage == "verify":
        repeat = compare(rules)
        checks = mutation_checks(drivers)
        rules.store(RESULTS / "reproduction.json", {"utc": DRIVER["stamp"](), "rebuilt": repeat, **checks})
        print(repeat, checks)
    else:
        inventory(rules)


if __name__ == "__main__":
    main()
