"""Summarize the paired Noita experiment without publishing any puzzle text."""
from collections import Counter

from sp1515_run import GIB, LB, OUT, ROOT, WORK, checkpoint, read, verify


def values(stage):
    rows = [(label, "Unchanged", row) for label, row in stage[0]["cases"].items()]
    for label, item in stage[1]["cases"].items():
        if label not in stage[0]["cases"]:
            rows.append((label, "Unchanged", item["baseline"]))
        rows.extend((label, arm, row) for arm, row in item["arms"].items())
    return rows


def display(label):
    return label[:-1] + " " + label[-1] if label[-1:].isdigit() else label


def describe_time(row):
    endpoint = {"CAPPED": "time cap", "TEXT_LIMIT": "text cap", "EXHAUSTED": "exhausted",
                "UNSAT": "UNSAT", "UNSAT_ROOT": "UNSAT at root"}.get(row["status"], "invalid")
    end = f"{endpoint} at {row['endpoint_awake_s']:.1f} s"
    hit = row["first_qualifying_s"]
    return end if hit is None else f"{hit:.1f} s first qualifying, {end}"


def numbers(row):
    value = row["best_correct"]
    return f"{value:,}" if value is not None else "—"


def grade(row):
    c1 = row["c1"]
    correct = c1["correct"]
    return "Abstained" if correct is None else f"{c1['rule']}, {correct:,}"


def table(rows):
    lines = ["| Case | Arm | Solve time and endpoint | SAT decisions / conflicts | Best of 1,027 | C1 grade |",
             "| --- | --- | --- | ---: | ---: | --- |"]
    for label, arm, row in rows:
        sat = row["sat"] or {}
        effort = f"{sat.get('decisions', 0):,} / {sat.get('conflicts', 0):,}" if sat else "—"
        lines.append(f"| {display(label)} | {arm} | {describe_time(row)} | {effort} | {numbers(row)} | {grade(row)} |")
    return "\n".join(lines)


def headline(pilot, paired):
    if pilot["status"] == "REPEAT_SOLVED":
        return ("German 1 cleared 98% on the unchanged repeat. The original miss was sensitive to "
                "the fixed-time run, so the pilot stopped before swaps.")
    if pilot["status"] != "PASS":
        return "The pilot did not establish a reproducible stall with a solved contrast."
    names = {label: row["verdict"] for label, row in paired["cases"].items()}
    parts = []
    for label, value in names.items():
        name = display(label)
        parts.append(f"{name} solved on repeat" if value == "repeat solved" else
                     f"{name} had an invalid repeat" if value == "invalid repeat" else
                     f"{name} was {value}")
    return "The paired experiment found that " + " and ".join(parts) + "."


def next_task(pilot, paired):
    verdicts = {row["verdict"] for row in paired["cases"].values()}
    if pilot["status"] == "REPEAT_SOLVED":
        return "Compare an equal-budget restart schedule against uninterrupted E+P on fresh synthetic practice puzzles."
    if verdicts == {"text-driven"}:
        return "Test suffix letter ordering under an equal budget on fresh crossed text-and-key practice puzzles."
    if "key-driven" in verdicts and "text-driven" not in verdicts:
        return "Compare restart and branch ordering for a held-out set of key swaps under the same total search budget."
    return "Cross several fresh keys with the same fresh suffixes to measure the text–key interaction at a fixed search budget."


def predictor_text(stage):
    if stage["status"] != "COMPLETE":
        return "The predictor remained unevaluated because the protocol required a clear directional verdict."
    all_rows = stage["metrics"]["all"]
    archive, swap = (stage["metrics"][group] for group in ("archive", "swap"))
    return (f"The visible predictor was the fraction of hidden ciphertext positions whose glyph "
            f"was absent from that message's visible ciphertext prefix. AUC was {all_rows['auc']:.3f} "
            f"across {all_rows['stalls']} stalls and {all_rows['solves']} solves "
            f"(blocked shuffled-label $p={all_rows['p']:.3f}$ across {all_rows['permutations']:,} assignments). "
            f"Archive AUC was {archive['auc']:.3f} and swap AUC was {swap['auc']:.3f}. "
            "Archive labels use their original 600–1,200 second budgets, and swap siblings share a parent.")


def implication(pilot, paired):
    directions = {row["verdict"] for row in paired["cases"].values()} & {"text-driven", "key-driven"}
    if pilot["status"] == "REPEAT_SOLVED":
        return "The unchanged reversal makes equal-budget restarts the next engine comparison for lanes 1–2."
    if directions == {"text-driven"}:
        text = ("For lanes 1–2, German 1 motivates an equal-budget test of suffix-letter branch order.")
        if any(row["verdict"] == "mixed" for row in paired["cases"].values()):
            text += (" English 1 also motivates a key-branch restart comparison on the same crossed "
                     "practice plants.")
        return text + " The unseen-glyph score showed little separation on the swaps."
    if directions == {"key-driven"}:
        return ("For lanes 1–2, the key-driven case supports testing restart schedules and key branch order "
                "under the same total budget. The suffix interventions kept each original key and crib intact.")
    return ("The paired outcomes support testing whether text and key interact before lanes 1–2 choose "
            "between restart or suffix-order changes.")


