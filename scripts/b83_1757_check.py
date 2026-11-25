"""Audit the frozen solver and copy the allowlisted 720-letter practice inputs."""

from pathlib import Path
import subprocess

import s83_1749_checks as frozen_checks
from b83_1757_common import (
    ASSETS, BRACKET, INPUT, LIBRARY, MENU, MISSES, OUT, REGRESSIONS, ROOT, SCRIPT, SHUFFLES, WORK,
    archive_receipt, begin, checkpoint, copied, git, path, pin, publish, read, run_worker, setup,
    validate_dependency, write,
)


def stage0():
    begin(0)
    git("fetch", "origin", "main")
    frozen_checks.checked = validate_dependency
    work_check = read(frozen_checks.PRIOR / "WORK_VERIFY.json")
    frozen_checks.LAUNCHER = validate_dependency(work_check["launcher"])
    rule, native, dependencies = frozen_checks.audit_freeze()
    old_controls, old_receipt, old_commit = archive_receipt(MENU / "STAGE0.json")
    row_report, row_receipt, row_commit = archive_receipt(MENU / "STAGE1.json")
    archive, archive_pin, archive_commit = archive_receipt(BRACKET / "STAGE0.json")
    assert archive["rebuilt"]["sha256"] == native["sha256"] == old_controls["native"]["sha256"]
    assert dependencies == old_controls["verified_dependencies"]
    assert old_controls["status"] == "PASS"
    for spec in (native, archive["rebuilt"]):
        copied(spec, ASSETS / Path(spec["path"]).name)

    previous = ROOT / "results/sealedhidden83_1723_20261124"
    correction = read(previous / "HARD_MEMORY_CORRECTION.json")
    assets = (*read(previous / "FREEZE.json")["assets"].values(), *correction["assets"])
    binary = {Path(spec["path"]).name: copied(spec, ASSETS / Path(spec["path"]).name) for spec in assets}
    (ASSETS / "sh1723_footprint").chmod(0o700)

    grade, grade_pin, grade_commit = archive_receipt(BRACKET / "GRADE.json")
    diagnostic, diag_pin, diag_commit = archive_receipt(BRACKET / "SESSION2_DIAGNOSTICS.json")
    sealed, sealed_pin, sealed_commit = archive_receipt(BRACKET / "SEALED_INPUTS.json")
    opened, opened_pin, opened_commit = archive_receipt(BRACKET / "OPENED_INPUTS.json")
    assert grade["status"] == "DID_NOT_PASS" and diagnostic["status"] == "COMPLETE"
    assert row_report["archived_diagnostics"] == diag_pin and sealed["r_star"] == 720
    cases = {}
    for tag in (*MISSES, *REGRESSIONS, *SHUFFLES):
        decision, spec, commit = archive_receipt(BRACKET / f"DECISION_{tag}.json")
        if tag in grade["cases"]:
            assert commit == grade["decision_commits"][tag]
        if tag in MISSES:
            assert spec == old_controls["cases"][tag]["decision"]
        local = INPUT / tag
        row = cases[tag] = dict(archived_decision=spec, decision_commit=commit, archived_status=decision["status"])
        for field in ("packet", "root"):
            if tag in sealed["inputs"]:
                assert decision[field] == sealed["inputs"][tag][field]
            row[field] = copied(decision[field], local / f"{field}.json")
        packet = read(path(row["packet"]))
        assert packet["n"] == 83 and sum(x is not None for body in packet["crib"] for x in body) == 720
        summary_path = local / "proposal-summary.json"
        row["proposal_summary"] = copied(decision["proposal_summary"], summary_path)
        selected = read(summary_path)["selection"]
        row["selected_start"] = selected["index"]
        row["proposal"] = copied(selected["proposal"], local / "proposal.json")
        row["soft"] = copied(selected["soft"], local / "soft.npz")
        row["archive_prefix_hits"] = selected["hits"]
        if "trace" in selected:
            row["trace"] = copied(selected["trace"], local / "proposal-trace.json")
        # The compact worker snapshots and logs are useful for baseline comparisons.
        row["historical_worker"] = {}
        for phase, trial in decision["trials"].items():
            for field, item in (("output", trial["output"]), ("log", trial["timing"]["log"])):
                if item is not None and (ROOT.with_name("NoitaEyePuzzle") / item["path"]).is_file():
                    row["historical_worker"][f"{phase}.{field}"] = copied(item, local / f"prior-{phase}.{field}")
        if tag in MISSES:
            data = diagnostic["misses"][tag]["true_row_reader"]
            assert data["correct"] == 1027
            assert data["witness"] == old_controls["cases"][tag]["witness"]
            row["truth"] = copied(data["witness"], local / "truth-witness.json")
            row["sealed_answer_commitment"] = sealed["answer_commitments"][tag]
            row["absent"] = [
                item["letter"] for item in row_report["cases"][tag]["details"] if item["v4w_rank"] is None
            ]
        elif tag == "fi0":
            assert grade["cases"][tag]["grade"]["correct"] == 1027
            row["truth"] = copied(decision["witness"], local / "truth-witness.json")
            row["sealed_answer_commitment"] = sealed["answer_commitments"][tag]
        elif tag == "open-en720":
            row["truth"] = copied(opened["answers"]["open-en"], local / "answer.json")
            row["archived_witness"] = copied(decision["witness"], local / "truth-witness.json")

    source = rule["books"]["en0"]["source"]
    local_source = copied(source, INPUT / "known-book.txt")
    write(WORK / "intake.json", dict(cases=cases, footprint_assets=binary, known_book=local_source))
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(SCRIPT / "b83_1757_score.cpp"), "-o", str(LIBRARY)], check=True, timeout=45)

    probes = {str(mib): run_worker(f"probe-{mib}", ["probe"], 20, mib << 20) for mib in (5120, 64)}
    assert probes["5120"]["status"] == "FINISHED" and probes["64"]["status"] == "FOOTPRINT_CAP"
    assert probes["64"]["returncode"] == -9
    assert "128 MiB committed" in (ROOT / probes["5120"]["log"]["path"]).read_text()
    control_path = WORK / "controls.json"
    timing = run_worker("controls", ["controls", control_path], 120)
    assert timing["status"] == "FINISHED", timing
    checkpoint("STAGE0", status="PASS", dependencies=dependencies, v4w_commit=old_controls["freeze_commit"],
               v4w=old_controls["v4w"], native=binary | {"scorer": pin(LIBRARY)}, footprint=probes,
               control_timing=timing, **read(control_path), intake=pin(WORK / "intake.json"),
               cases=cases, archive_pins={commit: spec for spec, commit in (
                   (old_receipt, old_commit), (row_receipt, row_commit), (archive_pin, archive_commit),
                   (grade_pin, grade_commit), (diag_pin, diag_commit), (sealed_pin, sealed_commit),
                   (opened_pin, opened_commit))},
               archive_answer_policy="The graded sealed answers remain mode 000 in lane 1. The pinned replay "
               "witnesses match all 1,027 planted letters by the pushed grades and serve as references.")
    publish("Audit the archived 720-letter cases and site encoding",
            [OUT / "STAGE0_START.json", OUT / "STAGE0.json", *sorted(SCRIPT.glob("b83_1757_*"))])


if __name__ == "__main__":
    setup()
    stage0()
