"""Summarize and retain the receipts for the English W4 practice panel."""

import shutil

from ft1578_runtime import ROOT, awake, environment, free_disk, pin
from se1935_run import (CASE_CPU, DECLARATION, LABELS, OUT, PANEL,
                        VAULT, WORK, checkpoint, load, receipt)
from se1731_panel import confirm_pushed
from se1935_sources import CATALOG
from wr1784_runtime import push

NOTE = ROOT / "notes/SEALEN600_20261127.md"
PENDING = ROOT / "notes/pending/step1935_IDEAS_ROWS.md"
NEXT = ("Test an exact prefix search that retains withheld dropped letters and frees missing "
        "move rows, using the opened English misses.")


def retained():
    files = [p for p in WORK.rglob("*") if p.is_file()]
    before = sum(p.stat().st_size for p in files)
    removed = []
    if before > 1 << 30:
        for directory in ("solver", "solve", "logs", "case_logs"):
            folder = WORK / directory
            if folder.is_dir():
                removed.extend(pin(p) for p in files if p.is_relative_to(folder))
                shutil.rmtree(folder)
        for file in files:
            if file.is_relative_to(WORK / "tmp") and file != CATALOG:
                removed.append(pin(file))
                file.unlink()
    selected = {ROOT / book["raw"]["path"] for book in load("SOURCES")["selected"].values()} if load("SOURCES") else set()
    keep = []
    total = 0
    for path in sorted(WORK.rglob("*")):
        if not path.is_file():
            continue
        total += path.stat().st_size
        if path == VAULT:
            keep.append(load("PROTOCOL")["vault"])
        elif path.is_relative_to(WORK / "sources") and path not in selected:
            continue
        elif any(path.is_relative_to(WORK / directory) for directory in (
                "packets", "witnesses", "evaluator", "sources", "assets", "inputs", "tmp")):
            if path.stat().st_size <= 32 * 1024 * 1024:
                keep.append(pin(path))
    return dict(bytes_before=before, bytes_kept=total, bytes_removed=before-total,
                files_removed=len(removed), removed_manifest=removed, retained=keep,
                note="Per-case receipts are committed. Packet files, answers, returned witnesses and "
                     "selected public book bytes allow replay or regeneration.",
                regeneration=[
                    "python -B scripts/se1935_sources.py",
                    "python -B scripts/se1935_run.py intake",
                    "python -B scripts/se1935_run.py rehearse",
                    "Sealed draws require the preserved vault seeds; drawing a new seal generates different packets.",
                ])


def link(label, name):
    return f"[{label}](../results/{OUT.name}/{name}.json)"


def describe(tag):
    decision, grade = load(f"DECISION_{tag}"), load(f"GRADE_{tag}")
    if not decision:
        return dict(outcome="Incomplete", letters="—", replays="—", cpu=0, proposal=0,
                    parts="—", hidden="—", missing="—", effective="—")
    parts = decision["cpu_by_part"]
    timings = " / ".join(f"{parts[part]:.2f}" for part in ("menu", "backbone", "frontier", "finish"))
    recovered = grade["recovered"] if grade else None
    if recovered:
        outcome = "Read" if grade["read"] else "Completed key below the read rule"
    elif decision["status"] == "PROPOSER_INCOMPLETE":
        outcome = "Proposer incomplete"
    else:
        state = {
            "KEYLESS_PREFIX_LADDER": "Keyless", "KEYLESS_AT_FRONTIER": "Keyless on selected prefix",
            "CAPPED": "Capped",
        }.get(decision["status"], decision["status"].replace("_", " ").capitalize())
        outcome = f'{state} in {decision["terminal_stage"]}'
    checks = grade["prefix_checks"] if grade else []
    hidden = " / ".join(f'd{p["d"]} {len(p["hidden_dropped"])}' for p in checks) or "—"
    missing = " / ".join(str(len(p["planted_moves_missing_on_used_rows"])) for p in checks) or "—"
    letters = f'{recovered["correct_letters"]:,}/1,027' if recovered else "—"
    return dict(outcome=outcome, letters=letters, replays="9/9" if recovered else "—",
                cpu=decision["solver_cpu_seconds"], proposal=decision["proposal_cpu_seconds"],
                parts=timings, hidden=hidden, missing=missing, effective=decision["supply"]["effective"])


def table(rows):
    lines = [
        "| Case · effective letters | Outcome | Letters · replay | Solver CPU s | Menu / backbone / frontier / finish CPU s | Planted letters cut out |",
        "| --- | --- | --- | ---: | --- | --- |",
    ]
    for tag, row in rows.items():
        name = f"[{tag}](../results/{OUT.name}/DECISION_{tag}.json)" if load(f"DECISION_{tag}") else tag
        lines.append(f'| {name} · {row["effective"]} | {row["outcome"]} | {row["letters"]} · '
                     f'{row["replays"]} | {row["cpu"]:.2f} | {row["parts"]} | {row["hidden"]} |')
    return "\n".join(lines)


