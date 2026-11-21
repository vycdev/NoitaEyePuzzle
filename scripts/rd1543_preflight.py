"""Prove the seeded puzzle decision adapter changes search without changing solutions."""
from collections import Counter
from pathlib import Path
import sys

from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, verify
from rd1543_diversifier import D1
from rd1543_support import BG, EN391, EN400, P1, P3, P4, PRIOR, SHUFFLE, SOURCE, VARIANTS
from rd1543_support import begin, worker
from rd1543_watch import OUT, ROOT, WORK, awake, checkpoint, configure, supervise


def verify_inputs():
    import numpy
    import pysolvers

    prior = read(PRIOR / "INPUTS.json")
    source_manifest = SOURCE / "manifest.json"
    cases = read(source_manifest)
    assert cases.keys() == prior["cases"].keys()
    for label, item in prior["cases"].items():
        assert all(item[field] == cases[label][field] for field in ("packet", "root", "known"))
        case = parse(verify(item["packet"])["path"])
        archived = parse(verify(item["source_packet"])["path"])
        assert case.packet() == archived.packet() and case.n == 29 and case.a == 27
        assert case.readers == [x * 29 // 27 for x in range(27)]
        assert sum(map(len, case.ciphertext)) == 1027 and len(case.ciphertext) == 9
        assert sum(line.index(None) for line in case.crib) == item["known"]
        assert not case.names and case.moves == {0: list(range(29))}
        root = read(verify(item["root"])["path"])
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        for field in (case.lm, case.source_model):
            assert field == prior["tables"][Path(field).name]["path"]

    for group in ("solver", "tables"):
        for name, row in prior[group].items():
            verify(row)
            if group == "tables":
                target = WORK / "assets" / name
                if not target.is_symlink():
                    target.symlink_to(row["path"])
                assert target.resolve() == Path(row["path"]).resolve()
    for row in (*prior["C1"], *prior["runtime"], prior["controller"]):
        verify(row)
    assert any(Path(row["path"]).resolve() == Path(pysolvers.__file__).resolve()
               for row in prior["runtime"])
    assert any(Path(row["path"]).resolve() == Path(sys.executable).resolve()
               for row in prior["runtime"])
    assert numpy.__version__ == prior["numpy_version"]
    lane3 = ROOT.with_name("NoitaEyePuzzle-lane3")
    verify(dict(prior["controller"], path=str(lane3 / "scripts/bg1535_run.py")))
    plant, null = (parse(cases[label]["packet"]["path"]) for label in (P3, SHUFFLE))
    assert plant.crib == null.crib and plant.ciphertext != null.ciphertext
    for crib, left, right in zip(plant.crib, plant.ciphertext, null.ciphertext, strict=True):
        known = crib.index(None)
        assert left[:known] == right[:known] and Counter(left[known:]) == Counter(right[known:])

    fields = {field: prior[field] for field in ("cases", "solver", "tables", "runtime",
                                               "numpy_version", "C1", "controller", "matched_shuffle")}
    checkpoint("INPUTS", status="PASS", step1541=pin(PRIOR / "INPUTS.json"),
               manifest=pin(source_manifest), **fields)
    return cases


def succeeded(timing):
    return timing["returncode"] == 0 and timing["watchdog"] is None and timing["max_threads"] <= 1


def output(name, suffix=".json"):
    return read((WORK / "outputs" / name).with_suffix(suffix))


def diverged(a, b):
    return next((i for i, (left, right) in enumerate(zip(a, b), 1) if left != right), None)


def check_diversifier(roots, deadline):
    timings = {}
    for offset in range(0, len(VARIANTS), 2):
        variants = VARIANTS[offset:offset + 2]
        jobs = []
        for seed in variants:
            name = f"toy-D1-{seed}"
            previous = (WORK / "outputs" / name).with_suffix(".timing.json")
            if previous.exists() and succeeded(read(previous)):
                timings[name] = read(previous)
            else:
                jobs.append(worker(name, 60, "toys", "D1", seed))
        if jobs:
            timings.update(supervise(jobs, deadline, "STAGE0"))
    probes = [("plain", 15401), *(("D1", seed) for seed in VARIANTS[:2])]
    for offset in range(0, len(probes), 2):
        jobs = []
        for mode, seed in probes[offset:offset + 2]:
            name = f"probe-counter-{mode}-{seed}"
            previous = (WORK / "outputs" / name).with_suffix(".timing.json")
            if previous.exists() and succeeded(read(previous)):
                timings[name] = read(previous)
            else:
                jobs.append(worker(name, 360, "search", mode, seed, roots[EN400], 16))
        if jobs:
            timings.update(supervise(jobs, deadline, "STAGE0"))

    results = []
    for mode, seed in probes:
        name = f"probe-counter-{mode}-{seed}"
        timing = timings[name]
        row = dict(mode=mode, seed=seed, timing=timing, trace=[], randec=[])
        if succeeded(timing):
            row.update(trace=output(name, ".trace.json"), randec=output(name, ".randec.json"),
                       phases=output(name, ".phases.json"), cnf=output(name)["initial_cnf"])
        results.append(row)
    plain, *variants = results
    prior_trace = ROOT / "results/seedport29_1540_20261121/STAGE0.json"
    history = read(prior_trace)["seed_checks"]["15401"]
    baseline = bool(len(plain["trace"]) == 16 and plain["trace"] == history["trajectory"][:16]
                    and plain["cnf"] == history["initial_cnf"]
                    and all(row["decisions"] == 0 for row in plain["randec"]))
    phase_ref = read(PRIOR / "DIVERSIFIERS.json")["baseline"]["phases"]
    same_hints = all(len(row["trace"]) == 16 and row["cnf"] == plain["cnf"]
                     and row["phases"]["native_sha256"] == phase_ref["native_sha256"]
                     and row["phases"]["count"] == 705
                     and row["phases"]["native_options"]["lucky"] == 0
                     and row["phases"]["native_options"]["shuffle"] == 0
                     and row["phases"]["native_options"]["forcephase"] == 0 for row in results)
    differences = [diverged(plain["trace"], row["trace"]) for row in variants]
    differences.append(diverged(*(row["trace"] for row in variants)))
    fired = []
    for row in variants:
        decisions = [0, *(entry["decisions"] for entry in row["randec"])]
        calls = [i for i, (a, b) in enumerate(zip(decisions, decisions[1:]), 1) if a < b]
        fired.append(calls)
        row["calls_with_random_decisions"] = calls
    configured = all(row.get("phases", {}).get("native_options", {}).items() >=
                     dict(D1, seed=row["seed"]).items() for row in variants)
    toys = {}
    for seed in VARIANTS:
        name = f"toy-D1-{seed}"
        timing = timings[name]
        toys[seed] = dict(timing=timing, result=output(name) if succeeded(timing) else {})
    toy_pass = all(len(row["result"].get("cases", [])) == 10 for row in toys.values())
    all_calls_fired = all(len(calls) == 16 for calls in fired)
    passed = bool(baseline and same_hints and all(differences) and all_calls_fired
                  and configured and toy_pass)
    checkpoint("DIVERSIFIER", status="PASS" if passed else "FAILED", chosen="D1" if passed else None,
               matches_1540=baseline, reference=pin(prior_trace), same_705_signed_hints=same_hints,
               first_divergence_vs_plain_and_each_other=differences, probes=results, toys=toys,
               all_probe_calls_fired=all_calls_fired)
    return passed


def archived_certificate(roots):
    old = read(BG / "400-EN1.json")
    raw = verify(old["raw"])
    local = verify(read(PRIOR / "STAGE0.json")["archived_certificate"]["local_copy"])
    assert local["sha256"] == raw["sha256"]
    certificate = read(raw["path"])["certificates"][0]
    case = parse(roots[EN400]["packet"]["path"])
    key = certificate["witness"]
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    flat = replay(case.packet(), key)
    assert len(flat) == 1027 and text_hash(key["plaintext"]) == certificate["text_sha256"]
    assert certificate["text_sha256"] == old["certificate_hashes"][0]
    return dict(raw=raw, local_copy=local, first_certificate_seconds=old["first_certificate_seconds"],
                exact_messages=9, text_sha256=certificate["text_sha256"])


def check_keys(roots, deadline):
    wrong = verify(read(PRIOR / "STAGE0.json")["wrong_row"])
    panel = (EN391, EN400, P1, P3, P4)
    prior_manifest = read(ROOT / "results/seedport29_1540_20261121/INPUTS.json")["cases"]
    checks = {}
    for offset in range(0, len(panel), 2):
        labels = panel[offset:offset + 2]
        jobs = []
        for label in labels:
            spec = roots[label]
            assert verify(spec["answer"]) == prior_manifest[label]["answer"]
            name = f"check-{label}"
            previous = (WORK / "outputs" / name).with_suffix(".timing.json")
            if previous.exists() and succeeded(read(previous)):
                timing = read(previous)
                checks[label] = dict(timing=timing, result=output(name))
                continue
            if previous.exists():
                name += "-retry"
            cap = min(500, int(deadline - awake() - 8))
            extra = [wrong["path"]] if label == EN391 else []
            jobs.append(worker(name, cap, "check", "D1", VARIANTS[0], spec, *extra))
        if jobs:
            timings = supervise(jobs, deadline, "STAGE0")
            for label in labels:
                if label not in checks:
                    name = next(job for job in timings if job.startswith(f"check-{label}"))
                    timing = timings[name]
                    checks[label] = dict(timing=timing, result=output(name) if succeeded(timing) else {})
        checkpoint("KEY_CHECKS", status="IN_PROGRESS", controls=checks)
    good = all(row["result"].get("supplied_key") == "SAT" for row in checks.values())
    good = good and checks[EN391]["result"].get("wrong_row", {}).get("status") == "UNSAT"
    checkpoint("KEY_CHECKS", status="PASS" if good else "FAILED", controls=checks, wrong_row=wrong)
    return good


def stage0():
    deadline = begin("STAGE0")
    roots = verify_inputs()
    if not check_diversifier(roots, deadline):
        checkpoint("STAGE0", status="DIVERSIFIER_FAILED")
        return False
    replayed = archived_certificate(roots)
    checkpoint("ARCHIVE_REPLAY", status="PASS", **replayed)
    good = check_keys(roots, deadline)
    checkpoint("STAGE0", status="PASS" if good else "KEY_CHECK_FAILED", chosen="D1")
    return good


if __name__ == "__main__":
    configure()
    sys.exit(0 if stage0() else 1)
