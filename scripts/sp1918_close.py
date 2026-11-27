"""Summarize the saved W4 supply comparison and account for owned artifacts."""

from importlib.metadata import version
from math import fsum
from sys import version_info
from time import process_time

import sp1918_run as run
from ft1578_runtime import pin


def link(label, title):
    return f"[{title}](../results/{run.OUT.name}/sp1918_{label}.json)"


def recall_cell(case):
    if not case:
        return "—"
    if "recall" not in case:
        return f"{case['status']} ({case['starts_completed']}/19 starts)"
    return f"{case['recall']}/27 · {case['union_log10']:.2f} · {case.get('reset_fixed', '—')}"


def read_line(tag, case):
    if case is None:
        return f"| {tag} | — | — | — |"
    grades = case.get("grade") or {}
    result = {
        "READ": "Read",
        "PROVED_KEYLESS": "Keyless in arm A",
        "CAPPED": "Capped",
        "LEGAL_KEY_BELOW_98": "Legal key, below 98%",
        "LEGAL_KEY": "Legal shuffle key",
    }[case["status"]]
    letters = f"{grades['correct']}/1,027" if "correct" in grades else "—"
    return (f"| {tag} | {result} | {letters} | {case['timing']['cpu_seconds']:.2f} "
            f"/ {case['solver_cpu_allowed']:g} |")


