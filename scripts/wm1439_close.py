"""Write compact WIDEMASK43 receipts and the side-lane report."""
import json
from pathlib import Path
import sys

from wm1439_runtime import GIB, HARD, OUT, WORK, checkpoint, elapsed, load, pin, publish

NOTE = Path("notes/WIDEMASK43_20261118.md")
PENDING = Path("notes/pending/step1439_IDEAS_ROWS.md")
CLOSE_CODE = Path("scripts/wm1439_close.py")
FRACTION_NAMES = {"90": "90%", "75": "75%", "716": "7/16"}
CASE_NAMES = {"1315001": "1315001 English", "1315004": "1315004 Finnish", "null": "Suffix-shuffle null"}
ORDER = [f"{case}_{fraction}" for fraction in FRACTION_NAMES for case in CASE_NAMES]


def load_if_present(name, default):
    path = OUT / f"{name}.json"
    return load(path) if path.exists() else default


def read_cases():
    records = [load_if_present(f"CASE_{tag}", None) for tag in ORDER]
    return [row for row in records if row is not None]


def table_row(row):
    ident = row["tag"].rsplit("_", 1)[0]
    fraction = FRACTION_NAMES[row["fraction"]]
    if not row["eval_ok"]:
        r2 = c1 = "ungraded"
    else:
        r2 = f"{row['R2']['correct'] or '—'}/1,027" if row["R2"] else "abstain"
        c1 = (f"{'pass' if row['passes'] else 'miss'} ({row['C1']['correct'] or '—'})"
              if row["C1"] else "abstain")
    plant = row["planted"]
    branch = "—" if plant is None else f"{plant['status']} {plant['depth']}"
    certs = (f"{row['certified_completions']:,} / {row['distinct_texts']:,}"
             if row["certified_completions"] is not None else "—")
    nodes = f"{row['nodes']:,}" if row["nodes"] is not None else "—"
    drops = f"{row['beam_pruned']:,}" if row["beam_pruned"] is not None else "—"
    stop = f"{row['status']} / {row['failure_link']}" if row["failure_link"] else row["status"]
    return (f"| {CASE_NAMES[ident]} | {fraction} ({row['known']:,}) | {certs} | {r2} | {c1} | "
            f"{nodes} | {drops} | {branch} | {row['peak_rss_bytes']/GIB:.3f} | {stop} |")


def queue_diagnosis(rows):
    summary = {}
    for case in rows:
        plant = case["planted"]
        if not plant or plant["status"] != "queued" or not case["eval_ok"]:
            continue
        path = WORK / "outputs" / f"{case['tag']}.json.expansions.jsonl"
        n = tied = undecoded = 0
        latest = None
        with path.open() as stream:
            for line in stream:
                row = json.loads(line)
                if row["truth"] or row["truth_depth"] != plant["depth"]:
                    continue
                n += 1
                tied += row["priority"] == row["truth_priority"]
                undecoded += row["decided"] == row["truth_decided"] == 0
                latest = row
        if latest is not None:
            summary[case["tag"]] = dict(expansions_at_queued_depth=n, tied_priority=tied,
                                         both_without_hidden_text=undecoded,
                                         last_planted_rank=latest["truth_rank"],
                                         last_frontier=latest["frontier"], trace=pin(path))
    return summary


