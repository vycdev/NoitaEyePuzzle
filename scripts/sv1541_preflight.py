"""Validate search order on practice formulas before looking at certificates."""
from pathlib import Path
import sys

from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, verify
from sv1541_support import BG, EN391, EN400, OUT, P1, P3, P4, PRIOR, SOURCE, VARIANTS, WORK
from sv1541_support import begin, checkpoint, configure, run, verify_inputs, worker


def succeeded(timing):
    return timing["returncode"] == 0 and timing["watchdog"] is None


def check_diversifiers(roots, deadline):
    timings = {}
    modes = ("native", "renumber")
    pairs = [(mode, variant) for mode in modes for variant in VARIANTS[:2]]
    for mode in modes:
        jobs = [worker(f"toy-{mode}-{variant}", 180, "toys", mode, variant)
                for variant in VARIANTS[:2]]
        timings.update(run(jobs, deadline, "STAGE0"))
    baseline = worker("probe-plain-15401", 300, "search", "plain", 15401, roots[EN400], 16)
    jobs = [worker(f"probe-{mode}-{variant}", 300, "search", mode, variant, roots[EN400], 16)
            for mode, variant in pairs]
    for pair in ([baseline, jobs[0]], jobs[1:3], jobs[3:]):
        timings.update(run(pair, deadline, "STAGE0"))

    def probe(name):
        dest = WORK / "outputs" / name
        timing = timings[name]
        return dict(timing=timing,
                    trace=read(dest.with_suffix(".trace.json")) if succeeded(timing) else [],
                    phases=read(dest.with_suffix(".phases.json")) if succeeded(timing) else {},
                    cnf=read(dest.with_suffix(".json"))["initial_cnf"] if succeeded(timing) else None)

    base = probe(baseline[0])
    historical = read(PRIOR / "STAGE0.json")["seed_checks"]["15401"]
    compare = base["trace"] == historical["trajectory"][:16] and len(base["trace"]) == 16
    base["matches_1540"] = compare and base["cnf"] == historical["initial_cnf"]
    results = {}
    for mode in modes:
        toys, probes = [], []
        for variant in VARIANTS[:2]:
            name = f"toy-{mode}-{variant}"
            timing = timings[name]
            result = read(WORK / "outputs" / f"{name}.json") if succeeded(timing) else {}
            toys.append(dict(timing=timing, result=result))
            probes.append(probe(f"probe-{mode}-{variant}"))
        first = next((i for i, (left, right) in enumerate(
            zip(probes[0]["trace"], probes[1]["trace"]), 1) if left != right), None)
        phase_match = bool(base["phases"]) and all(
            row["phases"].get("logical_sha256") == base["phases"]["logical_sha256"]
            and row["phases"].get("count") == base["phases"]["count"] > 0
            and len(row["trace"]) == 16 and row["cnf"] == base["cnf"]
            and row["phases"]["native_options"]["lucky"] == 0
            and row["phases"]["native_options"]["forcephase"] == 0
            for row in probes)
        if mode == "native" and phase_match:
            phase_match = all(row["phases"]["native_options"]["seed"] == variant
                              and row["phases"]["native_options"]["shuffle"] == 1
                              and row["phases"]["native_options"]["shufflerandom"] == 1
                              and row["phases"]["native_sha256"] == base["phases"]["native_sha256"]
                              for row, variant in zip(probes, VARIANTS))
        results[mode] = dict(passed=bool(first and phase_match and
                                        all(len(row["result"].get("cases", [])) == 10 for row in toys)),
                             first_divergent_call=first, phase_match=phase_match, toys=toys, probes=probes)
    chosen = next((mode for mode in modes if results[mode]["passed"]), None) if base["matches_1540"] else None
    checkpoint("DIVERSIFIERS", status="PASS" if chosen else "FAILED", baseline=base,
               prior_matched_trace=pin(PRIOR / "STAGE0.json"), candidates=results, chosen=chosen,
               preference="Native shuffle if both pass. Toys and counter/phase traces only.")
    return chosen


def archived_certificate(roots):
    old = read(BG / "400-EN1.json")
    raw = verify(old["raw"])
    certificate = read(raw["path"])["certificates"][0]
    assert certificate["text_sha256"] == old["certificate_hashes"][0]
    saved = verify(read(PRIOR / "INPUTS.json")["archived_certificate"]["archive"]["copied"])
    assert saved["sha256"] == raw["sha256"]
    case = parse(roots[EN400]["packet"]["path"])
    key = certificate["witness"]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    assert len(replay(case.packet(), key)) == 1027 and text_hash(key["plaintext"]) == certificate["text_sha256"]
    return dict(raw=raw, local_copy=saved, first_certificate=old["first_certificate_seconds"],
                exact_messages=9, text_sha256=certificate["text_sha256"])


