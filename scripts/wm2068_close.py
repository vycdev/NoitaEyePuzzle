"""Summarize the sealed pilot, retain its artifacts and fold received ledger rows."""

import argparse
from collections import Counter
import re
import shutil

from wm2068_build import OUT, ROOT, START, WORK, awake, checkpoint, environment, pin, read, verify, write
from wm2068_sheets import DEV_LABELS

NOTE = ROOT / "notes/WINDOWMOVE_20261129.md"
LEDGER = ROOT / "notes/IDEAS.md"
PENDING = LEDGER.parent / "pending"
BEGIN = "<!-- Step 2068 daily entry -->"
END_ENTRY = "<!-- End step 2068 daily entry -->"


def fold_pending():
    ledger = LEDGER.read_text()
    folded = []
    for path in sorted(PENDING.glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        row = path.read_text().strip()
        row = row.replace("(../../results/", "(../results/").replace("(../notes/", "(")
        row = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", row)
        if spec["sha256"] not in ledger:
            ledger += f"\n\n<!-- Folded in step 2068 · {spec['path']} · {spec['sha256']} -->\n\n{row}\n"
        folded.append(spec)
        path.unlink()
    if folded:
        LEDGER.write_text(ledger)
    previous = read(OUT / "LEDGER_FOLD.json") or {"folded": []}
    if folded or not previous["folded"]:
        write(OUT / "LEDGER_FOLD.json", dict(folded=[*previous["folded"], *folded]))
    print("Folded pending rows", len(folded), flush=True)


def retain():
    files = [p for p in sorted(WORK.rglob("*")) if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    deleted = 0
    temp = WORK / "tmp"
    if size > 1 << 30 and temp.is_dir():
        deleted = sum(p.stat().st_size for p in files if p.is_relative_to(temp))
        shutil.rmtree(temp)
        files = [p for p in files if not p.is_relative_to(temp)]
    checkpoint("RETAINED", status="KEPT", total_ignored_bytes=size - deleted,
               deleted_scratch_bytes=deleted, generated=[pin(p) for p in files])


def summarize():
    assert awake() < START["uptime_s"] + START["hard_awake_s"], "Hard awake limit"
    checkpoint("CLOSEOUT_START", status="RUNNING")
    stage = read(OUT / "STAGE1.json")
    assert stage and len(stage["rows"]) == 19
    rows = stage["rows"]
    a, b = stage["reads"]["A"], stage["reads"]["B"]
    controls = read(OUT / "CONTROL_AUDIT.json")
    assert controls is not None
    diagnostic = read(OUT / "STAGE1B.json")
    assert diagnostic is not None and stage["status"] == "FAIL"
    assert not (OUT / "P12.json").exists()
    checkpoint("STAGE2", status="GATED", reason="Pilot reads and the control comparison fell below the required bar.")
    extension = checkpoint("STAGE3", status="GATED", reason="P12 did not run.")
    pilot_control_rows = [(name, row) for name, row in sorted(rows.items()) if row["role"] in ("shift", "W4")]
    controls_legal = sum(r["any_physical_key"] for _, r in pilot_control_rows)
    all_controls = stage["control_pass"] and controls["status"] == "PASS"
    gate_text = "P12 stayed closed."
    stage3_text = "Stage 3 stayed closed."
    tracked = dict(date="2026-11-29", step=2068, solver="wm2068-v1",
                   supplied="Unit advance, space site, 246 copy ties. Exact starting deck on A and sixteen "
                            "unmarked scrambled cards on B. Space move and size withheld.",
                   known_letters=0, reads_A=a, reads_B=b, pilot_controls_legal=controls_legal,
                   pilot_control_rule_pass=all_controls, pilot_cpu_s=stage["cpu_s"], pilot_cpu_cap=600,
                   workers=2, awake_cap_s=12600, p12="GATED", stage3=extension["status"])
    write(OUT / "TRACKED_ROW.json", tracked)

    if a or b:
        opening = (f"**The solver read {a}/8 practice puzzles with the exact deck and {b}/8 with sixteen wrong cards.**")
    else:
        opening = "**The tied windows did not produce a qualifying practice read.**"
    threshold = "The sixteen-error rung needed five reads and the control comparison had to pass."
    report = [
        "# Window-seeded space move · Step 2068", "", f"{opening} {threshold} {gate_text} {stage3_text}", "",
        "| Date | Step | Solver and supplied pieces | Known letters | Result | Budget |",
        "| --- | ---: | --- | ---: | --- | --- |",
        f"| 2026-11-29 | 2068 | wm2068-v1, space site and copy ties, exact deck A or 16 unmarked errors B | 0 | "
        f"A {a}/8, B {b}/8. {gate_text} | 600 CPU s per pilot run, {stage['cpu_s']:.3f} CPU s total, "
        "2 workers, 12,600 awake s cap. |", "",
        "Stage 0 matched every rebuilt binary to the archive, including em2064-v1 at `6b4c887a7` "
        "and br2061-v1 at `00432cfdf`. The archived score was 62 and the corrected and exhaustive "
        "scores were both 64. An exhaustive toy check matched all 45 neighboring scores. "
        "All 72 planted bodies independently re-encrypted, covering 8,216 characters. "
        "All 246 retained unequal-clock ties held on every sheet. "
        "The geometry uses trimmed spans inside the longer published windows. "
        "The standalone frozen repair and its embedded call also matched on the sixteen-error English read "
        "after removing only CPU timings. "
        "[Build and toy checks](../results/windowmove_2068_20261129/INTAKE_BUILD.json) · "
        "[Practice checks](../results/windowmove_2068_20261129/STAGE0.json)", "",
        "The seed search traced mismatched tie endpoints backward through the candidate's space events and "
        "voted for edits that could bring them together. It ranked widths 8–16 by tied-site agreement "
        "and exact whole-message score S, which counts unexplained reads and space-rule penalties. "
        "Move edits kept widths in that bracket. One move edit alternated with 12 CPU-second calls to the frozen "
        "K24 deck repair across twelve ranked starts. Both rungs allowed repair to change the starting deck. "
        "Each final score is the lowest reached across its starts. A qualifying read needed all ties, exact replay of "
        "nine bodies and at least 1,007 named characters matching the plant. "
        "[Settings](../results/windowmove_2068_20261129/STAGE1_PLAN.json)", "",
        "| Sheet / moved cards | A seed edits | A final S and wrong cards | A correct chars | B seed edits | "
        "B final S and wrong cards | B correct chars |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name in DEV_LABELS:
        x, y = rows[f"A-{name}"], rows[f"B-{name}"]
        report.append(f"| {name} / {x['planted_support']} | {x['seed_distance']} | {x['final_S']} / {x['final_wrong']} | "
                      f"{x['correct'] if x['correct'] is not None else '—'} | {y['seed_distance']} | "
                      f"{y['final_S']} / {y['final_wrong']} | {y['correct'] if y['correct'] is not None else '—'} |")
    control_pairs = ", ".join(
        f"{name} {row['seed_distance']}/{row['random_median']:g}" for name, row in pilot_control_rows
    )
    report.extend(["",
                   f"Control seed edits against random medians were {control_pairs}. "
                   f"The W4 seed also took {controls['observed']} edits to the actual W4 space row against a random median "
                   f"of {controls['random_median']:g}. The English shifted seed and W4 seed were closer than their "
                   f"random medians. The controls emitted {controls_legal} physical keys. "
                   "[Sealed scores and comparisons](../results/windowmove_2068_20261129/STAGE1.json) · "
                   "[W4 check](../results/windowmove_2068_20261129/CONTROL_AUDIT.json)", ""])
    if diagnostic:
        wall = Counter(item["outcome"] for name, item in diagnostic["rows"].items() if name.startswith("B-"))

        proof_b = [diagnostic["rows"][f"B-{name}"]["conditional_edge_proofs"] for name in DEV_LABELS]
        early_added = ", ".join(str(len(row["added_by_ties_with_early_spaces"])) for row in proof_b)
        nearest = min(item["nearest_menu_seed"] for tag, item in diagnostic["rows"].items()
                      if tag.startswith("B-") and item["outcome"] == "SEED")
        report.extend([
            f"At sixteen errors, {wall['SEED']} failures had a primary seed more than eight edits away and "
            f"{wall['DESCENT']} stalled after a seed within eight edits. Even the best of the twelve starting moves "
            f"was at least {nearest} edits away on each seed failure. With the planted support and space clocks "
            "given for diagnosis, the copy ties alone forced all 10–14 active move edges on every exact-deck sheet "
            "and zero with sixteen unmarked errors. Adding up to four early space emissions per body made the ties "
            f"contribute {early_added} edges beyond those emissions alone on B, in sheet order. "
            "Using all space emissions forced every active edge on both rungs without the copy ties. "
            "The four-emission comparison was added after the full-emission check. "
            "[Per-sheet edge and replay proofs](../results/windowmove_2068_20261129/STAGE1B.json)", "",
        ])
    report.extend([
        f"The UTC start was {START['utc']}. The pilot sealed after "
        f"{read(OUT / 'STAGE1_SEAL.json')['awake_s']:.1f} awake seconds. "
        "The retained files include the builds, sheet generator, public source copies, synthetic inputs, "
        "evaluator answers and final moves. The gated fresh sheets were never drawn. "
        "The run used published coordinates and synthetic glyphs. "
        "[Retention](../results/windowmove_2068_20261129/RETAINED.json) · "
        "[Reproduction](../results/windowmove_2068_20261129/REPRODUCE.md)", "",
        "NEXT: Test whether opening paths and copy ties can recover reliable space clocks with "
        "sixteen unmarked wrong cards and the move support supplied.", "",
    ])
    NOTE.write_text("\n".join(report))
    retain()
    daily = [
        BEGIN, "", "## Daily summary on November 29, 2026 UTC for step 2068", "",
        "We tested whether repeated passages reveal how the cards move when the text reaches a space.",
        f"With every card in its right place, the solver read {a} of eight practice puzzles.",
        f"It read {b} of eight when sixteen cards started in the wrong places.",
        f"The wrong-clock and different-move examples yielded {controls_legal} complete readings of all nine messages.",
        "The result kept the fresh test closed, and the original puzzle stayed untouched.", "",
        "| Step / tier | Hypothesis | Test | Result |",
        "| --- | --- | --- | --- |",
        f"| 2068 / 1 / window-seeded space move | Repeated passages give a usable seed for the hidden space move "
        "with sixteen wrong cards. | Eight bilingual practice sheets at both deck rungs, two wrong-clock controls "
        f"and W4. | **PILOT FAIL.** A {a}/8, B {b}/8. "
        f"{gate_text} [Report](WINDOWMOVE_20261129.md) |", "",
        "| Date | Step | Solver and version | Known letters | Result | Budget |",
        "| --- | --- | --- | --- | --- | --- |",
        "| 2026-11-29 | 2068 | wm2068-v1, site and 246 ties supplied, exact deck or 16 unmarked errors | 0 | "
        f"A {a}/8, B {b}/8. {gate_text} [Tracked row](../results/windowmove_2068_20261129/TRACKED_ROW.json) | "
        f"{stage['cpu_s']:.3f} CPU s across the pilot, 600 CPU s per run, 2 workers. |", "",
        END_ENTRY, "",
    ]
    old = LEDGER.read_text()
    if BEGIN in old:
        old = old.split(END_ENTRY, 1)[1].lstrip()
    LEDGER.write_text("\n".join(daily) + "\n" + old)
    fold_pending()
    checkpoint("CLOSEOUT", status="COMPLETE", tracked=pin(OUT / "TRACKED_ROW.json"), note=pin(NOTE),
               retained=pin(OUT / "RETAINED.json"))


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("summarize", "fold"))
    args = parser.parse_args()
    (summarize if args.stage == "summarize" else fold_pending)()