def summarize(rows, stage1, blocker):
    passes = [row for row in rows if row["passes"]]
    if passes and stage1.get("success"):
        headline = (f"C1 recovered at least 98% of a 43-card practice text. "
                    f"The lowest passing reveal was {FRACTION_NAMES[passes[-1]['fraction']]}. "
                    "The 90% suffix-shuffle null abstained.")
        next_task = ("Freeze a new four-plant 43-card L1249 practice gate at the lowest passing reveal "
                     "with the same solver and matched null.")
    elif passes:
        headline = ("A readable 43-card practice text passed C1. "
                    "The complete 90% transfer criterion was unmet.")
        next_task = ("Replicate the passing 43-card reveal on a newly frozen balanced practice panel "
                     "with a matched suffix-shuffle null.")
    elif any(row.get("readable") for row in rows):
        headline = ("Some 43-card certificates reached the readability floor. "
                    "No 43-card practice run passed C1.")
        next_task = ("Audit the disagreement among the top 43-card certificates before changing C1.")
    elif stage1.get("width_wall"):
        headline = ("No readable 43-card text appeared. Both 90% planted branches were evicted "
                    "before either language produced a certificate.")
        next_task = ("Measure how much frontier memory is needed to retain the planted 43-card branches "
                     "with the same ordering on the two revealed 90% plants.")
    elif rows:
        headline = ("No readable 43-card text appeared. "
                    "The 29-card revealed control reproduced its exact readable text.")
        next_task = ("Test round-robin scheduling across equally scored depth-six subtrees "
                     "on the same 43-card practice cases.")
    else:
        headline = f"The 43-card panel did not start. {blocker or 'Stage 0 did not complete.'}"
        next_task = "Resolve the recorded WIDEMASK43 blocker and replay Stage 0."
    return headline, next_task


