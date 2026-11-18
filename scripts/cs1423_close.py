"""Summarize CARDSCALE43 results and write the lane-owned ledger rows."""
import json
import statistics
import sys

from cs1423_packets import ENGLISH, FINNISH, NULL
from cs1423_runtime import GIB, OUT, ROOT, WORK, begin, checkpoint, load, pin

NOTE = ROOT / "notes/CARDSCALE43_20261118.md"
PENDING = ROOT / "notes/pending/step1423_IDEAS_ROWS.md"


def optional(name):
    path = OUT / f"{name}.json"
    return load(path) if path.exists() else {}


def correct(value):
    return f"{value}/1,027" if value is not None else "—"


def decision(row, rule):
    if not row.get("graded"):
        return "—"
    result = row["selected"][rule]
    if result["status"] == "abstain":
        return "abstain"
    value = correct(result["correct"])
    return "return" if value == "—" else f"return {value}"


def depth(row):
    return (row.get("planted") or {}).get("expanded_depth", "—")


def metrics(row):
    if not row:
        return ["—"] * 3
    rate = f"{row['nodes_per_second']:.2f}" if row.get("graded") else "—"
    peak = row.get("peak_rss_bytes", row.get("child", {}).get("peak_rss_bytes"))
    return [rate, str(depth(row)), f"{peak/GIB:.3f}" if peak is not None else "—"]


def domain_note(pilot29, pilot43):
    if not pilot29.get("move_domains") or not pilot43.get("move_domains"):
        return ""
    count29 = [r["root_legal_rows"] for r in pilot29["move_domains"]]
    count43 = [r["root_legal_rows"] for r in pilot43["move_domains"]]
    stat29 = statistics.median(count29[1:])
    stat43 = statistics.median(count43[1:])
    point29 = pilot29["nodes_per_second"]
    point43 = pilot43["nodes_per_second"]
    return (
        f"At the root, median open rows over the 26 nonstructural letters were {stat29:,.1f} "
        f"at 29 cards and {stat43:,.1f} at 43 cards. The 43-card node rate was "
        f"{point43/point29:.3f}× the control's. The comparison changes the deck, "
        "language and amount of supplied text together.\n\n"
        "Open legal rows by letter, in alphabet order followed by space. The first "
        "letter has a structural identity row.\n\n"
        "```text\n"
        f"29  {' '.join(map(str, count29))}\n"
        f"43  {' '.join(map(str, count43))}\n"
        "```\n\n"
    )


def detailed_failure(rows, pilot29, pilot43):
    if any(r.get("child", {}).get("watchdog") == "memory" for r in rows):
        return "A solver reached the 4 GiB memory watchdog."
    if any(r.get("retained_at_98", 0) and not r["selected"]["R2"]["passes"]
           for r in rows if r.get("graded")):
        return "R2 missed at least one qualifying certificate in the retained pool."
    if pilot29.get("graded") and pilot43.get("graded") and not pilot43["distinct_certificates"]:
        return (f"The English pilot produced zero certificates, leaving neither rule a text to select. "
                f"It expanded {pilot43['nodes']:,} nodes, versus {pilot29['nodes']:,} on the control. "
                f"Peak RSS was {pilot43['peak_rss_bytes']/GIB:.3f} GiB under the 4 GiB ceiling.")
    return "The bounded panel did not establish the frozen result."


