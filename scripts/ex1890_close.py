"""Write the step 1890 report, retain qualifying inputs, and push only owned files."""

from shutil import rmtree

from ft1578_runtime import ROOT, environment, pin, read, verify, write
from wr1784_runtime import push

from ex1890_exposure import OUT, SCOPE, WORK, checkpoint, cpu, load, receipt, remaining

REPORT = ROOT / "notes/EXPOSE_20261127.md"
PENDING = ROOT / "notes/pending/step1890_IDEAS_ROWS.md"
HISTORICAL = {
    ("FA", 600): "Read 1,024, 1887 replay",
    ("FB", 600): "Read 1,021, 1887 replay",
    ("FA", 480): "CPU cap, 1887",
    ("FB", 480): "Read 1,021, 1887",
    ("EN1", 600): "CPU cap, 1876",
}
POSITION = (("FA", 600), ("FB", 600), ("FA", 480), ("FB", 480), ("FA", 360),
            ("FB", 360), ("EN1", 600), ("EN1", 480))
SHUFFLE_WORDS = {
    "PILOT_READ_GATE": "The 360-letter FA shuffle was gated by the pilot miss.",
    "BUDGET_BLOCKED": "The full 360-letter FA shuffle allowance did not fit.",
    "CAPPED_UNRESOLVED": "The 360-letter FA shuffle returned no key before its cap and remains unresolved.",
    "PROVED_KEYLESS": "The 360-letter FA shuffle finished with a keyless certificate.",
    "KEY_FOUND": "The 360-letter FA shuffle returned a legal key.",
    "UNRESOLVED": "The 360-letter FA shuffle finished without a decision on key existence.",
}
NEXT = {
    "a": "Test a W4 reader that leaves low-exposure rows free and resolves them by elimination on fresh synthetic decks.",
    "b": "Test a W4 proposer that keeps legal alternatives for weakly constrained move rows, then replay-grade its menus on fresh synthetic decks.",
    "unresolved": "Run the full frozen FA 480 oracle-allocation pilot on a matching synthetic packet.",
}


def label(tag, quota, mode):
    return f"{tag}-{quota}-{mode}"


def link(name, title):
    return f"[{title}](../results/{OUT.name}/{receipt(name).name})"


def status(tag, quota, mode, run):
    key = label(tag, quota, mode)
    if trial := run["trials"].get(key):
        if trial["read"]:
            return f"Read {trial['certificate']['correct']:,}"
        if trial["certificate"]:
            return f"Replay key, {trial['certificate']['correct']:,} correct"
        return trial["reader_status"].replace("_", " ").capitalize()
    if mode == "frozen" and (tag, quota) in HISTORICAL:
        return HISTORICAL[tag, quota]
    if reason := run["skips"].get(key):
        return "Budget blocked" if "BUDGET" in reason else "Gated"
    if mode == "frozen" and (tag, quota) == ("FA", 360):
        return "Gated in 1887"
    if tag in ("FA", "FB") and quota == 600:
        return "No oracle allocation"
    return "Allocation only"


def compare(deck, quota, metric, field):
    cells = [deck[mode].get(str(quota), {}).get("exposure") for mode in ("frozen", "oracle")]
    return " → ".join(str(cell[metric][field]) if cell else "—" for cell in cells)


def retain(run, plan):
    reads = [trial for trial in run["trials"].values() if trial["read"] and trial["allocation"] == "oracle"]
    lowest = min((trial["original_supplied"] for trial in reads), default=None)
    kept = []
    for tag, deck in plan["decks"].items():
        if trial := run["trials"].get(label(tag, lowest, "oracle")):
            if trial["read"]:
                arm = deck["oracle"][str(lowest)]
                kept.extend(verify(arm[kind]) for kind in ("packet", "mask"))
    preserve = {ROOT / entry["path"] for entry in kept} | {WORK / ".gitignore"}
    files = [file for file in WORK.rglob("*") if file.is_file()]
    removed = sum(file.stat().st_size for file in files if file not in preserve)
    for directory in WORK.iterdir():
        if directory.name == "inputs":
            for file in directory.iterdir():
                if file not in preserve:
                    file.unlink()
        elif directory.is_dir():
            rmtree(directory)
        elif directory not in preserve:
            directory.unlink()
    assert all(verify(entry) == entry for entry in kept)
    return lowest, kept, removed