def stage0():
    deadline = begin("STAGE0")
    roots = verify_inputs()
    chosen = check_diversifiers(roots, deadline)
    if not chosen:
        checkpoint("STAGE0", status="DIVERSIFIER_FAILED")
        return False
    replayed = archived_certificate(roots)
    wrong = SOURCE / "archive/1528-wrong-row.json"
    panel = (EN391, EN400, P1, P3, P4)
    checks = {}
    for offset in range(0, len(panel), 2):
        labels = panel[offset:offset + 2]
        jobs = []
        for label in labels:
            spec = roots[label]
            verify(spec["answer"])
            extra = [wrong] if label == EN391 else []
            jobs.append(worker(f"check-{label}", 240, "check", chosen, VARIANTS[0], spec, *extra))
        timings = run(jobs, deadline, "STAGE0")
        for label in labels:
            name = f"check-{label}"
            timing = timings[name]
            result = read(WORK / "outputs" / f"{name}.json") if succeeded(timing) else {}
            checks[label] = dict(timing=timing, result=result)
        checkpoint("KEY_CHECKS", status="IN_PROGRESS", controls=checks)
    grading = all(row["result"].get("supplied_key") == "SAT" for row in checks.values())
    grading = grading and checks[EN391]["result"].get("wrong_row", {}).get("status") == "UNSAT"
    checkpoint("STAGE0", status="PASS" if grading else "KEY_CHECK_FAILED", chosen=chosen,
               archived_certificate=replayed, wrong_row=pin(wrong), controls=checks)
    return grading


def check_fixed_mapping():
    """Audit the signed native fixed-value accessor used by engine snapshots."""
    deadline = begin("FIXED_MAPPING")
    mode = read(OUT / "DIVERSIFIERS.json")["chosen"]
    jobs = [worker(f"mapped-toy-{variant}", 120, "toys", mode, variant)
            for variant in VARIANTS[:2]]
    timings = run(jobs, deadline, "FIXED_MAPPING")
    results = {}
    for variant, job in zip(VARIANTS, jobs):
        assert succeeded(timings[job[0]]), timings[job[0]]
        path = WORK / "outputs" / f"{job[0]}.json"
        result = read(path)
        assert result == read(WORK / "outputs" / f"toy-{mode}-{variant}.json")
        results[variant] = dict(result=pin(path), timing=timings[job[0]])
    checkpoint("FIXED_MAPPING", status="PASS", variants=results)


def retry_timed_controls():
    """Finish preflight controls that used up their local setup allowance."""
    prior = read(OUT / "STAGE0.json")
    assert prior["status"] == "KEY_CHECK_FAILED"
    prior_controls = prior["controls"]
    pending = [label for label, row in prior_controls.items() if not row["result"]]
    assert pending and all(prior_controls[label]["timing"]["watchdog"] == "time" for label in pending)
    deadline = begin("STAGE0_RETRY")
    roots = read(SOURCE / "manifest.json")
    controls = prior_controls.copy()
    for first in range(0, len(pending), 2):
        labels = pending[first:first + 2]
        jobs = [worker(f"check-{label}-retry", 600, "check", prior["chosen"], VARIANTS[0],
                       roots[label], *([prior["wrong_row"]["path"]] if label == EN391 else []))
                for label in labels]
        timings = run(jobs, deadline, "STAGE0_RETRY")
        for label, job in zip(labels, jobs, strict=True):
            name = job[0]
            timing = timings[name]
            result = read(WORK / "outputs" / f"{name}.json") if succeeded(timing) else {}
            controls[label] = dict(timing=timing, result=result)
    passed = all(row["result"].get("supplied_key") == "SAT" for row in controls.values())
    passed = passed and controls[EN391]["result"].get("wrong_row", {}).get("status") == "UNSAT"
    checkpoint("STAGE0", status="PASS" if passed else "KEY_CHECK_FAILED", chosen=prior["chosen"],
               archived_certificate=prior["archived_certificate"], wrong_row=prior["wrong_row"],
               controls=controls, initial_timed_checks={label: prior_controls[label] for label in pending})
    return passed


if __name__ == "__main__":
    configure()
    if sys.argv[1:] == ["fixed-mapping"]:
        check_fixed_mapping()
    elif sys.argv[1:] == ["retry-timed-controls"]:
        sys.exit(0 if retry_timed_controls() else 1)
    else:
        assert not sys.argv[1:]
        sys.exit(0 if stage0() else 1)
