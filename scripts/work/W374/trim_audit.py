"""Recheck selected sealed proof caps by dependency extraction and forward RUP."""

import argparse
import gzip
import json
import math
import resource
import shutil
import subprocess
from time import perf_counter

from audit374 import eye_inputs
from certify import GEN, RESULTS, ROOT, Meter, body, cpu, metadata, native_check, sha_formula
from framing import digest, read, save
from onehot import clause_set, encode, independent_base, tapes
from search374 import RECEIPT, finish, make_menu, persist

TRIMMER = GEN / "rup_trim"
OUTPUT = RESULTS / "trim_search.json"
AUDIT = RESULTS / "proof_dependencies.json"
EARLY = RESULTS / "proof_dependencies_early.json"


def trim(clauses, top, sealed, stem, limit):
    start = cpu()
    base, proof, short = [GEN / f"{stem}.{suffix}" for suffix in ("cnf", "source.rup", "trimmed.rup")]
    base.write_bytes(f"p cnf {top} {len(clauses)}\n".encode() + body(clauses))
    with gzip.open(sealed, "rb") as source, proof.open("wb") as target:
        shutil.copyfileobj(source, target)
    allowance = limit - (cpu() - start)

    def limit_child():
        seconds = math.floor(allowance)
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds))

    try:
        if allowance < 1:
            return {"status": "UNKNOWN", "reason": "proof extraction allowance"}, None
        try:
            run = subprocess.run([TRIMMER, base, proof, short], text=True, capture_output=True,
                                 preexec_fn=limit_child, timeout=600)
        except subprocess.TimeoutExpired:
            return {"status": "UNKNOWN", "reason": "proof extraction watchdog"}, None
        row = {"status": "UNKNOWN", "cpu_seconds": cpu() - start, "returncode": run.returncode}
        if run.returncode != 0:
            row["reason"] = run.stderr.strip() or "proof extraction allowance"
            return row, None
        if row["cpu_seconds"] > limit:
            row["reason"] = "proof extraction allowance"
            return row, None
        packed = GEN / f"{stem}.trimmed.rup.gz"
        with short.open("rb") as source, packed.open("wb") as target:
            with gzip.GzipFile(filename="", mode="wb", fileobj=target, compresslevel=3, mtime=0) as zipper:
                shutil.copyfileobj(source, zipper)
        row.update(status="DEPENDENCIES", **json.loads(run.stdout))
        return row, packed
    finally:
        base.unlink(missing_ok=True)
        proof.unlink(missing_ok=True)
        short.unlink(missing_ok=True)


def both(clauses, top, original, stem, extract_cap, verify_cap):
    reduced, packed = trim(clauses, top, original, stem, extract_cap)
    result = {"extraction": reduced, "status": "UNKNOWN"}
    if packed is None:
        return result
    verified = native_check(clauses, top, packed, f"{stem}_forward", verify_cap, retain=True)
    if verified["status"] == "UNSAT":
        assert verified["additions"] == reduced["kept_additions"]
        result["status"] = "UNSAT"
    result.update(replay=verified, proof=metadata(packed))
    return result


def qualify(meter, target=AUDIT):
    started = cpu()
    with meter.charge("audit"):
        source = ROOT / "scripts/work/W374/rup_trim.cpp"
        subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", str(source), "-o", str(TRIMMER)],
                       check=True)
        toy = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
        known = both(toy, 2, GEN / "tiny_checker_accept.rup.gz", "trim_tiny_valid", 4, 4)
        bad = both(toy, 2, GEN / "tiny_checker_reject.rup.gz", "trim_tiny_invalid", 4, 4)
        assert known["status"] == "UNSAT" and bad["status"] == "UNKNOWN"
        assert "RUP failure at original addition 1" in bad["extraction"]["reason"]
        control = read(RESULTS / "controls.json")["packets"][0]["shuffles"][0]
        data = read(GEN / "controls_374000.json")["shuffle"]
        rows = tapes(data, 0, 25, independent=True)
        a, n, *_ = encode(rows)
        b, m = independent_base(rows)
        assert n == m and clause_set(a) == clause_set(b)
        assert sha_formula(a) == control["formula_sha256"]
        path = GEN / "shuffle_374100_phase0.rup.gz"
        assert digest(path) == control["proof"]["sha256"]
        plant = both(b, m, path, "trim_control_374100", 30, 30)
        timing = cpu() - started
        report = {"pass": plant["status"] == "UNSAT", "tiny_valid": known, "tiny_invalid": bad,
                  "shuffle_proof": plant, "cpu_seconds": timing}
        save(target, report)
    print("RUP dependencies qualification", report["pass"], round(report["cpu_seconds"], 3), flush=True)
    return report