def report():
    stage = [read(OUT / f"STAGE{i}.json") for i in range(1, 4)]
    pilot, paired, pred = stage
    rows = values(stage)
    children = [read(path) for path in sorted((WORK / "runs").glob("*/*_child/child.json"))]
    assert all(row["reaped"] for row in children)
    original = read(LB / "STAGE2_POOLS.json")["cases"]
    repeated = read(OUT / "PILOT_POOLS.json")["cases"]
    same_pools = {}
    for label, index in (("German1", "p0"), ("German2", "p2")):
        old = read(verify(original[index]["output"]))["certificates"]
        new = read(verify(repeated[label + "-original"]["output"]))["certificates"]
        same_pools[label] = [row["text_sha256"] for row in old] == [row["text_sha256"] for row in new]
    resources = checkpoint("CLOSEOUT", status="CHECKED", children=len(children),
                           pilot_ordered_certificate_hashes_match=same_pools,
                           min_free_before_child=min(row["free_bytes_before"] for row in children),
                           peak_child_rss=max(row["peak_rss_bytes"] for row in children),
                           watchdogs=dict(Counter(row["watchdog"] for row in children if row["watchdog"])))
    recovered = sum(row["c1"]["correct"] == 1027 for _, _, row in rows)
    prefix = (f"Readable synthetic text appeared, with all 1,027 letters selected by C1 in "
              f"{recovered} runs. ") if recovered else (
              "Readable synthetic text appeared. " if any(row["solve"] for _, _, row in rows) else "")
    lead = prefix + headline(pilot, paired)
    report_path = ROOT / "notes/STALLPAIR29_20261120.md"
    receipt_path = "../results/stallpair29_1515_20261120/"
    omissions = paired.get("omissions", {})
    omitted = " ".join(
        (f"{display(name)} was dropped with {paired['remaining_seconds']/60:.1f} awake minutes "
         "left. Its original repeat, four swaps, root exports and closeout required an 84-minute reserve.")
        if name == "Finnish1" else
        f"{display(name)} had a time-based omission." for name in omissions)
    notes = [
        "# STALLPAIR29 · Step 1515 · November 20, 2026",
        lead,
        table(rows),
        ("A solve means the pool contained a legal certificate with at least 1,007 correct letters. "
         "Every retained certificate re-encrypted all nine messages. The T arms kept the source work, "
         "key and crib while replacing suffix passages. The K arms kept all 1,027 letters and changed "
         "the key. Suffix splicing can change continuity and repetition across messages. "
         f"[Protocol]({receipt_path}PROTOCOL.md) · [Pilot]({receipt_path}STAGE1.json) · "
         f"[Paired outcomes]({receipt_path}STAGE2.json)"),
        ("German C1 used a model trained on the other opened German book with the frozen English "
         "worst-message cutoff. English C1 used its frozen assets. The archive covered 14 plant runs "
         "and four stalls. The engine and root exporter matched the 1510 hashes. The known-key "
         "check reproduced all 1,027 letters and nine messages. "
         + ("Both repeat pools matched the archived certificate order. " if all(same_pools.values()) else "")
         + f"[Checks]({receipt_path}STAGE0.json)"),
        (predictor_text(pred) + " " + implication(pilot, paired) + f" [Predictor]({receipt_path}STAGE3.json)"),
        (f"{omitted} The run began at 11:10:56 UTC and closed after {resources['awake_seconds']/60:.1f} "
         f"awake minutes. All {len(children)} children were reaped. Minimum disk headroom was "
         f"{resources['min_free_before_child']/GIB:.2f} GiB and peak RSS was "
         f"{resources['peak_child_rss']/GIB:.2f} GiB. Only synthetic puzzles were searched. "
         f"[Resources]({receipt_path}CLOSEOUT.json)").strip(),
        "NEXT: " + next_task(pilot, paired),
    ]
    report_path.write_text("\n\n".join(notes) + "\n")
    pending = ROOT / "notes/pending/step1515_IDEAS_ROWS.md"
    outcomes = " ".join(
        f"{display(label)} T1/T2 {numbers(item['arms']['T1'])}/{numbers(item['arms']['T2'])} and "
        f"K1/K2 {numbers(item['arms']['K1'])}/{numbers(item['arms']['K2'])}."
        for label, item in paired["cases"].items() if set(item["arms"]) == {"T1", "T2", "K1", "K2"})
    short = (f"German 1 repeated at {numbers(pilot['cases']['German1'])} of 1,027 and German 2 at "
             f"{numbers(pilot['cases']['German2'])}. {headline(pilot, paired)}")
    pending.write_text(
        "## Step 1515 · STALLPAIR29\n\n"
        f"{short} [Report](../STALLPAIR29_20261120.md)\n\n"
        "| ID | Setup and test | Result |\n"
        "| --- | --- | --- |\n"
        "| 1515-STALLPAIR29 | Tier 1. Repeat the frozen 29-card E+P solver and swap hidden text or "
        f"keys on reproducible practice stalls. | {headline(pilot, paired)} {outcomes} |\n"
        "| 1515-STALLPAIR29-PREDICTOR | Tier 1 diagnostic. Test unseen ciphertext glyph rate against "
        f"blocked label permutations after a directional verdict. | {predictor_text(pred)} |\n")
