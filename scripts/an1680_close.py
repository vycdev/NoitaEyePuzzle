"""Record the step 1680 decision and fold pending rows into the shared ledger."""

import re

from an1680_run import ARCHIVE, OPENED, OUT, PILOTS, PLANTS, ROOT, SOURCE, WORK, clock, read
from ft1578_runtime import environment, pin

NOTE = ROOT / "notes/ANNEAL37_20261123.md"
LEDGER = ROOT / "notes/IDEAS.md"
LINK = "../results/anneal37_1680_20261123"
NEXT = "Test the archived 1266 smoother as an initializer for the 1283 annealer on the two opened 37-card practice packets."
TITLE = "## Step 1680 · ANNEAL37"


def receipt(name):
    return read(OUT / f"{name}.json")


def tracked_case(row=None):
    row = row or {}
    timing = row.get("timing", {})
    grade = row.get("grade", {})
    return dict(c1_rule=None, ciphertext_equivalent=grade.get("ciphertext_equivalent"),
                cpu_seconds=timing.get("cpu_seconds"), hidden_correct=grade.get("hidden_correct"),
                known_letters=960, leaf_open=None, letters_correct=grade.get("correct"),
                messages_replayed=grade.get("messages"), peak_rss_bytes=timing.get("peak_rss_bytes"),
                prefix_models=None, root_open=None, seconds=timing.get("awake_seconds"), silent=None,
                status=row.get("status", "PILOT_STOP"), unreadable_prefix_models=None,
                witness_seconds=row.get("witness_awake_s"))


def fold(summary):
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    original = LEDGER.read_text()
    assert TITLE not in original
    sections, pins = [], []
    for path in pending:
        spec = pin(path)
        sections.append(f"<!-- FOLDED1680 {spec['path']} {spec['sha256']} -->\n" +
                        re.sub(r"(?<=\]\()\.\./", "", path.read_text()).strip())
        pins.append(spec)
    temp = WORK / "tmp/IDEAS.md"
    temp.write_text("\n\n".join([summary, *sections, original]))
    temp.replace(LEDGER)
    for path in pending:
        path.unlink()
    return pins


def pilot_points(row):
    trace = row["progress"]
    choices = [trace[0], *(min(trace, key=lambda r: abs(r["seconds"] - target)) for target in (30, 300)), trace[-1]]
    return " → ".join(f"{p['violated']}/{p['correct_rows']}" for p in choices)