def exposure_line(row):
    return f"{row['supplied_uses']}/{row['copied_uses']}/{row['original_adjacent']}/{row['effective_adjacent']}"


def wrong_rows(run):
    lines = []
    for name, trial in run["trials"].items():
        if trial["read"]:
            continue
        diagnosis = trial["diagnosis"]
        if not diagnosis:
            lines.append(f"- {name} had no completed proposal to replay-score.")
            continue
        actual = diagnosis["wrong_letters"]
        archived = diagnosis["historical_frozen_truly_wrong"]
        considered = sorted(set(actual) | set(archived))
        detail = []
        for x in considered:
            by_mode = diagnosis["exposure"][str(x)]
            exposures = " → ".join(exposure_line(by_mode[mode]) for mode in ("frozen", "oracle"))
            where = "both selected proposals" if x in actual and x in archived else (
                "this selected proposal" if x in actual else "archived frozen proposal")
            exact = diagnosis["starts_with_exact_planted_wrong_row"].get(str(x))
            menu = f", exact row in {exact}/{trial['starts_completed']} menus" if exact is not None else ""
            detail.append(f"{x} ({exposures}, {where}{menu})")
        result = (f"- {name} had {diagnosis['truly_wrong']} truly wrong selected rows "
                  f"out of {diagnosis['raw_wrong']} raw differences.")
        if detail:
            result += " " + ", ".join(detail) + "."
        levels = diagnosis["zero_and_low_rows"]
        frozen, oracle = (levels[mode]["original_adjacent"] for mode in ("frozen", "oracle"))
        result += (f" Across all 27 rows, zeros changed {frozen['0']} → {oracle['0']} "
                   f"and rows with at most two uses changed {frozen['2']} → {oracle['2']}.")
        lines.append(result)
    return lines