def close():
    environment(WORK / "tmp")
    assert awake() < load("START")["awake_origin"] + 14400
    stage0, stage1, stage2, stage3 = (load(f"STAGE{n}") for n in range(4))
    rehearsal = {tag: describe(tag) for tag in (*LABELS[:3], "R1-shuffle", "EN0-600")}
    sealed = {tag: describe(tag) for tag in PANEL} if stage2 else {}
    n_read = sum(bool(stage1 and stage1["reads"].get(tag)) for tag in LABELS[:3])
    passed = bool(stage1 and stage1["status"] == "PASS")
    sealed_reads = sum(stage3["reads"].values()) if stage3 else None
    if sealed_reads is not None:
        answer = f'**Sealed panel {stage3["status"].lower()}.** The frozen reader read {sealed_reads}/4 unseen English decks at 600 letters.'
    elif stage1:
        answer = (f"**Fresh English rehearsal {n_read}/3.** The frozen reader "
                  f"{'passed' if passed else 'failed'} the rehearsal gate.")
    else:
        answer = "**The rehearsal could not be completed.**"
    next_task = ("Run a sealed English W4 panel at 540 original letters with the same reader and replay rule."
                 if stage3 and stage3["status"] == "PASS" else NEXT)
    if n_read or sealed_reads:
        answer = "**The frozen reader recovered readable English on fresh synthetic decks.** " + answer.replace("**", "")
    retention = checkpoint("RETENTION", "RECORDED", **retained())
    replay = load("REPLAY")
    sources = load("SOURCES")
    if stage0:
        intake = (f"Intake started at {load('START')['utc'][11:19]} UTC. The frozen reader matched its digest and "
                  f"the archived EN1 key replayed {replay['replay']['letters']:,} glyphs across nine messages. "
                  f"The 1873 generator reproduced EN0 and EN1 packets byte for byte. The source audit covered "
                  f"{sources['paths_examined']:,} committed records and reserved seven editions before drawing. "
                  f"{link('Replay', 'REPLAY')} · {link('Generator', 'GENERATOR')} · {link('Sources', 'SOURCES')}")
    else:
        intake = f"Intake started at {load('START')['utc'][11:19]} UTC. {link('Intake record', 'STAGE0_ERROR')}"
    lines = ["# Fresh English W4 at 600 letters · Step 1935", "", answer, "", intake,
             "", "## Opened rehearsal", "", table(rehearsal), ""]
    if stage1:
        rule = f'The rehearsal required two fresh reads and a keyless shuffle. It recorded {n_read}/3 reads.'
        rule += (" The matched shuffle was keyless." if stage1["shuffle_keyless"] else
                 " The matched shuffle did not report exhausted prefix menus.")
        diagnostics = []
        for tag in (*LABELS[:3], "EN0-600"):
            grade = load(f"GRADE_{tag}")
            if grade and not grade["read"]:
                diagnostics.append(f'[{tag}](../results/{OUT.name}/GRADE_{tag}.json)')
        lines.extend([rule + (" Opened prefix and move diagnostics " + " · ".join(diagnostics) + "." if diagnostics else ""),
                      ""])
    match = load("DECISION_R1-shuffle")
    if match and load("MENU_R1")["arm"] and load("MENU_R1-shuffle")["arm"]:
        same = load("MENU_R1")["arm"]["sha256"] == load("MENU_R1-shuffle")["arm"]["sha256"]
        changed = load("REHEARSAL_INPUTS")["packets"]["R1-shuffle"]["changed"]
        if same:
            lines.extend([f"The independently generated R1 menus had the same SHA-256. The shuffle changed "
                          f"{changed} glyphs while preserving the crib, sites, detected windows and per-message counts.", ""])
    if all(load(f"GRADE_{tag}") for tag in LABELS[:3]):
        first_cut = [load(f"GRADE_{tag}")["prefix_checks"] for tag in LABELS[:3]]
        if all(len(rows) == 3 for rows in first_cut):
            r1, r2, r3 = first_cut
            lines.extend([f"The two-row cutoffs for R1 and R2 admitted their planted letters and omitted "
                          f"{len(r1[0]['planted_moves_missing_on_used_rows'])} and "
                          f"{len(r2[0]['planted_moves_missing_on_used_rows'])} planted moves used before the final prefix read. "
                          f"R3's six-row menu included every such move. Its cutoff barred "
                          f"{len(r3[2]['hidden_dropped'])} withheld planted letters.", ""])
    if sealed:
        lines.extend(["## Sealed panel", "", table(sealed), ""])
    if stage3:
        commits = [load(name)["commit"][:12] for name in ("PANEL_DESIGN_PUSH", "PROTOCOL_PUSH", "STAGE2_PUSH")]
        lines.extend([f"Design `{commits[0]}`, packet and vault pins `{commits[1]}`, "
                      f"and decisions `{commits[2]}` reached origin in order. "
                      f"The vault digest matched after the lift and the file was relocked. "
                      f"{link('Lift', 'LIFT')} · {link('Grades', 'STAGE3')}", ""])
    elif stage1 and not passed:
        lines.extend(["The closed rehearsal gate ended the task before any sealed draw.", ""])
    elif load("STAGE2_ERROR"):
        lines.extend([f"The sealed panel stopped at the recorded blocker. {link('Stage receipt', 'STAGE2_ERROR')}", ""])
    if stage1:
        power = stage1["power_pilot"]
        en0 = load("GRADE_EN0-600")
        if en0 and en0["selected_menu_rows"]:
            lines.extend([f"EN0 reproduced {en0['selected_menu_rows']['truly_wrong']} selected move rows "
                          "that individually broke exact replay with the planted reset and text.", ""])
        lines.extend([f"The two-worker rehearsal took {power['awake_seconds']:,.1f} awake seconds. "
                      f"Solver, proposer and root workers averaged {power['worker_cpu_per_awake_second']:.2f} CPU "
                      "seconds per awake second. The largest proposal sample showed {power['peak_observed_threads_per_proposal']} thread(s).", ""])
    if load("PREP_RESUME"):
        resumed = ", ".join(load("PREP_RESUME")["cases"])
        lines.extend([f"The inherited preparation slice interrupted {resumed}. Their completed starts were "
                      f"reused, and the interrupted starts reran at their fixed seeds before the reader's first "
                      f"invocation. {link('Preparation checkpoint', 'PREP_RESUME')}", ""])
    if stage1 and stage1["errors"]:
        lines.extend([f"The rehearsal has incomplete cases with recorded blockers. {link('Rehearsal', 'STAGE1')}", ""])
    ran = [r for r in (*rehearsal.values(), *sealed.values()) if r["outcome"] != "Incomplete"]
    cpu = sum(r["cpu"] for r in ran)
    proposal_cpu = sum(r["proposal"] for r in ran)
    lines.extend([f"The runs used {cpu:,.2f} solver CPU seconds and {proposal_cpu:,.2f} proposal CPU seconds. "
                  f"Cutoffs exclude a planted prefix when a withheld letter belongs to a dropped row. "
                  f"Menu misses and caps apply to the declared search. These supplied-letter practice results "
                  f"earn zero owner-gate credit.", "",
                  f"Kept {retention['bytes_kept'] / (1 << 20):.1f} MiB for replay and regeneration, including packets, "
                  f"local evaluator answers and any recovered witnesses. "
                  f"Removed {retention['bytes_removed'] / (1 << 20):.1f} MiB of task scratch. "
                  f"{link('Retention manifest', 'RETENTION')}", ""])
    tracked = dict(date="2026-11-27", step=1935, solver="ff1930-v2",
                   supplied="Reader sites, 600 original letters plus detected copy letters, identity row 0",
                   rehearsal=f"{n_read}/3", sealed=str(sealed_reads) + "/4" if stage3 else "not run" if not sealed else "incomplete",
                   cpu_seconds_per_case=CASE_CPU, solver_cpu_seconds=round(cpu, 6), owner_gate_credit=False)
    checkpoint("TRACKED_ROW", "RECORDED", **tracked)
    lines.extend(["| UTC date · step | Solver and supply | Tracked number | Budget |",
                  "| --- | --- | --- | --- |",
                  f'| 2026-11-27 · 1935 | ff1930-v2 · {tracked["supplied"]} | Rehearsal {tracked["rehearsal"]}, '
                  f'sealed {tracked["sealed"]} | 1,500 solver CPU s per case |', "", f"NEXT: {next_task}", ""])
    NOTE.write_text("\n".join(lines))
    PENDING.parent.mkdir(exist_ok=True)
    summary = (
        f"Frozen ff1930-v2 read {n_read} of 3 fresh opened English W4 decks with 600 supplied letters plus copies. "
        + (f"The sealed panel read {sealed_reads} of 4 decks and {stage3['status'].lower()}ed the practice rule."
           if stage3 else "The rehearsal gate stopped the run before a sealed verdict.")
    )
    # The summary is followed by the Tier 1 row that lane 1 will merge.
    PENDING.write_text(
        f"## Step 1935 · Fresh English W4 at 600 letters\n\n{summary}\n\n"
        "| Tier / step | Idea | Test and control | Result |\n"
        "| --- | --- | --- | --- |\n"
        f"| 1 / 1935 | Transfer the frozen cached-frontier W4 reader to fresh English books. | "
        f"Three opened decks, EN0, and a matched shuffle at {CASE_CPU:,} solver CPU s each. "
        f"The sealed stage required 2/3 opened reads and a keyless shuffle. | "
        f"Opened {tracked['rehearsal']}, sealed {tracked['sealed']}. [Report](../{NOTE.name}) |\n"
    )
    checkpoint("CLOSEOUT", "COMPLETE", free_disk_bytes=free_disk(), frozen=pin(DECLARATION),
               report=pin(NOTE), pending=pin(PENDING), solver_cpu_seconds=round(cpu, 6),
               retained_bytes=retention["bytes_kept"])
    scripts = sorted((ROOT / "scripts").glob("se1935_*.py"))
    commit = push("Report step 1935 fresh English W4 frontier rehearsal", [NOTE, PENDING, OUT, *scripts])
    assert confirm_pushed(NOTE) == commit
    print("Final pushed commit", commit, flush=True)


if __name__ == "__main__":
    close()