def close():
    environment(WORK / "tmp")
    clock("CLOSE_START", status="RUNNING")
    start, first, tiny, pilot = (receipt(name) for name in ("START", "STAGE0", "STAGE1", "STAGE2"))
    assert first["status"] == tiny["status"] == "PASS"
    assert pilot["status"] == "STOP" and not pilot["continue_to_hybrid"] and not pilot["exact_english_replay"]
    rows = pilot["cases"]
    assert all(row["status"] == "TIME_CAP" for row in rows.values())
    finnish, english = (rows[tag] for tag in PILOTS)
    reason = "FI0 produced no legal replay and the English best key exceeded 19 violated supplied letters."
    stage3 = clock("STAGE3", status="SKIPPED", reason=reason,
                   gates={tag: "NOT_RUN" for tag in ("pilot-en-960", "fi0-960", "fi0-960-shuffle", "fi1-960-shuffle")})
    clock("STAGE4", status="SKIPPED", reason="Opened hybrid gate did not run.", freeze_commit=None,
          unopened=[*PLANTS, *(f"{tag}-shuffle" for tag in PLANTS)], answer_files_opened=[])
    deleted = []
    for path in WORK.rglob("*"):
        if not path.is_symlink() and path.is_file() and path.stat().st_size > 2**30:
            deleted.append(pin(path))
            path.unlink()
    for tag in PILOTS:
        # These two files only export already-opened truth for the round-trip check.
        for suffix in (".known.key", ".known.native"):
            path = WORK / f"{tag}{suffix}"
            if path.exists():
                deleted.append(pin(path))
                path.unlink()
    kept = [pin(path) for path in sorted(WORK.iterdir()) if path.is_file() and path.name != ".gitignore"]
    protocol = clock("OPENED_PROTOCOL", status="RETAINED", stage2_start=pin(OUT / "STAGE2_START.json"),
                     source=[pin(SOURCE), pin(ROOT / "scripts/tq1283_search.cpp"), pin(ROOT / "scripts/an1680_run.py")],
                     inputs={tag: first["adapted"][tag] for tag in OPENED}, models=first["models"],
                     archive=pin(ARCHIVE), sealed_protocol_committed=False,
                     alphabet_sources=[pin(ROOT / f"scripts/{p}.py") for p in ("tq1283_common", "cr1413_prepare")],
                     search="Stock 1283 annealing score, proposals, restarts, and seed 1283. Random legal start. "
                            "Keep the fewest supplied-letter violations seen, breaking ties by annealing score. "
                            "Stop early on the first fully readable candidate that satisfies every supplied letter.",
                     reproduce="/Users/vycdev/eyeloop/venv/bin/python -B scripts/an1680_run.py from a clean step work area; "
                               "requires archived v2 tables and opened 1668 packets. Wall-dependent proposal counts.")
    retained = clock("RETENTION", status="RECORDED", retained=kept, removed=deleted,
                     retained_bytes=sum(spec["bytes"] for spec in kept), opened_protocol=pin(OUT / "OPENED_PROTOCOL.json"),
                     sealed_packets_and_answers="Preserved in the 1668 archive; English cases unused.")
    timed_children = [first["compiler"], *(r["timing"] for r in first["controls"].values()),
                      *(row["timing"] for row in rows.values())]
    cpu = sum(row["cpu_seconds"] for row in timed_children)
    prior = read(ROOT / "results/sealed37_1668_20261123/TRACKED_ROW.json")
    cases = {tag: tracked_case(rows.get(tag)) for tag in prior["cases"]}
    clock("TRACKED_ROW", status="ANNEAL37-OPENED-PILOT-STOP", date="2026-11-23", step=1680, version="L1249",
          cards=37, letters_supplied=960, total_letters=1027, readers="floor(37*x/27) for x=0..26",
          solver="Step 1283 letter-model annealer, random legal start; planned step 1674 phase-only hybrid",
          pilot_awake_budget_s=900, plant_and_shuffle_awake_budget_s=1800, plant_awake_budget_s=2400,
          shuffle_awake_budget_s=1800, minimum_correct=1026, equivalence_required=True,
          all_four_plants_required=True, qualified=False, owner_gate_credit=0, eye_runs=0,
          pilot=tracked_case(english), cases=cases, sealed_panel_plants_scheduled=0, sealed_panel_reads=0,
          sealed_panel_shuffles_scheduled=0, sealed_panel_shuffles_silent=0, prior_1668_sealed_finnish_reads=2,
          extension=dict(status="SKIPPED", cases=None, reads=None, silent=None), next=NEXT)

    table = ["| Opened plant | Violations / correct move rows at 0, 30, 300 s, and finish | Awake s | CPU s | Result |",
             "| --- | --- | ---: | ---: | --- |"]
    for label, row in (("Finnish FI0", finnish), ("English pilot", english)):
        timing = row["timing"]
        table.append(f"| {label} | {pilot_points(row)} | {timing['awake_seconds']:.2f} | "
                     f"{timing['cpu_seconds']:.2f} | Time cap, no legal replay |")
    origin = first["origin"]
    awake_span = pilot["awake_seconds"] - receipt("STAGE2_START")["awake_seconds"]
    proposals = sum(row["proposals"] for row in rows.values())
    most_rows = [max(point["correct_rows"] for point in row["progress"]) for row in (finnish, english)]
    note = [
        "# ANNEAL37 · 37-card practice search · November 23, 2026",
        "",
        "**No readable ending was recovered.** The 1283 letter-model annealer timed out on both opened practice "
        "plants. The English key remained far from the 2% continuation threshold. The SAT hybrid and sealed "
        f"English panel stayed closed. [Tracked row]({LINK}/TRACKED_ROW.json)",
        "",
        f"In the archived 29-card run, the 1266 smoother supplied a legal key matching {origin['warm_forced_hits']} "
        f"of 766 supplied letters, with {origin['warm_same_rows']} of the final 27 move rows. It could not read "
        f"the full packet. The annealer finished the legal English replay {origin['annealer_selected_at_native_s']:.3f} s "
        "after starting from that proposal. For the 37-card pilot I used the annealer's random legal start to "
        "measure its own contribution. It kept the historical four-gram tables, score, move proposals, assignment "
        f"proposals, and restart schedule. [Adapter and archive check]({LINK}/STAGE0.json)",
        "",
        "The native adapter matched the floor-spaced readers, identity row, alphabet, and per-message reset. "
        "Both known-key controls matched all 960 supplied letters and replayed all nine messages in both directions. "
        f"The acceptance check matched {tiny['literal_keys']:,} literal key checks on six 5–7-card cases. "
        "It accepted three planted replays, rejected nine illegal-key probes, and accepted no keys on three shuffles "
        f"that still had legal prefixes. [Correctness]({LINK}/STAGE1.json)",
        "",
        *table,
        "",
        "Counts track the key with the fewest violations seen so far, with the annealing score breaking ties. "
        "The controller counted its correct move rows against opened answers after both searches exited. "
        f"The highest move-row counts on those checkpoints were {most_rows[0]}/27 for Finnish and {most_rows[1]}/27 for English. "
        f"The two workers evaluated {proposals:,} proposals in {awake_span:.2f} awake seconds together. "
        "The 900-second gate required a Finnish legal replay or at most 19 English violations. "
        f"Neither passed. [Full curves]({LINK}/STAGE2.json)",
        "",
        "The opened English and Finnish SAT plant gates had 2,400-second caps. Both Finnish shuffle gates had "
        f"1,800-second caps. All four were skipped. No English sealed packet or answer was opened. "
        f"The archived Finnish results remain prior evidence. [Opened gates]({LINK}/STAGE3.json) · "
        f"[Sealed decision]({LINK}/STAGE4.json)",
        "",
        f"Started {start['utc']} UTC on the Mac awake clock. Supervised children used {cpu:,.2f} CPU seconds, "
        f"including compilation and the two supplied-key checks. The retained {retained['retained_bytes']:,} bytes "
        "include both best near-keys and their checkpoint traces for diagnosis, the runnable adapter inputs and "
        f"native executable. This was synthetic practice and earned zero Eye recovery "
        f"credit. [Opened settings]({LINK}/OPENED_PROTOCOL.json) · [Retention]({LINK}/RETENTION.json)",
        "",
        "Initial filename discovery included the top-level results tree, beyond the exact-path rule. "
        "Content reads used named files and the opened practice inputs.",
        "",
        f"NEXT: {NEXT}", "",
    ]
    NOTE.write_text("\n".join(note))
    summary = "\n".join([
        "## Daily summary — November 23, 2026 UTC, step 1680", "",
        "The old English practice key came from a card search that started from a smoother's partial match.",
        "The same card search started from random keys on the new English and Finnish practice puzzles.",
        f"Its best keys disagreed with {english['best_violated']} supplied English letters and "
        f"{finnish['best_violated']} supplied Finnish letters.",
        "Neither search recovered a readable ending, and the sealed English cases stayed closed.",
        "The next test can check whether the smoother gives the card search a better starting key.", "",
        TITLE, "",
        "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
        "| 1680-ANNEAL37-CHECK | The letter-model engine uses the same physical rules as the 37-card packets. "
        f"Compare the archived English proposal and replay, two known-key controls and tiny literal key sets. | PASS. "
        f"18 message replays, 1,920 supplied letters and {tiny['literal_keys']:,} literal key checks agreed. "
        "Three impossible shuffles stayed empty. |",
        "| 1680-ANNEAL37-PILOT | The letter-model engine can find a near-key or full read from a random start. "
        "Run opened English and FI0 for 900 seconds each. | UNCLEAR at the cap. "
        f"English {english['best_violated']}/960 and FI0 {finnish['best_violated']}/960 violated. "
        "Zero legal replays. |",
        "| 1680-ANNEAL37-HYBRID | Try the stock split with annealer phase hints and check the sealed panel "
        "if the opened gates pass. | SKIPPED after the power pilot. Zero Eye gate credit. |", "",
        f"[Report]({NOTE.name}) · [Tracked row]({LINK}/TRACKED_ROW.json)",
    ])
    folded = fold(summary)
    clock("CLOSEOUT", status="RECORDED", worker_cpu_seconds=cpu, pilot_cpu_seconds=sum(
        row["timing"]["cpu_seconds"] for row in rows.values()), pending_rows_folded=folded,
        report=pin(NOTE), opened_protocol_utc=protocol["utc"], hybrid=stage3["status"],
        discovery_deviation="Initial filename-only results tree inventory exceeded the exact-path rule.")


if __name__ == "__main__":
    close()