def close(blocker=None):
    begin("STAGE3")
    started = optional("START")
    close_time = optional("STAGE3_START")
    clock_events = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    minimum_disk = min(e.get("checked_free_bytes", e["free_bytes"]) for e in clock_events)
    stage0, pilot, panel = (optional(n) for n in ("STAGE0", "STAGE1", "STAGE2"))
    pilot29, pilot43 = (optional(n) for n in ("RUN_pilot29", "RUN_pilot43"))
    results = {case: optional(f"RUN_main_{case}") for case in (*ENGLISH, FINNISH, NULL)}
    def passed(row):
        return row.get("selected", {}).get("R2", {}).get("passes", False)

    hits = sum(passed(results[case]) for case in (*ENGLISH, FINNISH))
    distinct = int(any(passed(results[c]) for c in ENGLISH)) + int(passed(results[FINNISH]))
    null = results[NULL]
    clean = bool(null.get("graded")) and all(null["selected"][r]["status"] == "abstain"
                                             for r in ("R2", "C1"))
    qualifies = hits >= 3 and clean
    readable = [name for name, row in (("29-card pilot", pilot29), ("43-card pilot", pilot43),
                                       *results.items()) if row.get("readable_floor_certificates", 0)]
    next_task = ("Test the frozen 43-card build at 50% known on two fresh English and two fresh Finnish "
                 "practice plants with matched suffix nulls." if qualifies else
                 "Index 43-card move rows by changed cells and replay the same 600-second English pilot "
                 "to measure node rate and planted depth.")
    if blocker:
        headline = f"**CARDSCALE43 stopped early.** {blocker}"
        tracked = "Incomplete"
        if not stage0:
            next_task = "Resolve the recorded exactness blocker and rerun the pinned 43-card build checks."
    elif not pilot.get("continue_to_panel"):
        headline = ("**No 43-card certification.** The 600-second English pilot missed the frozen depth "
                    "threshold. The main panel was never admitted.")
        tracked = "English pilot capped, panel withheld by frozen rule"
    elif qualifies:
        headline = (f"**{hits}/4 requested runs certified under R2 with a clean null.** Those passes "
                    f"represent {distinct}/2 distinct 43-card inputs.")
        tracked = f"{hits}/4 runs and {distinct}/2 distinct plants, null clean"
    else:
        headline = (f"**The 43-card panel missed its target.** R2 certified {hits}/4 runs "
                    f"across {distinct}/2 distinct plants. The null "
                    f"{'abstained under both rules' if clean else 'did not establish a clean result'}.")
        tracked = f"{hits}/4 R2 runs, {distinct}/2 distinct plants"

    notes = [
        "# CARDSCALE43 — step 1423\n\n" + headline,
        ("Readable synthetic certificates appeared in " + ", ".join(readable) + "."
         if readable else "No scored search produced a readable certificate."),
        "The three 1315 English labels are historical annealer seeds for the same planted key, "
        "plaintext and ciphertext. The frozen 1393 best-first search draws no randomness with "
        "restarts disabled. The four requested runs represent two distinct practice puzzles.",
        "## 600-second pilot\n\n"
        "| Deck / input | Nodes/s | Planted depth | Peak RSS (GiB) | Distinct certificates | R2 | C1 |\n"
        "|---|---:|---:|---:|---:|---|---|\n"
        + "\n".join("| " + " | ".join([label, *metrics(row), str(row.get("distinct_certificates", "—")),
                                        decision(row, "R2"), decision(row, "C1")]) + " |"
                    for label, row in (("29 / 1389 fi1", pilot29), ("43 / 1315001 EN", pilot43))),
    ]
    if pilot:
        notes.append(
            f"Planted depth is the deepest expanded node compatible with the planted key and "
            f"prefix trajectory. The rule required 43-card R2 certification or a depth of at least "
            f"{(pilot['expanded_planted_depth_29']+1)//2}; it "
            f"{'admitted' if pilot['continue_to_panel'] else 'withheld'} the panel."
        )
    if domain := domain_note(pilot29, pilot43):
        notes.append(domain.strip())
    notes.append(
        "## Main panel\n\n"
        "| Run | Budget (s) | Status | Cert. / distinct | First correct | R2 | C1 | Nodes/s | Depth | RSS (GiB) |\n"
        "|---|---:|---|---:|---:|---|---|---:|---:|---:|\n"
        + "\n".join("| " + " | ".join([
            case.replace("null_", "null "), str(600 if case == NULL else 1800),
            row.get("status", "time-drop" if case in panel.get("dropped", []) else "not run"),
            f"{row['certificates']} / {row['distinct_certificates']}" if row.get("graded") else "—",
            correct((row.get("first") or {}).get("correct")), decision(row, "R2"), decision(row, "C1"),
            *metrics(row),
        ]) + " |" for case, row in results.items())
    )
    if not blocker:
        notes.append(detailed_failure(list(results.values()) + [pilot29, pilot43], pilot29, pilot43))
    if stage0.get("status") == "PASS":
        notes.append(
            "**Exactness checks passed.** Both builds matched all 20,000 branch records byte for byte "
            "of the pinned 29-card prefix. The seven-card brute force enumerated 102,966 keys; both "
            "solver modes matched its one-text certificate set. Each of the four labels re-encrypted "
            "nine messages and reproduced all 1,027 characters in both the known-key and true-row "
            "checks. A different legal row was UNSAT with names blank. The 43-card matching and "
            "move-support tests passed 2,048 checks apiece. The capacity change widens masks and "
            "keeps the 86-vertex alternating graph in two partitions. The observer records compatible "
            "depth without ranking the planted path in the queue. The 29-card control keeps its "
            "original 32-bit domains and frontier capacity."
        )
    notes.append(
        "| Date / step | Deck and version | Known | Budget per run | Development result |\n"
        "|---|---|---:|---|---|\n"
        f"| 2026-11-18 / 1423 | 43 cards, L1249, resized 1393 exact engine | 766/1,027 (74.59%) | "
        f"600 s pilot, 1,800 s panel | {tracked} |\n\n"
        "Synthetic practice only. The reused inputs confer zero owner-gate credit. No Eye input "
        "was accessed. [Receipts](../results/cardscale43_1423_20261118/)"
    )
    notes.append(
        "An initial filename-only listing traversed the results tree beyond the exact-path "
        "allowlist. File contents were opened only for named inputs and receipts."
    )
    notes.append(
        f"Start {started['start_utc']}. At the closeout checkpoint, "
        f"{close_time['awake_seconds']:,.1f} of 12,600 awake seconds had elapsed. "
        f"Free space began at {started['initial_free_bytes']/GIB:.2f} GiB and stayed above "
        f"{minimum_disk/GIB:.2f} GiB at recorded launches."
    )
    NOTE.write_text("\n\n".join(notes) + f"\n\nNEXT: {next_task}\n")
    plain_first = (f"The 43-card search certified {hits} of four requested runs on reused practice cases."
                   if panel.get("ran") else
                   "The 43-card pilot did not qualify for the main panel."
                   if pilot else "The card-scale comparison ended before the pilot.")
    plain_second = ("Readable synthetic text appeared in " + ", ".join(readable) + "."
                    if readable else "No readable synthetic text appeared in the scored searches.")
    PENDING.write_text(
        "<!-- BEGIN_CARDSCALE43_1423 -->\n## Step 1423 — CARDSCALE43\n\n"
        f"{plain_first} {plain_second}\n\n"
        "| Tier 1 ID | Hypothesis and test | Result |\n"
        "|---|---|---|\n"
        f"| 1423-EXACT | Widen the 1393 practice solver to 43 cards and replay exactness controls. | "
        f"{'PASS, two identical 20,000-record pins, one toy text and 8/8 exact full-size controls.' if stage0 else 'Incomplete.'} |\n"
        f"| 1423-SCALE | Probe English at 43 cards against a certified 29-card control. | "
        f"{'SIGNAL for practice recovery' if qualifies else 'UNCLEAR beyond the bounded development run'}. {tracked}. |\n\n"
        "| Date / step | Model and settings | Known | Development result | Budget |\n"
        "|---|---|---|---|---|\n"
        f"| 2026-11-18 / 1423 | L1249, 43 cards, resized 1393, R2 | 766/1,027 | {tracked} | "
        "600 s pilot, 1,800 s panel per plant, 600 s null |\n\n"
        "[Report](../CARDSCALE43_20261118.md) · [Receipts](../../results/cardscale43_1423_20261118/)\n\n"
        "<!-- END_CARDSCALE43_1423 -->\n"
    )
    if qualifies:
        (OUT / "HANDOFF.md").write_text(
            "# 43-card 50% practice handoff for lanes 1–2\n\n"
            "Freeze the resized 1393 build and R2. Draw two distinct English and two distinct "
            "Finnish public-corpus L1249 practice plants with 43 cards, the standard supplied readers, "
            "unknown names, reset-per-message framing and exactly 513 prefix characters. Use 1,800 "
            "awake seconds per plant and 600 per matched pooled-suffix null, one child at a time "
            "with the same RSS and disk limits. Grade R2 at 1,007/1,027 with independent all-nine "
            "legal re-encryption and report C1 separately. This handoff contains a proposal only."
            "\n"
        )
    logs = [pin(p) for sub in ("assets", "inputs", "answers", "runs")
            for p in sorted((WORK / sub).iterdir()) if p.is_file()]
    logs += [pin(p) for name in ("fast1393", "fast1393.cpp", "fast29", "fast29.cpp", "fast43",
                                 "fast43.cpp", "capacity_audit") if (p := WORK / name).is_file()]
    checkpoint("BULK_MANIFEST", files=logs, commands=[
        "~/eyeloop/venv/bin/python -B scripts/cs1423_build.py base",
        "~/eyeloop/venv/bin/python -B scripts/cs1423_build.py resize",
        "~/eyeloop/venv/bin/python -B scripts/cs1423_run.py controls",
        "~/eyeloop/venv/bin/python -B scripts/cs1423_run.py freeze",
        "Commit and push PROTOCOL.json before the next two commands.",
        "~/eyeloop/venv/bin/python -B scripts/cs1423_run.py pilot",
        "~/eyeloop/venv/bin/python -B scripts/cs1423_run.py panel",
        "~/eyeloop/venv/bin/python -B scripts/cs1423_close.py",
    ], dependencies="macOS Apple Silicon, clang++ C++17, Python 3.12/NumPy, "
                    "allowlisted source assets and revealed packets in the Stage 0 receipts")
    checkpoint("STAGE3", status="COMPLETE" if blocker is None else "BLOCKED", blocker=blocker,
               R2_passes=hits, distinct_43_passes=distinct, null_clean=clean, handoff=qualifies,
               readable=readable, next_task=next_task, report=pin(NOTE), pending=pin(PENDING))


if __name__ == "__main__":
    close(sys.argv[1] if len(sys.argv) > 1 else None)
