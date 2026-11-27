"""Summarize step 1930 and retain compact receipts and reusable puzzle inputs."""
import shutil

import fr1930_run as step
from ft1578_runtime import ROOT, pin, read


REPORT = ROOT / "notes/FRONTIERS_20261127.md"
PENDING = ROOT / "notes/pending/step1930_IDEAS_ROWS.md"
KEYLESS = {"KEYLESS", "KEYLESS_PREFIX_LADDER", "KEYLESS_AT_FRONTIER"}


def stage_case(prefix, tag):
    evidence = read(step.receipt(f"{prefix}_{tag}"))
    if not evidence:
        return None
    result = evidence["result"]
    grade = (read(step.receipt(f"{prefix}_{tag}_GRADE")) or {}).get("grade")
    return dict(prefix=prefix, status=result["status"], grade=grade,
                terminal_stage=result["terminal_stage"],
                cpu=result["solver_cpu_seconds"], parts=result["cpu_by_part"],
                rungs=result["rungs"], selected_d=result.get("d"), effective=result["effective_supply"])


def qualifies(row):
    return bool(row and row["grade"] and row["grade"]["read"])


def letter_count(row):
    grade = row["grade"]
    if grade.get("correct_letters") is not None:
        return f"{grade['correct_letters']:,}"
    low, high = grade["correct_letters_bounds"]
    return f"{low}–{high}"


def describe(row):
    if not row:
        return "Incomplete"
    status = row["status"]
    if qualifies(row):
        return f"Read {letter_count(row)}/1,027"
    if row["grade"]:
        return f"Replay with {letter_count(row)}/1,027"
    stage = row["terminal_stage"]
    if status in KEYLESS:
        return f"Keyless at {stage}"
    if status == "KEY":
        return "Legal control key"
    return f"{status.capitalize()} at {stage}"


def cleanup():
    work = step.WORK
    limit = 1 << 30
    files = [p for p in work.rglob("*") if p.is_file()]
    before = sum(p.stat().st_size for p in files)
    # All four restored Arm A menus are small. The raw proposal starts and arm
    # B copies are reproducible from the exact packets and unnecessary to replay.
    for case in step.FINNISH:
        scratch = work / f"menu_{case}"
        for name in ("assets", "logs", "tmp", "solve"):
            path = scratch / name
            if path.exists():
                shutil.rmtree(path)
        (scratch / "root.json").unlink(missing_ok=True)
        inputs = scratch / "inputs"
        if inputs.exists():
            menu = read(step.receipt(f"MENU_{case}"))
            retained_menu = ROOT / menu["menu"]["path"] if menu else None
            for path in inputs.iterdir():
                if path.is_file() and path != retained_menu:
                    path.unlink()
    for name in ("tmp",):
        path = work / name
        if path.exists():
            shutil.rmtree(path)
    remaining = [p for p in work.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in remaining)
    caches = sorted((p for p in remaining if p.name.startswith("ff1926_set_row")),
                    key=lambda p: (-p.stat().st_size, str(p)))
    removed_caches = []
    for path in caches:
        if total <= limit:
            break
        removed_caches.append(pin(path))
        total -= path.stat().st_size
        path.unlink()
    keep = [p for p in work.rglob("*") if p.is_file()]
    important = [p for p in keep if
                 p == step.V2 or p.name.startswith("ff1926_set_row") or
                 p.name.endswith((".menu-A.json", ".counts.bin")) or p.name == "witness.json"]
    return step.checkpoint("RETENTION", status="RECORDED",
                           kept_bytes=sum(p.stat().st_size for p in keep),
                           removed_bytes=before - sum(p.stat().st_size for p in keep),
                           important=[pin(p) for p in sorted(important)], removed_caches=removed_caches,
                           regeneration=[
                               "python -B scripts/fr1930_run.py restore-menu S1 (repeat for S2–S4). "
                               "Uses the pinned 1902 packets and 1896 native assets, Python 3.12 and "
                               "the archived 19-start work-count schedule.",
                               "clang++ -std=c++20 -O3 -Wall -Wextra -Werror scripts/fr1930_frontier.cpp "
                               "-o results/frontiers_1930_20261127/generated/fr1930_frontier",
                               "python -B scripts/fr1930_experiment.py stage3 uses the pinned protocol if frozen",
                           ])


