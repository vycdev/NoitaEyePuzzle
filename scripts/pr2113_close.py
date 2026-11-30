"""Record P37 results and retain replay artifacts within the lane's workspace."""

from argparse import ArgumentParser
from pathlib import Path

from ft1578_runtime import ROOT, awake, environment, pin, read, verify
from pr2113_p37 import OUT, OUTPUTS, PROGRESS, START, WORK, checkpoint, hard_deadline


REPORT = ROOT / "notes/P37RUN_20261130.md"
PENDING = ROOT / "notes/pending/step2113_IDEAS_ROWS.md"
LINKS = "../results/p37run_2113_20261130"
GIB = 1 << 30


def retention():
    """Hash any unusually large work file before removing it."""
    files = []
    removed = []
    for path in sorted(WORK.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if path.stat().st_size > GIB:
            assert path.name not in ("result.json", "sealed.json", "witness.json", "witnesses.json")
            removed.append(pin(path))
            path.unlink()
        else:
            files.append(pin(path))
    engine_discarded = []
    if seals := read(OUTPUTS):
        for tag, seal in seals["outputs"].items():
            result = read(ROOT / verify(seal["output"])["path"])
            for size, proof in result["proofs"].items():
                for index, round_ in enumerate(proof.get("rounds", ()), 1):
                    if round_.get("trace_bytes", 0) >= GIB:
                        certificate = proof.get("certificate") if index == len(proof["rounds"]) else None
                        engine_discarded.append(dict(packet=tag, size=int(size), round=index,
                                                     bytes=round_["trace_bytes"],
                                                     verdict=proof["status"],
                                                     sha256=certificate["lrat"]["sha256"] if certificate else None))
    return checkpoint(OUT / "RETAINED.json", status="RECORDED", files=files, removed_over_1_gib=removed,
                      engine_discarded_traces_over_1_gib=engine_discarded,
                      retained_local_bytes=sum(spec["bytes"] for spec in files),
                      sealed_outputs=sum(Path(spec["path"]).name == "result.json"
                                         and "/solver/" in spec["path"] for spec in files),
                      small_checked_lrat_proofs=sum(Path(spec["path"]).suffix == ".lrat" for spec in files))


def grading_lines(grade):
    label = {"PASS": "PASSED", "FAIL": "FAILED"}[grade["status"]]
    reads, controls = grade["reads"], grade["keyless_controls"]
    summary = (f"P37 {label.lower()} with {reads}/4 planted reads "
               f"and {controls}/3 fully proved controls.")
    lines = [f"**P37 {label}.** {reads}/4 planted sheets met the 1,007-character threshold, "
             f"and {controls}/3 controls had checked proofs at all nine sizes.",
             "",
             "| Sheet | Verdict | Correct / 1,027 | Chosen size | True size | Exact bodies | CPU s |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]

    def show(value):
        return "—" if value is None else str(value)

    for row in grade["rows_in_opaque_order"]:
        lines.append(f"| {row['sheet']} | {row['verdict']} | {show(row['correct'])} | "
                     f"{show(row['chosen_size'])} | {show(row['true_size'])} | "
                     f"{row['exact_reencrypted_bodies']} | {row['cpu_s']:,.2f} |")
    lines += ["", f"Total charged solver CPU was **{grade['total_cpu_s']:,.2f} seconds**.", "",
              "| Control | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    codes = {"KEYLESS": "K", "WITNESS": "W", "OPEN": "O"}
    for row in grade["rows_in_opaque_order"]:
        if row["role"] == "control":
            sizes = " | ".join(codes[row["per_size"][str(size)]["status"]] for size in range(8, 17))
            lines.append(f"| {row['sheet']} | {sizes} |")
    lines += ["", "K indicates an independently verified LRAT proof. W indicates a legal whole-sheet "
              "witness. O indicates an unresolved size with no completed proof.",
              f"[Grading and per-size proof receipts]({LINKS}/STAGE2.json)", ""]
    overruns = grade["proof_allocations_overrun_by_more_than_1_cpu_s"]
    if overruns:
        peak = max(overruns, key=lambda row: row["charged_cpu_s"] - row["allocated_cpu_s"])
        lines.append(f"The frozen proof watchdog overshot {len(overruns)} per-size allocations by more than "
                     f"one CPU second. The largest overrun was {peak['sheet']} at size {peak['size']}, "
                     f"charged {peak['charged_cpu_s']:,.2f} CPU seconds against "
                     f"{peak['allocated_cpu_s']:,.2f} allocated, with verdict {peak['status']}.")
    for row in grade["rows_in_opaque_order"]:
        if row["sheet"] in grade["sheets_over_combined_cap"]:
            lines.append(f"{row['sheet']} used {row['cpu_s']:,.2f} CPU seconds in total against the "
                         "configured 7,135-second cap.")
    if grade["status"] == "FAIL":
        failed = []
        if not grade["plant_requirement_met"]:
            failed.append("planted read threshold")
        if not grade["control_requirement_met"]:
            failed.append("control proof requirement")
        lines.append(f"The {' and '.join(failed)} failed. The Eye crib screen remains gated.")
        if grade["plant_requirement_met"]:
            next_task = "Investigate the unresolved control sizes on a new synthetic pilot."
        else:
            next_task = "Test supplied-size recovery at sizes 8 and 12 on fresh English synthetic sheets."
        status = "GATE FAIL"
    else:
        stage3 = read(OUT / "STAGE3.json")
        if stage3 and stage3["status"] == "PASS":
            lines.append("The resumable Eye crib-screen runner reproduced the frozen verdict on one "
                         "synthetic sheet. The frozen plan projects 11.89–14.11 ideal wall hours with two workers. "
                         f"[Runner freeze]({LINKS}/EYE_RUNNER_FREEZE.json)")
            next_task = "Start the frozen Eye crib screen and checkpoint the first block under the authorized settings."
        else:
            detail = stage3["reason"] if stage3 else "the awake window ended before validation"
            lines.append(f"The runner remains unfinished because {detail}.")
            next_task = "Finish and verify the resumable Eye crib-screen runner on the selected synthetic sheet."
        status = "GATE PASS"
    return lines, summary, status, next_task


def incomplete_lines(progress):
    entries = progress.get("finished", {})
    cpu = sum(row["reader_cpu_s"] + row["proof_cpu_s"] for row in entries.values())
    progress_path = PROGRESS if PROGRESS.exists() else OUT / "STAGE0.json"
    pending = [tag for tag in progress.get("opaque_order", []) if tag not in entries]
    detail = progress.get("errors") or (
        [progress["error"]] if "error" in progress else ["the measured awake budget ended"])
    lines = [f"**P37 INCOMPLETE.** {len(entries)}/7 opaque sheets finished and were hashed.",
             "",
             "| Packet | Status | Charged CPU s |",
             "| --- | --- | ---: |"]
    for tag in progress.get("opaque_order", []):
        row = entries.get(tag)
        if row:
            lines.append(f"| {tag} | Finished and sealed | {row['reader_cpu_s'] + row['proof_cpu_s']:,.2f} |")
        else:
            lines.append(f"| {tag} | Pending | — |")
    partial = sum(row.get("reader_cpu_s", 0) + row.get("proof_cpu_s", 0)
                  for row in progress.get("interrupted", []))
    lines += ["", f"Finished sheets used **{cpu:,.2f} CPU seconds**. "
              f"Interrupted attempts recorded **{partial:,.2f} CPU seconds**.",
              " ".join(message.rstrip(".") + "." for message in detail),
              f"The evaluator remains sealed. [Checkpoint]({LINKS}/{progress_path.name})"]
    summary = (f"The frozen run finished and sealed {len(entries)}/7 opaque sheets. "
               "The evaluator remains closed, so the read count and control grades are pending.")
    next_task = ("Resume the pending P37 packets in the frozen order and grade the seven committed output hashes."
                 if pending else "Resolve the recorded P37 precheck failure before launching any packet.")
    return lines, summary, "INCOMPLETE", next_task


def close():
    assert awake() < hard_deadline()
    grade = read(OUT / "STAGE2.json")
    progress = read(PROGRESS) or read(OUT / "STAGE0.json")
    assert grade or progress["status"] in ("INCOMPLETE", "STOPPED")
    kept = retention()
    lines, summary, status, next_task = grading_lines(grade) if grade else incomplete_lines(progress)
    start = read(START)
    lines += [
        "", "The run used synthetic sheets only. The original Eye glyphs stayed unopened.",
        f"The awake clock started at {start['utc']}. The initial verifier also checked a historical "
        "calibration source pin and stopped. The required P37 pin matched. The verifier was corrected "
        "before launching the replay or the seven packets.",
        f"[Precheck]({LINKS}/STAGE0.json) · [Scope correction]({LINKS}/STAGE0_SCOPE_CORRECTION.json)", "",
        f"Kept {kept['retained_local_bytes'] / (1 << 20):,.2f} MiB locally for sealed outputs, replay receipts "
        f"and {kept['small_checked_lrat_proofs']} small checked LRAT traces. The frozen engine removes temporary "
        "formulas and oversized traces. Checked proofs carry hashes of both the formula and trace.",
        f"[Local file manifest]({LINKS}/RETAINED.json)", "",
    ]
    unchecked = [row for row in kept["engine_discarded_traces_over_1_gib"] if row["sha256"] is None]
    for row in unchecked:
        lines += [f"The frozen engine discarded one unchecked size-{row['size']} trace at "
                  f"{row['bytes'] / GIB:.2f} GiB after recording its byte count. Its hash is unavailable.", ""]
    if OUTPUTS.exists():
        lines += [f"[Output seal]({LINKS}/P37_OUTPUTS.json)", ""]
    elif PROGRESS.exists():
        lines += ["An authorized continuation can run `~/eyeloop/venv/bin/python -B "
                  "scripts/pr2113_p37.py run --resume-awake-seconds 14400` from this checkout.", ""]
    lines += [f"NEXT: {next_task}", ""]
    REPORT.write_text("# P37 sealed Separator16 crib gate\n\n" + "\n".join(lines))
    if grade:
        if grade["reads"]:
            text = f"The fixed reader recovered {grade['reads']}/4 planted sheets at the required accuracy."
        else:
            text = "The fixed reader recovered no planted sheet at the required accuracy."
        summary = f"{text} The independent proof checker cleared every move size on {grade['keyless_controls']}/3 controls."
    PENDING.write_text(f"""# Step 2113 pending Tier 1 rows

{summary}

| Date | Step | Solver | Family and setting | Known cells per body | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-30 | 2113 | Composed js2005-v1 portfolio plus pc2106 successor proofs | Separator16, move sizes 8–16 withheld | 30 | {status}. {summary} | 7,135 CPU s per sheet |

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2113 / crib drag | 1 | The frozen composition reads at least three fresh plants and proves all three controls keyless. | Run sealed P37 with four plants and the W4, glyph-shuffle and tree-shuffle controls. | **{status}.** {summary} [Report](../P37RUN_20261130.md) |
""")
    print(summary, flush=True)
    print(f"NEXT: {next_task}", flush=True)


if __name__ == "__main__":
    ArgumentParser(description=__doc__).parse_args()
    environment(WORK / "tmp")
    close()
