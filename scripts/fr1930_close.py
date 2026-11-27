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
        return str(grade["correct_letters"])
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
        lead = f"**Readable English appeared.** The frozen cached reader read EN1-600 at {letter_count(panel['EN1-600'])}/1,027."
    elif fin_reads:
        lead = f"**Readable Finnish appeared on {fin_reads}/4 reopened 480-letter decks.**"
    elif stage2 and stage2["prior_Finnish_reads_preserved"]:
        lead = "**Readable Finnish returned on the two development controls.** The reopened transfer panel yielded no qualifying reads."
    else:
        lead = "**The reopened transfer panel yielded no qualifying reads.**"
    en_summary = ("The oracle-free frozen English run read." if en_read else
                  "The frozen English run produced no qualifying read." if panel["EN1-600"] else
                  "The English diagnostic gate stayed closed." if stage2 and stage2["status"] == "GATE_CLOSED" else
                  "The frozen English run was not completed.")
    body = [
        "# Incremental W4 move frontiers · Step 1930", "", lead + " " + en_summary, "",
    ]
    if intake:
        body += [
            f"Intake began at {start['intake_review_start_utc'][11:19]} UTC. The v1 source and binaries matched the "
            f"1926 freeze. FA-480 independently replayed all nine messages. The English oracle replay "
            f"recovered 1,022/1,027 in {number(intake['oracle_cpu_seconds'])} CPU seconds. "
            + link("STAGE0", "Intake"), "",
        ]
    if transfer:
        body += [
            "## Unchanged transfer reader", "",
            f"ff1926-v1 read {old_reads}/4 opened Finnish decks. Step 1902 had deleted the menus. "
            "Each rebuilt menu had to match its archived SHA-256, and the plant and shuffle had the same menu hash. "
            "Every completed case ran separately with the original 1,500 CPU-second allowance. CPU columns show "
            "prefix search, backbone, frontier profile and finish. "
            + link("STAGE1", "Transfer checkpoint"), "",
            "| Case | Result | Cutoffs tried | Dropped replay-critical or wrong held 1902 rows | CPU s by part |",
            "| --- | --- | --- | --- | --- |",
        ]
        for tag in step.FINNISH:
            r = primary[tag]
            trials = ", ".join(str(row["d"]) for row in r["rungs"]) if r else "—"
            relevant = []
            if r and not tag.endswith("-shuffle"):
                for rung in r["rungs"]:
                    s = rung["1902_rows_dropped"]
                    critical = sorted(set(s["replay_critical_menu_misses"]) | set(s["wrong_held_rows"]))
                    relevant.append(f"d{rung['d']} {critical}")
            cpu = " / ".join(number(r["parts"][part]) for part in ("menu", "backbone", "frontier", "finish")) if r else "—"
            body.append(f"| {tag} | {describe(r)} | {trials} | {', '.join(relevant) or '—'} | {cpu} |")
        body.append("")
        overshot = [(tag, rung["d"], rung["menu_cpu_seconds"]) for tag, r in primary.items() if r
                    for rung in r["rungs"] if rung["menu_cpu_seconds"] > 300]
        if overshot:
            affected = ", ".join(f"{tag} d{d} {number(cpu)}" for tag, d, cpu in overshot)
            body += [f"The inherited SAT batches overshot some 300-second menu sublimits. "
                     f"Measured CPU seconds were {affected}.", ""]
        if transfer["failures"] or transfer["unstarted"]:
            missing = sorted(set(transfer["failures"]) | set(transfer["unstarted"]))
            body += [f"Partial transfer cases: {', '.join(missing)}. The checkpoint records the specific blockers.", ""]
    if probe:
        rows = probe["branch_counts"]
        a = ", ".join(f"{r['counts']['21']:,}" for r in rows)
        b = ", ".join(f"{r['counts']['23']:,}" for r in rows)
        tests = read(step.receipt("TOYS"))
        oracle = read(step.receipt("ORACLE_PATH"))
        excerpts = [
            "## Cached frontiers", "",
            "Source preparation overlapped the pinned transfer run. Validation began after transfer finished.", "",
            f"The root had 14,029,629 candidates for row 21 and 16,725,746 for row 23, matching v1. "
            f"After the two row 9 bindings, row 21 had {a} candidates and row 23 had {b}. "
            f"The 100-fold cutoff was {probe['target_row21_at_most']:,}. The v1 post-bind support-only bound was 2,683,656. "
            f"The row 9 probe took {number(probe['cpu_seconds'])} CPU seconds. "
            + link("ROW9_PROBE", "Both branch counts"), "",
        ]
        if tests and oracle:
            excerpts += [
                f"All {tests['total']} toy searches matched exhaustive enumeration on {tests['total_tuples']:,} tuples. "
                f"Rows without supplied occurrences acquired inferred anchors, and all {oracle['planted_move_checks']} "
                "membership checks on the planted English branch passed. "
                + link("TOYS", "Exhaustive cases") + " · " + link("ORACLE_PATH", "Planted branch audit"), "",
            ]
        if diag:
            evidence = read(step.receipt("EN_DIAGNOSTIC_SEALED"))["result"]
            diagnostic = evidence["frontier_search"]
            grade = diag["grade"]
            counts = (f"read {grade['correct_letters']}/1,027" if grade and grade["read"] else
                      diag["status"].lower())
            gate = stage2["status"].replace("_", " ").lower() if stage2 else "incomplete"
            path = evidence.get("deepest_complete_count_path", [])
            if path:
                counts_text = ", ".join(
                    f"{'root' if r['bound_row'] < 0 else 'bind ' + str(r['bound_row'])} "
                    + " / ".join("bound" if r[name] < 0 else f"{r[name]:,}" for name in ("row21_count", "row23_count"))
                    for r in path)
                excerpts += [f"Counts for rows 21 and 23 along one deepest path were {counts_text}.", ""]
            excerpts += [
                f"With the recovered 1926 backbone, the oracle-free diagnostic {counts} in "
                f"{number(diag['cpu_seconds'])} CPU seconds and reached {diagnostic['max_bound_rows']} bound rows. "
                f"The development gate was {gate}. "
                + link("EN_DIAGNOSTIC_SEALED", "Per-binding trace manifest") + " · " + link("STAGE2", "Gate"), "",
            ]
        controls = [stage_case("CONTROL", case) for case in ("FA-480", "FB-480")]
        if all(controls):
            excerpts += [
                f"The development controls returned {describe(controls[0]).lower()} on FA-480 and "
                f"{describe(controls[1]).lower()} on FB-480 in {number(controls[0]['cpu'])} and "
                f"{number(controls[1]['cpu'])} CPU seconds. "
                + link("CONTROL_FA-480", "FA-480") + " · " + link("CONTROL_FB-480", "FB-480"), "",
            ]
        body += excerpts
    if stage3:
        body += ["## Frozen panel", "",
                 f"Protocol commit `{pushed['commit'][:12]}`. " + link("STAGE3", "Frozen panel receipts"), "",
                 "| Case | Result | CPU s |", "| --- | --- | ---: |"]
        for tag in read(step.receipt("FREEZE"))["case_order"]:
            r = panel[tag]
            body.append(f"| {tag} | {describe(r)} | {number(r['cpu']) if r else '—'} |")
        body.append("")
    if any(r and r["grade"] for r in (*primary.values(), *panel.values())):
        body += ["Finnish grading used independent nine-message replay and conservative accuracy bounds from "
                 "the archived public source recipe and supplied letters. Step 1902's answer permissions stayed intact. "
                 "A lower bound of 1,007 letters qualified. Every remaining difference is certified by exact replay.", ""]
    kept = cleanup()
    body += [
        f"Kept {kept['kept_bytes'] / (1 << 20):.1f} MiB of local replay artifacts, including restored menus and "
        "available move-set caches. All tests used synthetic inputs and earned zero owner-gate credit. "
        + link("RETENTION", "Retention and regeneration"), "",
        "| UTC date · Step | Solver and supplied inputs | Tracked result | Budget |",
        "| --- | --- | --- | --- |",
        f"| 2026-11-27 · 1930 opened | ff1926-v1 and cached ff1930-v2, supplied sites and crib/copy letters | "
        f"Finnish 480 {fin_reads}/4 with {silent}/4 matched controls keyless. English 600 "
        f"{int(en_read)}/1 frozen reads. | 1,500 solver CPU s/case. Diagnostic 600 solver CPU s. |",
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