def write_report(run, plan, tracked, lowest, kept, removed):
    case_sentence = {
        "a": "Outcome (a) holds for FA at 480. The change in supply allocation rescued a read at "
             "the same 480-letter quota and per-case budgets. The result supports an exposure wall on this opened deck.",
        "b": "Outcome (b) holds for the tested pilot. The oracle allocation exposed every acting row, "
             "and the frozen proposer and reader still missed. This experiment leaves the wall with "
             "the proposer under the frozen repair budget. The selected proposal had five truly "
             "wrong rows, up from four in the archived allocation. The planted rows for 3 and 6 "
             "were absent from all 19 menus even though each of their nonterminal occurrences "
             "had the next letter supplied or copied.",
        "unresolved": "The full pilot did not run, so the comparison is unresolved.",
    }[tracked["verdict"]]
    readable = ("Readable synthetic text appeared under the oracle allocation." if tracked["new_reads"] else
                "The oracle allocation yielded no new readable synthetic text.")
    shuffle = run["shuffle"]
    shuffle_sentence = SHUFFLE_WORDS[shuffle["status"]]
    if "changed" in shuffle:
        shuffle_sentence += (f" It changed {shuffle['changed']} glyphs and used "
                             f"{shuffle['reader_cpu_seconds']:.2f} reader CPU seconds.")
    lines = [
        "# Exposure-balanced W4 supply · Step 1890",
        "",
        f"{readable} {case_sentence}",
        "",
        "## Setup and oracle allocation",
        "",
        "FA and FB matched the kept 600-letter packets and masks byte for byte. Their archived read "
        "keys reproduced 1,024 and 1,021 correct letters with exact nine-message replay. The three "
        "planted keys round-tripped all 3,081 letters. FA and FB at 480 and 360 matched the step 1887 "
        "packet and mask digests. EN1 at 600 matched the recorded step 1876 tied packet byte for byte.",
        link("STAGE0", "Setup and replay receipt"),
        "",
        "One-letter reset anchors count against the quota and provide zero adjacent pairs. Each longer "
        "reset-anchored prefix meets the historical arm's median prefix length. The original adjacent-pair "
        "minimum across all 27 rows stays zero because 7 FA rows, 8 FB rows, and 1 EN1 row never act. "
        "Before freeze, I optimized the minimum over the rows that act, then the count of distinct "
        "ordered adjacent pairs. The least frequent acting row occurs once on FA, three times on FB "
        "and once on EN1. One-worker CP-SAT certified both objectives for all six oracle masks. "
        "The oracle rule uses complete planted text to pick supply. The frozen proposal and reader "
        "received only the resulting crib, floor sites and synthetic ciphertext. EN1 at 600 uses the "
        "archived 1873 prefix draw as the frozen reference because that is the 1876 tied arm. "
        "On FA at 480, the contiguous proposal input stayed at 480 letters and copied supply fell "
        "from 97 to 89 cells.",
        link("STAGE1", "All masks, per-row histograms, optimality proofs and shuffle construction"),
        "",
        "| Deck | Supplied | Min. original adjacent uses, acting rows F → O | "
        "Distinct original adjacent pairs F → O | Frozen result | Oracle result |",
        "| --- | ---: | ---: | ---: | --- | --- |",
    ]
    for tag, quota in POSITION:
        deck = plan["decks"][tag]
        minimum = compare(deck, quota, "active_minimum", "original_adjacent")
        pairs = compare(deck, quota, "distinct_pairs", "original")
        lines.append(f"| {tag} | {quota} | {minimum} | {pairs} | "
                     f"{status(tag, quota, 'frozen', run)} | {status(tag, quota, 'oracle', run)} |")
    lines += [
        "",
        "## Reader and matched shuffle",
        "",
        f"The freeze reached origin at `{run['freeze_commit'][:12]}` before new W4 reader calls. "
        "A read required a legal key, at least 1,007 correct letters, and a fixed-schedule certificate "
        "for every difference. The entire step is opened synthetic calibration with zero owner-gate credit.",
        link("FREEZE", "Frozen protocol and pins"),
        "",
        "| Deck, supply and allocation | Completed starts | Proposal CPU s | Reader CPU s | Result |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for name, t in run["trials"].items():
        tag, quota, mode = name.split("-")
        lines.append(f"| {tag}, {quota}, {mode} | {t['starts_completed']} | "
                     f"{t['proposal_cpu_seconds']:.2f} | {t['reader_cpu_seconds']:.2f} | "
                     f"{status(tag, int(quota), mode, run)} |")
    lines.extend(("", shuffle_sentence, link("RUN", "Trial outcomes and reconstructible replay witnesses"), ""))
    if tracked["verdict"] == "b":
        lines.extend(("A missed pilot leaves the 360-letter Finnish trials, EN1 and the shuffle gated. "
                      "The experiment changes the shapes of supplied prefixes and their copied cells together. "
                      "The result applies to this frozen allocation rule and menu.", ""))
    diagnoses = wrong_rows(run)
    if diagnoses:
        lines += [
            "For each row, the figures give originally supplied uses, copied uses, original "
            "adjacent uses and effective adjacent uses, in frozen → oracle order.",
            "",
            *diagnoses,
            "",
        ]
    lines += [
        "## Accounting and retention",
        "",
        f"Started at {read(receipt('START'))['utc']} by the awake clock. The run ended at "
        f"{run['awake_seconds']:.2f} awake seconds and charged {run['measured_cpu_seconds']:.2f} measured CPU seconds. "
        f"With the status-formatter retry conservatively charged at "
        f"{run['unmeasured_first_optimizer_attempt_cpu_upper_bound']:.2f} CPU seconds, the upper charge was "
        f"{run['total_cpu_upper_bound']:.2f} CPU seconds before closeout. Removed {removed:,} owned scratch bytes.",
        "",
    ]
    if kept:
        lines.append(f"Kept {len(kept)} packet and mask files for reads at {lowest} letters "
                     f"under `generated/expose_1890/inputs/` ({sum(item['bytes'] for item in kept):,} bytes).")
    else:
        lines.append("Kept no new packets or masks. The inherited packets remain available in their original directories.")
    lines += [
        "Packet regeneration uses the archived public source digests and deck seeds in the setup receipt. "
        "Apply the recorded prefix cuts and then the unchanged copy rule to reproduce the packet and mask "
        "digests. Replay witnesses record changes to the regenerated synthetic planted keys.",
        link("STAGE4", "Retention and closeout checkpoint"),
        "",
        "| UTC date | Step | Solver and menu | Allocation | Known letters and result | Budget |",
        "| --- | ---: | --- | --- | --- | --- |",
        f"| {tracked['date']} | 1890 | {tracked['solver_menu']} | {tracked['allocation']} | "
        f"{tracked['result']} | {tracked['budget']} |",
        "",
        link("TRACKED_ROW", "Tracked number"),
        "",
        f"NEXT: {NEXT[tracked['verdict']]}",
        "",
    ]
    REPORT.write_text("\n".join(lines))


def finish():
    run, plan = (read(receipt(name)) for name in ("RUN", "STAGE1"))
    assert run["status"] == "COMPLETE" and remaining() > 0
    checkpoint("STAGE4_START", status="RUNNING")
    pilot = run["trials"].get("FA-480-oracle")
    verdict = "a" if pilot and pilot["read"] else "b" if pilot else "unresolved"
    reads = [name for name, trial in run["trials"].items() if trial["read"]]
    observed = [f"{name.replace('-', ' ')} {'read' if trial['read'] else 'miss'}"
                for name, trial in run["trials"].items()]
    result = " · ".join(observed) if observed else "Pilot gated by remaining budget"
    tracked = checkpoint(
        "TRACKED_ROW", date="2026-11-27", step=1890, scope=SCOPE, opened=True, oracle_allocated=True,
        solver_menu="1791 W4, wr1784@5abe84da8, supplied floor sites, 1876 copy ties, 19 starts",
        allocation="Oracle-balanced prefixes with frozen-allocation references", result=result,
        by_arm={label(tag, quota, mode): status(tag, quota, mode, run)
                for tag, quota in POSITION for mode in ("frozen", "oracle")},
        shuffle=run["shuffle"]["status"], verdict=verdict, new_reads=reads,
        budget="1,100 proposal and 1,500 reader CPU s per deck, 1,500 shuffle reader CPU s, "
               "15,000 CPU s total and two workers",
        measured_cpu_seconds=run["measured_cpu_seconds"])
    lowest, kept, removed = retain(run, plan)
    write_report(run, plan, tracked, lowest, kept, removed)
    readable = ("Readable synthetic text appeared under oracle-balanced supply." if reads else
                "Oracle-balanced supply yielded no new readable synthetic text.")
    conclusion = ("The 480-letter FA pilot read where the frozen allocation missed." if verdict == "a" else
                  "The 480-letter FA pilot exposed every acting row and missed within the frozen budget."
                  if verdict == "b" else "The remaining budget did not admit the FA pilot.")
    pending = [
        "<!-- BEGIN_EXPOSE_1890 -->",
        "## Step 1890 · EXPOSE",
        "",
        f"{readable} {conclusion}",
        "",
        "| Tier / step | Hypothesis and expected observation | Test | Result |",
        "| --- | --- | --- | --- |",
        "| 1 / 1890 | Giving acting move rows adjacent uses should rescue the FA 480-letter miss. | "
        "Opened oracle pair-balanced supply with the same W4 menu, floor sites and copy ties. | "
        f"{result}. {SHUFFLE_WORDS[run['shuffle']['status']]} [Report](../EXPOSE_20261127.md) |",
        "| 1 / 1890 tracked | 2026-11-27 · opened oracle allocation, 1791 W4 and wr1784@5abe84da8. | "
        "19 starts, 1,100 proposal and 1,500 reader CPU s per deck. | "
        f"{tracked['measured_cpu_seconds']:.2f} measured CPU s. "
        "[Tracked row](../../results/expose_1890_20261127/ex1890_TRACKED_ROW.json) |",
        "",
        "<!-- END_EXPOSE_1890 -->",
        "",
    ]
    PENDING.write_text("\n".join(pending))
    checkpoint("STAGE4", status="COMPLETE", opened=True, oracle_allocated=True, lowest_kept=lowest,
               retained=kept, removed_bytes=removed, cpu_seconds_including_closeout=round(
                   run["measured_cpu_seconds"] + cpu(), 6), tracked_row=pin(receipt("TRACKED_ROW")))
    try:
        environment(WORK / "tmp")
        return push("Report the step 1890 oracle-balanced W4 results",
                    [REPORT, PENDING, OUT, ROOT / "scripts/ex1890_close.py"])
    finally:
        rmtree(WORK / "tmp")


if __name__ == "__main__":
    environment(WORK / "tmp")
    print("Pushed", finish(), flush=True)