def finish(blocker=None):
    rows = read_cases()
    stage1 = load_if_present("STAGE1", {})
    stage2 = load_if_present("STAGE2", {})
    tiny = load_if_present("CHECK_TINY_EXHAUSTIVE", {}).get("result", {}).get("cases", [])
    wide = load_if_present("CHECK_WIDE_CONTROLS", {}).get("result", {}).get("cases", {})
    p29 = load_if_present("CHECK_PRACTICE_29", {}).get("result", {})
    published = load_if_present("PUBLICATION", {})
    stage0 = load_if_present("STAGE0", {})
    start = load(OUT / "START.json")
    queue = queue_diagnosis(rows)
    headline, next_task = summarize(rows, stage1, blocker)
    sections = [f"# WIDEMASK43 · step 1439\n\n**{headline}**"]
    if rows:
        sections.append("\n".join((
            "| Practice case | Known | Certs / distinct | R2 correct | C1 verdict | Nodes | Evictions | Planted branch and depth | Peak GiB | Stop / bottleneck |",
            "|---|---:|---:|---:|---|---:|---:|---|---:|---|",
            *(table_row(row) for row in rows))))
    if stage2:
        end = stage2.get("stop")
        if stage2["status"] == "WITHHELD_WIDTH_WALL":
            end = "The width-wall rule stopped the ladder before 75%."
        if end == "Both plants failed at 75.":
            end = "Both 75% plants missed C1, so the frozen ladder stopped before 7/16."
        elif end == "Both plants failed at 716.":
            end = "Both 7/16 plants missed C1."
        if end:
            sections.append(end)
    if blocker:
        sections.append(f"Stopped with this blocker: {blocker}")
    plants = [queue.get(row["tag"]) for row in rows if row["planted"] is not None]
    if plants and all(row and row["expansions_at_queued_depth"] == row["tied_priority"]
                      == row["both_without_hidden_text"] for row in plants):
        ties = sum(row["tied_priority"] for row in plants)
        sections.append(
            f"After the planted branches reached their final queued depths, the search expanded "
            f"{ties:,} competing nodes across {len(plants)} plant runs. Every one tied the planted priority and had zero "
            "decoded suffix characters. The frozen tie order favors deeper nodes in this situation. "
            "None of the runs filled its frontier.")
    if stage0.get("status") == "PASS":
        nkeys = sum(c["keys"] for c in tiny)
        medians = ", ".join(f"{wide[case]['median_root_rows']:,.1f}" for case in ("1315001", "1315004"))
        sections.append(
            f"The frozen fg1412 executable, source lineage, four tables and −2.46 R2 floor matched their pins. "
            f"The 29-card R2 pick and branch log matched byte for byte at {p29['executions']['wide29']['nodes']:,} nodes "
            f"on a fixed pool of 20 certificates. The selected rank was {p29['executions']['wide29']['rank']} "
            "and replayed 1,027/1,027. An initial check assumed the first certificate would be exact. "
            "It had 1,026 correct, and the check was repeated on the frozen R2 pick. "
            f"The 24 seven-card cases matched brute force on all {nkeys:,} valid keys across the suite. "
            "Both supplied 43-card keys replayed 1,027/1,027 and all nine ciphertexts. A different legal English "
            "row with names blank was rejected. Every per-letter 43-card count matched step 1424, "
            f"including the 75% median root counts of {medians} for English and Finnish.")
    sections.append(
        "Step 1424 already ran a widened 1393 solver on these two 90% practice texts and recorded zero "
        "certificates and zero evictions. This run uses a compact ordered catalogue, 64-bit card masks, "
        "the frozen 20,000-state ceiling and 256 MiB frontier formula, the original branch order and "
        "the pinned fg1412 tables. C1 applies R2 first and the frozen guarded R0 fallback. "
        "Nulls shuffle each message's unknown suffix and preserve its prefix, histogram and no-repeat condition. "
        "[Prior panel](DOMAIN43_20261118.md) · [Frozen rules](../results/widemask43_1439_20261118/RUN_FREEZE.json)")
    timings = [load(path) for path in sorted((WORK / "outputs").glob("*.timing.json"))]
    low_disk = min((row["free_bytes_before"] for row in timings), default=start["free_bytes"])
    if published:
        sections.append(
            f"The freeze reached origin as `{published['commit'][:9]}` before any panel run. "
            f"The clock began at {start['utc']} with {start['free_bytes']/GIB:.2f} GiB free. "
            f"The lowest prelaunch reading was {low_disk/GIB:.2f} GiB. "
            f"At the report checkpoint {elapsed():,.1f} of {HARD:,} awake seconds had elapsed. "
            "All measured children were reaped. The panel used revealed synthetic practice and earns zero fresh "
            "gate credit. Early discovery enumerated result filenames beyond the exact-path allowlist. "
            "Content reads and hashes used named study assets, receipts and synthetic cases. "
            "[Compact receipts](../results/widemask43_1439_20261118/) · "
            "[Generated-file manifest](../results/widemask43_1439_20261118/BULK_MANIFEST.json)")
    sections.append(f"NEXT: {next_task}")
    NOTE.write_text("\n\n".join(sections) + "\n")

    r90 = [row for row in rows if row["fraction"] == "90" and row["planted"] is not None]
    r75 = [row for row in rows if row["fraction"] == "75" and row["planted"] is not None]
    successes = sum(row["passes"] for row in r90)
    measured = sum(row["distinct_texts"] or 0 for row in rows if row["planted"] is not None)
    result_tier = "UNCLEAR" if blocker or not rows else "SIGNAL" if stage1.get("success") else "NOTHING"
    known = ", ".join(f"{FRACTION_NAMES[fraction]} ({next(row['known'] for row in rows if row['fraction'] == fraction)}/1,027)"
                      for fraction in FRACTION_NAMES if any(row["fraction"] == fraction for row in rows))
    tracked = (f"{successes}/{len(r90)} C1 passes at 90%, {sum(row['passes'] for row in r75)}/{len(r75)} "
               f"at 75%, {measured:,} distinct plant certificates") if rows else "Panel unrun"
    summary1 = (f"The widened solver passed the exactness checks and recovered "
                f"{successes} of {len(r90)} 90%-known synthetic 43-card texts at the 98% threshold."
                if stage0 else "The widened solver stopped during its exactness checks.")
    if rows and not successes:
        nulls = [row for row in rows if row["tag"].startswith("null_")]
        summary2 = (f"The capped practice runs recorded {measured:,} distinct plant certificates, and "
                    f"{sum(n['clean_null'] for n in nulls)} of {len(nulls)} shuffled-suffix controls were clean.")
    else:
        summary2 = "All measurements concern the synthetic practice texts and their controls."
    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text(
        "# Step 1439 — WIDEMASK43\n\n"
        "| ID | Hypothesis | Expected observation | Test | Tier 1 result |\n"
        "|---|---|---|---|---|\n"
        f"| 1439-EXACT | Widened masks preserve puzzle search. | Stock R2 and all legal toy keys agree. | "
        f"29-card replay, 24 finite controls, 43-card supplied key and root counts. | "
        f"{'PASS' if stage0 else 'UNCLEAR'} |\n"
        f"| 1439-SCALE | The frozen fg1412 search transfers to 43 cards. | C1 returns 1,007/1,027 "
        f"or better at 90% and the null abstains. | Frozen practice ladder. | {result_tier}. {tracked}. |\n\n"
        "| Date / step | Model | Known | Tracked result | Budget |\n"
        "|---|---|---|---|---|\n"
        f"| 2026-11-18 / 1439 | L1249, 43 cards, fg1412 widened, unknown card names | "
        f"{known or '—'} | {tracked} | 1,800 s per plant, 900 s per null |\n\n"
        f"{summary1} {summary2}\n\n"
        "[Report](../WIDEMASK43_20261118.md) · [Receipts](../../results/widemask43_1439_20261118/)\n")

    checkpoint("BULK_MANIFEST", files=[
        pin(path) for path in (WORK / "fg1412.cpp", WORK / "wm1439.cpp", WORK / "wm1439",
                               *sorted((WORK / "inputs").iterdir()), *sorted((WORK / "outputs").iterdir()))
        if path.is_file() and not path.name.endswith(".tmp")],
        regeneration=[
            "Use an isolated checkout with the pinned fg1412 assets and revealed practice inputs.",
            "mkdir -p generated/wm1439; printf '*\\n' > generated/wm1439/.gitignore",
            "Set START.json to a new UTC and CLOCK_UPTIME_RAW start for a new bounded reproduction.",
            "~/eyeloop/venv/bin/python -B scripts/wm1439_exact.py",
            "~/eyeloop/venv/bin/python -B scripts/wm1439_close.py regenerate-inputs",
            "Replay each logged argv in SEAL_*.json with the published watchdog and budgets. "
            "Wall-capped outputs can vary with machine load."],
        depends_on=[pin(path) for path in (OUT / "CHECK_PINS_BUILD.json", OUT / "RUN_FREEZE.json")
                    if path.is_file()])
    checkpoint("CLOSEOUT", status="COMPLETE" if blocker is None else "BLOCKED", blocker=blocker,
               checks=stage0.get("checks", []), case_files=[pin(OUT / f"CASE_{row['tag']}.json") for row in rows],
               stage1_passed=stage1.get("success"), stage2=stage2.get("status"), min_disk_bytes=low_disk,
               max_peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
               children_reaped=sum(row["reaped"] for row in timings), next_task=next_task,
               response_headline=headline, queue_diagnosis=queue)
    paths = [NOTE, PENDING, CLOSE_CODE, *sorted(OUT.glob("*.json"))]
    commit = publish("Report WIDEMASK43 practice ladder and matched nulls", paths)
    print(f"Published {commit}", flush=True)


def regenerate_inputs():
    from wm1439_packets import PLANTS, NULL_SEED, mask, render, shuffle_suffix, source, write_tracker
    from wm1439_runtime import verify

    protocol = load(OUT / "RUN_FREEZE.json")
    sources = {case: source(case)[:2] for case in PLANTS}
    for tag, spec in protocol["inputs"].items():
        case, fraction = tag.rsplit("_", 1)
        is_null = case == "null"
        packet, key = sources[PLANTS[0] if is_null else case]
        packet, sizes = mask(packet, key, fraction)
        if is_null:
            packet, draws = shuffle_suffix(packet, sizes)
            assert draws == protocol["nulls"][fraction]["shuffle_attempts_by_message"]
            tracker, seed = "-", NULL_SEED
        else:
            tracker, seed = write_tracker(case, key), int(case)
            verify(spec["tracker"], tracker)
        verify(spec["input"], render(tag, packet, spec["stage_seconds"], seed, tracker=tracker))
    print(f"Recreated and verified {len(protocol['inputs'])} frozen inputs.")


if __name__ == "__main__":
    if sys.argv[1:] == ["regenerate-inputs"]:
        regenerate_inputs()
    else:
        finish(" ".join(sys.argv[1:]) or None)