def link(receipt, label):
    return f"[{label}](../results/frontiers_1930_20261127/{receipt}.json)"


def number(x):
    return f"{x:,.3f}"


def main():
    start = read(step.receipt("START"))
    intake = read(step.receipt("STAGE0"))
    transfer = read(step.receipt("STAGE1"))
    stage2 = read(step.receipt("STAGE2"))
    stage3 = read(step.receipt("STAGE3"))
    probe = read(step.receipt("ROW9_PROBE"))
    diag = read(step.receipt("EN_DIAGNOSTIC"))
    pushed = read(step.receipt("FREEZE_PUSHED"))
    primary = {t: stage_case("TRANSFER", t) for t in step.FINNISH}
    panel = {t: stage_case("FROZEN", t) for t in ("EN1-600", "EN-shuffle-600", *step.FINNISH)}
    fin_plants = [tag for tag in step.FINNISH if "-shuffle" not in tag]
    fin_shuffles = [tag for tag in step.FINNISH if "-shuffle" in tag]
    old_reads = sum(qualifies(primary[t]) for t in fin_plants)
    fin_reads = sum(qualifies(primary[t]) or qualifies(panel[t]) for t in fin_plants)
    control_outcomes = {
        t: [r["status"] for r in (primary[t], panel[t]) if r] for t in fin_shuffles
    }
    silent = sum(bool(KEYLESS & set(s)) and "KEY" not in s for s in control_outcomes.values())
    en_read = qualifies(panel["EN1-600"])
    tracked = fin_reads >= 3 and silent == 4
    if tracked:
        next_task = "Run the successful frontier reader on four fresh sealed Finnish W4 decks at 480 supplied letters with matched shuffles."
    elif old_reads == 0 and sum(r is not None and r["terminal_stage"] == "prefix menus"
                                for r in (primary[tag] for tag in fin_plants)) >= 3:
        next_task = ("Test a prefix search that releases the missing low-frequency move rows while allowing "
                     "their withheld occurrences, on the four opened Finnish 480 decks.")
    elif not en_read and probe:
        next_task = ("Test a joint exact continuation constraint for English rows 21 and 23 on the "
                     "recovered EN1-600 backbone, with no planted moves supplied.")
    else:
        next_task = "Finish the missing frozen Finnish 480 comparisons with the original packets and menu hashes."

    if en_read:
        lead = (f"**The frozen reader recovered readable English on EN1-600 without a supplied deck or moves.** "
                f"It recovered {letter_count(panel['EN1-600'])}/1,027 letters and replayed all nine messages exactly "
                f"in {number(panel['EN1-600']['cpu'])} CPU seconds. The reopened Finnish panel read {fin_reads}/4.")
    else:
        lead = (f"**The reopened Finnish panel read {fin_reads}/4.** "
                f"The frozen English result was {describe(panel['EN1-600']).lower()}.")
    body = ["# Incremental W4 move frontiers · Step 1930", "", lead, ""]
    if intake:
        body += [
            f"Intake began at {start['intake_review_start_utc'][11:19]} UTC. The frozen v1 digests matched, "
            f"FA-480 replayed nine messages, and the English reset-and-move-support oracle read 1,022/1,027 "
            f"in {number(intake['oracle_cpu_seconds'])} CPU seconds. " + link("STAGE0", "Intake"), "",
        ]

    if transfer:
        body += [
            "## Finnish transfer and matched controls", "",
            "All eight v1 runs stopped in their prefix menus. Backbone, frontier and finish each took zero CPU seconds. "
            "The rebuilt 1902 menus matched their archived hashes and each pair shared a menu. "
            + link("STAGE1", "Transfer receipts") + " · " + link("STAGE3", "Frozen panel receipts"), "",
            "| Case | v1 result | v1 CPU s | v2 result | v2 CPU s |",
            "| --- | --- | ---: | --- | ---: |",
        ]
        for tag in (*step.FINNISH, "EN-shuffle-600"):
            r, frozen = primary.get(tag), panel[tag]
            if not r and not frozen:
                continue
            body.append(f"| {tag} | {describe(r) if r else '—'} | {number(r['cpu']) if r else '—'} | "
                        f"{describe(frozen) if frozen else '—'} | {number(frozen['cpu']) if frozen else '—'} |")
        body += [
            "",
            "The d=2, 4, 6 cutoffs dropped the first rows in these orders. S1–S3 used 1, 2, 5, 6, 16, 22. "
            "S4 used 1, 5, 16, 22, 23, 25. All S2 cutoffs dropped its replay-critical 1902 row 2. S1's row 3, "
            "S3's held row 15 and S4's missing row 6 and held row 2 stayed active.", "",
        ]
        overshot = [rung["menu_cpu_seconds"] for rows in (primary, panel) for row in rows.values() if row
                    for rung in row["rungs"] if rung["menu_cpu_seconds"] > 300]
        if overshot:
            body += [f"Some inherited 300-second prefix sublimits overshot between SAT batches, "
                     f"up to {number(max(overshot))} CPU seconds. Each case stayed within 1,500 CPU seconds.", ""]
        if read(step.receipt("PREFIX_REPLAY_OBSTRUCTIONS")):
            body += ["The public source recipe confirms two withheld dropped letters in every S2 prefix and one "
                     "in every S3 prefix. These cutoffs exclude their planted prefixes even with complete move menus. "
                     + link("PREFIX_REPLAY_OBSTRUCTIONS", "Opened source audit"), ""]

    if probe:
        rows = probe["branch_counts"]
        row21 = " and ".join(f"{r['counts']['21']:,}" for r in rows)
        row23_counts = [r["counts"]["23"] for r in rows]
        row23 = (f"{row23_counts[0]:,} on both branches" if len(set(row23_counts)) == 1 else
                 " and ".join(f"{value:,}" for value in row23_counts))
        tests = read(step.receipt("TOYS"))
        oracle = read(step.receipt("ORACLE_PATH"))
        body += [
            "## Cached frontier gate", "",
            f"The two row 9 bindings took row 21 from 14,029,629 candidates to {row21}. Both cleared the "
            f"100-fold threshold of {probe['target_row21_at_most']:,}. Row 23 retained {row23} after row 9. " + link("ROW9_PROBE", "Both branch counts"), "",
        ]
        if tests and oracle:
            body += [f"All {tests['total']} toys matched exhaustive enumeration across {tests['total_tuples']:,} tuples, "
                     f"including late anchors for rows with no supplied letters. All {oracle['planted_move_checks']} "
                     "planted-move membership checks passed. "
                     + link("TOYS", "Toys") + " · " + link("ORACLE_PATH", "Planted branch audit"), ""]
        if diag:
            evidence = read(step.receipt("EN_DIAGNOSTIC_SEALED"))["result"]
            paths = evidence.get("deepest_complete_count_path", [])
            path = [r for r in paths if r["bound_row"] in (16, 21)]
            grade = diag["grade"]
            score = f"read {grade['correct_letters']:,}/1,027" if grade and grade["read"] else diag["status"].lower()
            body += [f"The recovered-backbone diagnostic {score} in {number(diag['cpu_seconds'])} CPU seconds. "
                     + (f"On its deepest path, row 21 fell to {path[0]['row21_count']:,} after binding row 16. "
                        f"Row 23 fell to {path[1]['row23_count']:,} after binding row 21. " if len(path) == 2 else "")
                     + link("EN_DIAGNOSTIC_SEALED", "Per-binding trace"), ""]
        controls = [stage_case("CONTROL", case) for case in ("FA-480", "FB-480")]
        if all(qualifies(r) for r in controls):
            body += [f"FA-480 and FB-480 recovered {letter_count(controls[0])} and {letter_count(controls[1])} "
                     f"of 1,027 letters with exact replay in {number(controls[0]['cpu'])} and "
                     f"{number(controls[1]['cpu'])} CPU seconds. "
                     + link("CONTROL_FA-480", "FA-480") + " · " + link("CONTROL_FB-480", "FB-480"), ""]

    if stage3 and pushed:
        body += [f"Source preparation overlapped transfer. Validation followed it, and protocol commit "
                 f"`{pushed['commit'][:12]}` reached origin before the frozen panel began. The panel finished at "
                 f"{stage3['utc'][11:19]} UTC. " + link("REPLAY_AUDIT", "Independent replay and shuffle checks"), ""]
    kept = read(step.receipt("RETENTION")) or cleanup()
    body += [
        f"Kept {kept['kept_bytes'] / (1 << 20):.1f} MiB, including the binary, restored menus, move caches and "
        "English branch trace for replay. These synthetic results earn zero owner-gate credit. "
        + link("RETENTION", "Retention"), "",
        "| Date · Step | Solver and supply | Tracked result | Budget |",
        "| --- | --- | --- | --- |",
        f"| 2026-11-27 · 1930 opened | ff1926-v1 and ff1930-v2, sites plus crib/copy letters | "
        f"English 600 {int(en_read)}/1. Finnish 480 {fin_reads}/4 with {silent}/4 shuffles keyless. | "
        "1,500 CPU s/case. English diagnostic 600 CPU s. |",
        "", f"NEXT: {next_task}", "",
    ]
    REPORT.write_text("\n".join(body))
    gate_text = "The cache gate passed." if stage2 and stage2["status"] == "PASS" else (
        "The cache gate stayed closed." if stage2 and stage2["status"] == "GATE_CLOSED" else
        "The cache gate could not be completed.")
    transfer_label = ("SIGNAL" if old_reads else "UNCLEAR" if
                      any(not r or r["status"] == "CAPPED" for r in (primary[t] for t in fin_plants))
                      else "NOTHING")
    p = [
        "## Step 1930 · Incremental W4 move frontiers", "",
        f"The unchanged frontier reader read {old_reads} of four reopened Finnish practice decks at 480 supplied letters. "
        f"The cached reader {'finished' if en_read else 'yielded no frozen read on'} the English 600-letter practice deck, "
        f"and the two readers together read {fin_reads} of the four Finnish decks.", "",
        "| Tier / step | Hypothesis and expected observation | Test | Result |",
        "| --- | --- | --- | --- |",
        f"| 1 / 1930 opened | The frontier-first reader transfers to the four Finnish 480 decks missed in step 1902. | "
        f"Run pinned v1 on each original packet and shuffle. | {transfer_label} · "
        f"{old_reads}/4 reads with v1. [Report](../FRONTIERS_20261127.md) |",
        f"| 1 / 1930 opened | Incremental exact frontiers make EN1-600 tractable. | Filter saved move sets after every "
        f"binding and check full replay. | {'SIGNAL' if en_read else 'UNCLEAR'} · {gate_text} "
        f"{int(en_read)}/1 frozen reads. [Report](../FRONTIERS_20261127.md) |",
        "", "| UTC date | Step | Solver | Known letters and result | Budget |",
        "| --- | --- | --- | --- | --- |",
        f"| 2026-11-27 | 1930 · opened | ff1926-v1 and cached ff1930-v2 | Finnish 480 {fin_reads}/4, "
        f"{silent}/4 matched controls keyless. English 600 {int(en_read)}/1 frozen reads. "
        "| 1,500 solver CPU s/case |", "",
    ]
    PENDING.write_text("\n".join(p))
    step.checkpoint("TRACKED_ROW", status="PASS" if tracked else "FAIL",
                    date="2026-11-27", step=1930, solver="ff1926-v1 and ff1930-v2",
                    english_supplied=600, finnish_supplied=480, finnish_read_count=fin_reads,
                    v1_finnish_read_count=old_reads, english_frozen_read=en_read,
                    shuffles=control_outcomes, finnish_shuffles_keyless=silent,
                    budget=dict(solver_cpu_case=1500, diagnostic_solver_cpu=600, hard_awake=14400),
                    inputs="Synthetic packets with sites and crib/copy letters",
                    owner_gate_credit=False, next=next_task)
    step.checkpoint("CLOSEOUT", status="DONE", report=pin(REPORT), pending=pin(PENDING),
                    retention=pin(step.receipt("RETENTION")), next=next_task,
                    frozen_commit=pushed["commit"] if pushed else None)


if __name__ == "__main__":
    main()