def close():
    started = process_time()
    stage0, stage1, pilot, stage2, stage3 = map(run.data, ("STAGE0", "STAGE1", "PILOT", "STAGE2", "STAGE3"))
    freeze_rev = run.data("FREEZE_PUSHED")["revision"]
    cases = {(tag, k, arm): run.data(f"CASE_{run.identity(tag, k, arm)}")
             for k in run.COUNTS for arm in ("R1", "R2", "G", "O") for tag in run.DECKS}
    read = {tag: run.data(f"READ_{tag}") for tag in (*run.DECKS, "shuffle")}
    read_tags = [tag for tag, case in read.items() if case and case["status"] == "READ"]
    comparisons = stage3.get("comparisons", run.data("STAGE3_START")["comparisons"])
    helps = [int(k) for k, value in comparisons.items() if value]
    continuation = run.data("CPU_CONTINUATION") or {}
    panel_s = fsum(case["cpu_seconds"] for case in cases.values() if case)
    solve_s = fsum(case["timing"]["cpu_seconds"] for case in read.values() if case)
    records_s = run.total_cpu()
    if read_tags:
        opening = f"**Readable synthetic Finnish appeared on {', '.join(read_tags)} at {360 + stage3['added']} supplied letters.**"
    else:
        opening = "**No readable synthetic text appeared.**"
    if helps:
        answer = f"Gap filling and run extension beat both random draws by at least three rows on both decks at {', '.join(str(360 + k) for k in helps)} supplied letters."
    elif comparisons:
        answer = "Gap filling and run extension fell short of the required three-row advantage across the two decks."
    else:
        answer = "The matched recall comparison is incomplete, so it does not resolve whether gap filling improves recall."
    if not stage3.get("arm"):
        read_summary = "The read attempt stayed closed without a complete matched recall comparison."
    else:
        read_summary = (f"The frozen selection chose **{stage3['arm']} at {360 + stage3['added']} letters**. "
                        "Recall uses the all-row union. The frozen reader uses arm A, "
                        "which holds rows with more than four originally supplied unequal-glyph pairs. "
                        "The 24-row recall bar governed whether to try a lower count.")
    if stage3["status"] != "COMPLETE":
        limit = stage3.get("reason", "The total CPU or awake limit prevented completion.")
        read_summary += " " + limit
    if stage2["status"] != "COMPLETE":
        missing = ", ".join(stage2.get("incomplete", ()))
        panel_limit = (" Missing full unions kept the untested comparisons open."
                       + (f" Unfinished cases were {missing}." if missing else ""))
    else:
        panel_limit = ""
    scores = pilot["recalls"]
    pilot_text = (f"The FA +48 oracle recalled {scores['O']}/27, against {scores['R1']}/27 "
                  f"and {scores['R2']}/27 for random placement."
                  if all(x is not None for x in scores.values()) else
                  "The FA +48 pilot did not finish all three 19-start unions.")
    if all(cases["FA", 48, arm] and "recall" in cases["FA", 48, arm] for arm in ("O", "R1", "R2")):
        pairs = {arm: cases["FA", 48, arm]["inputs"]["effectively_adjacent"] for arm in ("O", "R1", "R2")}
        pilot_text += (f" The oracle exposed {pairs['O']} adjacent known pairs. "
                       f"The two random draws exposed {pairs['R1']} and {pairs['R2']}.")
    if pilot["status"] == "NO_POWER":
        pilot_text += " The required three-row lead against both draws failed, so the main comparison used only the +120 rung."
    elif pilot["status"] == "PASS":
        pilot_text += " It cleared the three-row margin against both draws, opening both rungs."
    if stage2["status"] != "COMPLETE":
        next_task = "Complete the frozen paired recall comparison on the two 480-letter practice decks."
    elif read_tags and stage3["added"] == 48:
        next_task = "Test the selected 408-letter allocation on a fresh sealed Finnish W4 panel with matched shuffles."
    elif helps:
        next_task = "Compare several deterministic gap-filling tie orders at 408 letters on fresh Finnish W4 decks."
    else:
        next_task = "Compare reset-prefix extension against detached gap filling at the same added-letter count on fresh W4 practice decks."
    table = ["| Supplied | Placement | FA | FB |", "| ---: | --- | --- | --- |"]
    base = [recall_cell(stage0["cases"][tag]) for tag in run.DECKS]
    table.append(f"| 360 | Original | {base[0]} | {base[1]} |")
    for k in run.COUNTS:
        for arm in ("R1", "R2", "G", "O"):
            left, right = [recall_cell(cases[tag, k, arm]) for tag in run.DECKS]
            table.append(f"| {360 + k} | {arm} | {left} | {right} |")
    read_table = ["| Case | Verdict | Correct | Solver CPU s used / allowed |",
                  "| --- | --- | ---: | ---: |"]
    read_table.extend(read_line(tag, case) for tag, case in read.items())
    shuffle = read["shuffle"]
    if shuffle:
        read_summary += f" The shuffle changed {shuffle['shuffle']['changed']} glyph cells and preserved the crib and the three proposer input digests."
    if read_tags:
        read_summary += " Each read passed the step 1878 fixed-schedule equivalence check and exactly re-encrypted nine messages."
    if any(case and case["status"] == "CAPPED" and
           (not case["full_allowance"] or case["timing"]["watchdog"] == "aggregate CPU")
           for case in read.values()):
        read_summary += " The total CPU allowance stopped a solver before its 1,200-second case limit."
    if stage3.get("added") != 48:
        read_summary += " No solve ran below 480."
    report = run.ROOT / "notes/SUPPLYSHAPE_20261127.md"
    continuation_text = ""
    if continuation:
        continuation_text = ("The last proposal finished before a CPU accounting assertion interrupted the controller. "
                             "Its saved output passed the frozen work and prefix checks and completed the union. "
                             "The CPU total uses an elapsed-time bound for that case because the assertion "
                             "prevented the controller from recording its final timing. "
                             + link("CPU_CONTINUATION", "Continuation"))
    pair_text = ""
    if all(cases[tag, 120, arm] and "recall" in cases[tag, 120, arm]
           for tag in run.DECKS for arm in ("G", "R1", "R2")):
        amounts = []
        for tag in run.DECKS:
            pair = {arm: cases[tag, 120, arm]["inputs"]["effectively_adjacent"] for arm in ("G", "R1", "R2")}
            amounts.append(f"{tag} {pair['G']} versus {pair['R1']} and {pair['R2']}")
        pair_text = "At 480, adjacent known pairs for the pair rule and the two random draws were " + " and ".join(amounts) + "."
    report.write_text("\n".join([
        "# Where to add W4 practice letters · Step 1918", "", opening + " " + answer, "",
        "Each cell gives replay-equivalent move rows recalled, log10 of the raw union product, "
        "and fixed reset slots after prefix propagation. The union receipt gives all 83 slot counts. "
        "A dash marks an arm that did not run.", "", *table, "",
        pilot_text + panel_limit + " " + link("PILOT", "Pilot") + " · " + link("STAGE2", "Panel"), "",
        *([pair_text, ""] if pair_text else []),
        "## Read attempt", "", read_summary + " " + link("STAGE3", "Decisions"), "", *read_table, "",
        "## Reproduction and scope", "",
        f"Both 360-letter unions reproduced byte for byte, including all 27 menu sizes, and both known keys "
        f"re-encrypted and decoded all 1,027 letters. The baseline sums were 18,486 and 21,049 options. "
        f"The baseline cost {stage0['cpu_seconds']:.2f} CPU seconds. " + link("STAGE0", "Baseline"), "",
        "Step 1900 is the closest ledger row. It reallocated the whole crib at a fixed count and lost the FB "
        "480 read. Step 1890's oracle balanced row exposure and step 1891 counted adjacent pairs. Here the "
        "original 360 guesses remain fixed. Exact Eye window alignment left only 54 FA and 63 FB hidden "
        "positions in the matching geometry, so E was dropped on both rungs. "
        f"The freeze reached origin at `{freeze_rev[:10]}`. " + link("STAGE1", "Freeze"), "",
        f"The opened practice run began at 10:52:46 UTC. Completed stage receipts account for "
        f"{records_s:.2f} CPU seconds, including {panel_s:.2f} for the recall cases and {solve_s:.2f} "
        "inside the reader. The 1886 bundle supplied geometry for the alignment check. "
        "The study earns zero Eye recovery-gate credit. " + link("CLOSEOUT", "Retention and regeneration"),
        "", *([continuation_text, ""] if continuation_text else []), f"NEXT: {next_task}", "",
    ]), encoding="utf-8")
    pending = run.ROOT / "notes/pending/step1918_IDEAS_ROWS.md"
    pending.parent.mkdir(exist_ok=True)
    panel_counts = []
    for tag in run.DECKS:
        trio = [cases[tag, 120, arm] for arm in ("G", "R1", "R2")]
        if all(case and "recall" in case for case in trio):
            panel_counts.append(f"{tag} {trio[0]['recall']}/27 versus {trio[1]['recall']}/27 and {trio[2]['recall']}/27.")
    pending.write_text("\n".join([
        "# Step 1918 · Tier 1", "",
        answer + " " + (opening.replace("**", "") if read_tags else
                         "The opened practice trials produced no readable text."), "",
        "| Tier / step | Hypothesis and expected observation | Test | Result |",
        "| --- | --- | --- | --- |",
        f"| 1 / 1918 | Placing additions next to known letters restores move rows faster than random supply. "
        f"| Two opened W4 decks, 48 and 120 added letters, two seeded random draws and an oracle power check. "
        f"| {answer} {' '.join(panel_counts)} [Report](../SUPPLYSHAPE_20261127.md) |",
        f"| 1 / 1918 tracked | The selected allocation reads below 480. | Frozen step 1896 joint arm A "
        f"with 1,200 CPU s per deck and one matched shuffle. | {read_summary} "
        f"[Receipt](../../results/{run.OUT.name}/sp1918_STAGE3.json) |", "",
    ]), encoding="utf-8")
    if helps:
        facts = run.ROOT / "notes/EYE_FACTS.md"
        counts = []
        for k in helps:
            counts.append(f"{360 + k} letters, " + " and ".join(
                f"{tag} {cases[tag,k,'G']['recall']}/27 versus "
                f"{cases[tag,k,'R1']['recall']}/27 and {cases[tag,k,'R2']['recall']}/27"
                for tag in run.DECKS))
        line = ("143. **SUPPLYSHAPE step 1918 — use the gap-first adjacent-pair rule for practice "
                "crib placement.** Lanes 1–2 can apply the mask-only rule when adding known letters to "
                f"a W4 crib. Opened controls at {' and '.join(counts)}. "
                "[Report](SUPPLYSHAPE_20261127.md)")
        lines = facts.read_text().splitlines(keepends=True)
        previous = next(i for i, row in enumerate(lines) if row.startswith("142. "))
        occupied = next((row for row in lines if row.startswith("143. ")), None)
        if occupied is None:
            lines[previous + 1:previous + 1] = ["\n", line + "\n"]
            facts.write_text("".join(lines), encoding="utf-8")
        elif occupied.strip() != line:
            with pending.open("a") as stream:
                stream.write("\nFact 143 was taken concurrently. Pending constraint for lanes 1–2.\n\n" + line + "\n")

    files = [path for path in sorted(run.WORK.rglob("*")) if path.is_file()]
    total = sum(path.stat().st_size for path in files)
    removed = []
    if total > 1 << 30:
        for path in files:
            if path.parent == run.WORK / "solve" and ".start" in path.name:
                removed.append(pin(path))
                path.unlink()
    retained = [pin(path) for path in files if path.exists()]
    run.save("CLOSEOUT", status="RECORDED", receipts_cpu_seconds=records_s, proposal_panel_cpu_seconds=panel_s,
             solver_cpu_seconds=solve_s, contains_cpu_upper_bound=bool(continuation),
             closeout_cpu_seconds=process_time() - started,
             read_decks=read_tags, next_task=next_task, files=retained, removed=removed,
             retained_bytes=sum(spec["bytes"] for spec in retained), pre_cleanup_bytes=total,
             retention="Keep synthetic packets, menus, solver traces and witnesses for independent replay. "
                       "Above 1 GiB remove generated proposal starts and weights, with digests retained.",
             commands=["python -B scripts/sp1918_run.py baseline", "python -B scripts/sp1918_run.py freeze",
                       "commit and push the freeze, then record its origin revision in sp1918_FREEZE_PUSHED.json",
                       "python -B scripts/sp1918_run.py test",
                       "python -B scripts/sp1918_resume.py" if run.data("READ_BUDGET_START")
                       else "python -B scripts/sp1918_run.py read",
                       "python -B scripts/sp1918_close.py"],
             dependencies=dict(python=".".join(map(str, version_info[:3])), numpy=version("numpy"),
                               python_sat=version("python-sat")),
             prerequisites="Verified step 1909 synthetic files in generated/wide360_1909 and the pinned "
                           "1896/1887/1876 dependencies. Use a fresh local start for a separate reproduction.")


if __name__ == "__main__":
    run.initialized()
    close()