def early():
    meter = Meter(RESULTS / "early_proof_cpu.json")
    start = cpu()
    assert not EARLY.exists()
    report = read(RECEIPT)
    row = next(r for r in report["records"] if r["cutoff"] == 62 and r["phase"] == 2)
    assert row["status"] == "UNKNOWN" and row["replay"]["reason"] == "proof budget"
    assert row["proof"]["sha256"] == digest(ROOT / row["proof"]["path"])
    audit = qualify(meter, EARLY)
    if audit["pass"]:
        with meter.charge("audit"):
            primary, physical, _ = eye_inputs()
            a, n, *_ = encode(tapes(primary, 2, 62))
            b, m = independent_base(tapes(physical, 2, 62, independent=True))
            assert n == m and clause_set(a) == clause_set(b) and sha_formula(a) == row["formula_sha256"]
            remainder = 135 - (cpu() - start) - 1
            result = both(b, m, ROOT / row["proof"]["path"], "trim_early_raw62_phase2",
                          min(75, remainder * 0.75), min(25, remainder * 0.25))
            audit["candidates"] = [
                {"cutoff": 62, "phase": 2, "formula_sha256": row["formula_sha256"],
                 "source_proof_sha256": row["proof"]["sha256"], "triplets": row["triplets"], **result}
            ]
            audit["cpu_seconds"] = cpu() - start
            save(EARLY, audit)
            print("early dependency audit", result["status"], round(audit["cpu_seconds"], 3), flush=True)


def select(records, lo, hi):
    caps = sorted((r for r in records if r["status"] == "UNKNOWN" and lo < r["cutoff"] < hi
                   and "proof" in r and "replay" in r and (r["cutoff"], r["phase"]) != (62, 2)),
                  key=lambda r: (-r["cutoff"], r["proof"]["bytes"], r["phase"]))
    chosen = []
    for row in caps:
        if all(r["phase"] != row["phase"] for r in chosen):
            chosen.append(row)
        if len(chosen) == 2:
            break
    return chosen


def main():
    report = read(RECEIPT)
    lo, hi = report["last_checked_unsat"], report["first_checked_sat"]
    meter = Meter()
    events_cpu = RESULTS / "events_early_cpu.json"
    if events_cpu.exists():
        spent = read(events_cpu)
        for category in ("search", "audit"):
            meter.add_external("early_events", spent[category], category)
    early_physical = read(EARLY) if EARLY.exists() else None
    if early_physical:
        accounted = read(RESULTS / "early_proof_cpu.json")["audit"]
        meter.add_external_audit("early_proof_dependencies", accounted)
    extra = [{**r, "proof_kind": "trimmed"} for r in (early_physical or {}).get("candidates", [])
             if r["status"] == "UNSAT"]
    for name in ("incremental", "prefix"):
        receipt = RESULTS / f"{name}_audit.json"
        if receipt.exists():
            spent = read(RESULTS / f"{name}_cpu.json")["audit"]
            meter.add_external_audit(f"{name}_proofs", spent)
            extra.extend(r for r in read(receipt)["candidates"] if r["status"] == "UNSAT")
    rows = [*report["records"], *extra]
    independently_closed = {(r["cutoff"], r["phase"]) for r in extra}
    choices = select([r for r in rows if (r["cutoff"], r["phase"]) not in independently_closed], lo, hi)
    if not choices and not extra:
        print("No sealed proof caps can improve the primary interval.", flush=True)
        return
    start = cpu()
    wall = perf_counter()
    if meter.left("audit") < 4:
        print("Independent audit allowance exhausted.", flush=True)
        return
    audit = early_physical or qualify(meter)
    if not audit["pass"]:
        return
    remaining_stage = 300 - (audit["cpu_seconds"] if early_physical else 0)
    with meter.charge("audit"):
        primary, physical, _ = eye_inputs()
        ledger, checked, menu, equivalents, eligible = make_menu(primary, physical)
    audit = {"pass": True, "candidates": []}
    for row in choices:
        left = min(remaining_stage - (cpu() - start), meter.left("audit"))
        if left < 6:
            break
        c, p = row["cutoff"], row["phase"]
        with meter.charge("audit"):
            sealed = ROOT / row["proof"]["path"]
            assert sealed.parent == GEN and digest(sealed) == row["proof"]["sha256"]
            a, n, *_ = encode(ledger[c][p])
            b, m = independent_base(checked[c][p])
            assert n == m and sha_formula(a) == row["formula_sha256"] and clause_set(a) == clause_set(b)
            setup = left - min(remaining_stage - (cpu() - start), meter.left("audit"))
            remaining = left - setup - 2
            result = both(b, m, sealed, f"trim_eye_raw{c:02d}_phase{p}",
                          min(120, remaining * 2 / 3), min(60, remaining / 3))
            observed = {"cutoff": c, "phase": p, "formula_sha256": row["formula_sha256"],
                        "source_proof_sha256": row["proof"]["sha256"], **result}
            audit["candidates"].append(observed)
            if result["status"] == "UNSAT":
                rows.append({**observed, "proof_kind": "trimmed", "triplets": row["triplets"]})
            save(AUDIT, audit)
            print("dependency audit", c, p, result["status"], flush=True)
    output, source = persist(rows, checked, menu, equivalents, eligible, wall, OUTPUT)
    finish(output, source, checked, meter, OUTPUT, "earliest_trimmed")
    audit["cpu_seconds"] = cpu() - start
    save(AUDIT, audit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("early", "remaining"))
    stage = parser.parse_args().stage
    if stage == "early":
        early()
    else:
        main()
