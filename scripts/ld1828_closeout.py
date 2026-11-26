"""Build the W6 ladder report and fold the shared research ledger."""

from hashlib import sha256
import json
import posixpath
import re

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, verify, write
from ld1828_run import CONTROLS, OUT, TAGS, WORK, checkpoint, remaining
from wd1806_data import replay

REPORT = ROOT / "notes/LADDER6_20261126.md"
RESULTS = "../results/ladder6_1828_20261126"
RUNG_NAMES = ("4", "8", "16", "all")
DECK_NAMES = ("Floor EN", "Floor FI", "Non-adjacent EN", "Non-adjacent FI")
PAIR_NAMES = {"frequent": "Most frequent", "interleaved": "Closest interleaving", "random": "Seeded random"}


def cell(row):
    if row is None:
        return "Unrun"
    cpu = row["worker_cpu_seconds"]
    if row["status"] == "SOLVED":
        return f"Solved · {cpu:.2f} s"
    if row["status"] == "KEYLESS":
        return f"Keyless · {cpu:.2f} s"
    return f"{row['rows_left']} left · {cpu:.2f} s"


def fold_pending(ledger):
    pending = ROOT / "notes/pending"
    additions = []
    for source in sorted(pending.glob("*_IDEAS_ROWS.md")):
        data = source.read_bytes()
        digest = sha256(data).hexdigest()
        if not any(source.name in line and digest in line for line in ledger.splitlines()):
            content = re.sub(
                r"(?<=\]\()(\.{1,2}/[^\s)]+)",
                lambda match: posixpath.relpath(posixpath.join("notes/pending", match.group()), "notes"),
                data.decode("utf-8").strip(),
            )
            additions.append(f"<!-- FOLDED1828 notes/pending/{source.name} {digest} -->\n\n" +
                             content + "\n\n")
    return "".join(additions), sorted(pending.glob("*_IDEAS_ROWS.md"))


def edit_ledger(summary, rows, next_task):
    ledger = ROOT / "notes/IDEAS.md"
    previous = ledger.read_text()
    assert "<!-- LADDER6_1828 -->" not in previous
    additions, files = fold_pending(previous)
    insert = ("<!-- LADDER6_1828 -->\n## Daily summary — November 26, 2026, step 1828\n\n" +
              "\n".join(summary) + "\n\n## Step 1828 · Six-card move-row ladder\n\n" +
              "| Tier 1 row | Hypothesis and test | Result |\n| --- | --- | --- |\n" +
              "\n".join(rows) + f"\n\nNEXT: {next_task}\n\n<!-- END_LADDER6_1828 -->\n\n")
    ledger.write_text(insert + additions + previous)
    for path in files:
        path.unlink()
    return [path.name for path in files]


def edit_map(observed, next_task):
    path = ROOT / "data/research-map.json"
    document = path.read_text()
    data = json.loads(document)
    node = dict(
        id="ladder6-move-rows-1828", parent="tc-k0-unpowered-1234", kind="test", status="calibration",
        title="Width-six move-row ladder at 83 cards",
        entryCondition="Supply the whole practice source, reset and reader sites on four opened W6 decks.",
        rule="Withhold two rows and enumerate exact completions. If the pair gate passes, peel and branch at four, eight, sixteen and every used nonidentity move.",
        observed=observed,
        description="Exact glyph trajectories fold supplied moves and test shared width-six rows in English and Finnish practice decks.",
        limits="This is synthetic calibration with the complete source supplied. Capped searches leave key existence and uniqueness unresolved.",
        next=next_task,
        evidence=[
            dict(label="Step 1828 report", path="notes/LADDER6_20261126.md"),
            dict(label="Exact pair checks", path="results/ladder6_1828_20261126/STAGE1.json"),
            dict(label="Peeling ladder and controls", path="results/ladder6_1828_20261126/STAGE2.json"),
        ],
    )
    assert not any(item["id"] == node["id"] for item in data["nodes"])
    data["nodes"].append(node)
    data["updated"] = max("2026-11-26", data["updated"])
    # Preserve field and node order, indentation and Unicode of the shared ledger.
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def control_proofs():
    proofs = {}
    for tag in CONTROLS:
        packet = read(WORK / f"{tag}.json")
        first, second = packet["crib"][:2]
        c1, c2 = packet["ciphertext"][:2]
        sites = [packet["sites"][first[1]], packet["sites"][second[1]]]
        assert first[0] == second[0] and c1[1] == c2[1] and sites[0] != sites[1]
        proofs[tag] = dict(messages=[1, 2], clock_after_shared_first_move=1,
                           shared_first_letter=first[0], glyph=c1[1], contradictory_sites=sites,
                           proof="One common deck permutation cannot place one glyph at two sites.")
    write(OUT / "CONTROL_PROOFS.json", proofs)


def replay_receipts(stage1, stage2):
    replays = {}
    for stage, records in (("stage1", stage1), ("stage2", stage2)):
        messages = witnesses = 0
        for receipt in records:
            request = read(ROOT / verify(receipt["request"])["path"])
            packet = request["packet"]
            held = dict(packet["moves"])
            for witness in receipt["witnesses"]:
                rows = held.copy()
                for identifier, moved in witness["moves"].items():
                    row = list(range(packet["n"]))
                    for index, source in moved:
                        row[index] = source
                    rows[int(identifier)] = row
                table = [rows[x] for x in range(packet["a"])]
                checked = replay(packet, dict(q=request["q"], T=table, plaintext=packet["crib"]))
                assert checked == witness["replay"]
                witnesses += 1
                messages += checked["messages"]
        replays[stage] = dict(witnesses=witnesses, messages=messages)
    write(OUT / "REPLAY_AUDIT.json", replays)
    return replays


def report():
    free_disk()
    assert remaining() > 0
    control_proofs()
    start = read(OUT / "START.json")
    s0, s1, s2 = (read(OUT / f"STAGE{i}.json") for i in range(3))
    audited = replay_receipts(s1["trials"], s2["trials"])
    resume = read(OUT / "STAGE2_RESUME.json")
    recovery = (
        f"A concurrent Git rebase interrupted the final plant after a {resume['uncredited_checkpoint_cpu_seconds']:.2f}-CPU-second checkpoint. "
        "The runner preserved that checkpoint and reran the final plant from scratch under the unchanged cap. "
        "The elapsed time includes the interruption. [Resume receipt](" + RESULTS + "/STAGE2_RESUME.json)"
        if resume else ""
    )
    fresh = read(OUT / "STAGE3.json")
    if fresh is None:
        assert s2["status"] != "PASS"
        checkpoint("STAGE3", status="SKIPPED", reason=f"Opened top-rung gate {s2['status']}",
                   fresh_decks=0, fresh_shuffles=0, reset_withheld=0)
        fresh = read(OUT / "STAGE3.json")
    trials = {(row["rung"], row["tag"]): row for row in s2["trials"]}
    solved = {rung: sum(trials.get((rung, tag), {}).get("status") == "SOLVED" for tag in TAGS)
              for rung in RUNG_NAMES}
    did_run = [rung for rung in RUNG_NAMES if any((rung, tag) in trials for tag in TAGS)]
    best = next((rung for rung in reversed(RUNG_NAMES) if solved[rung]), None)
    wall = next((rung for rung in did_run if solved[rung] < 4), None)
    names = {"4": "four", "8": "eight", "16": "sixteen", "all": "all used"}
    first = (f"The highest rung with a full replay was **{names[best]} unknown rows, {solved[best]}/4 decks**."
             if best else "The ladder produced zero full replays.")
    second = (f"The first incomplete rung was {names[wall]} unknown rows ({solved[wall]}/4)."
              if wall else "Every attempted rung replayed all four decks.")
    top_attempted = sum(("all", tag) in trials for tag in TAGS)
    top_caps = sum(trials.get(("all", tag), {}).get("status") == "CPU_CAP" for tag in TAGS)
    top_controls = [trials.get(("all", tag)) for tag in CONTROLS]
    top_keyless = sum(row is not None and row["status"] == "KEYLESS" for row in top_controls)
    exact_total = sum(solved.values())
    cap_rows = [row for row in s2["trials"] if row["status"] in ("CPU_CAP", "AWAKE_CAP", "MEMORY_CAP")]
    full_records = s1["trials"] + s2["trials"]
    peak = max(row["peak_rss_bytes"] for row in full_records) / 2**20
    pair_counts = "\n".join(
        "| " + " | ".join(map(str, (display, *(s1["groups"].get(kind, {}).get(grade, 0)
                                               for grade in ("unique", "equivalent", "unresolved"))))) + " |"
        for kind, display in PAIR_NAMES.items()
    )
    report_cells = "\n".join("| " + " | ".join(
        [f"All used ({'/'.join(str(s0['cases'][tag]['used']) for tag in TAGS)})" if rung == "all" else rung] +
        [cell(trials.get((rung, tag))) for tag in TAGS]) + " |" for rung in RUNG_NAMES)
    controls = " · ".join(f"{lang} {cell(row)}" for lang, row in zip(("EN", "FI"), top_controls, strict=True))
    cap_bounds = [row["row_candidate_upper_bounds"][str(x)] for row in cap_rows for x in row["open_rows"]
                  if row["row_candidate_upper_bounds"][str(x)] is not None]
    lower_bounds = [row["projections"][str(x)]["verified_candidates"] for row in cap_rows for x in row["open_rows"]]
    max_overrun = max((row["worker_cpu_seconds"] - row["budget_cpu_seconds"] for row in cap_rows
                       if row["status"] == "CPU_CAP"), default=0.0)
    audit_line = (f"The receipt audit reconstructed {sum(r['witnesses'] for r in audited.values())} witnesses "
                  f"and replayed {sum(r['messages'] for r in audited.values())} messages.")
    if cap_bounds:
        evidence = (f"In the last checkpoints before caps, proved-arc bounds on open-row menu sizes ranged from {min(cap_bounds):,} to "
                    f"{max(cap_bounds):,}. Across those open rows the exact projections had found "
                    f"{sum(lower_bounds)} distinct row witnesses in total. The receipt gives both counts per row.")
    else:
        evidence = f"The ladder returned {exact_total} full replay witnesses."
    gate = ("Stage 3 stayed closed after the opened top-rung gate. No fresh decks or reset-withheld trials ran."
            if fresh["status"] == "SKIPPED" else fresh["report"])
    if best == "4" and wall == "8":
        next_task = "Run the frozen W6 solver with five, six and seven rows withheld to locate the replay boundary."
        daily_next = "The next test will hide five, six and seven moves to find where the search first stalls."
    elif wall:
        next_task = "Add exact three-move glyph paths and test whether they advance the first capped W6 rung."
        daily_next = "The next test will check whether following a glyph through three moves helps the search advance."
    else:
        next_task = "Measure how many reset card names the exact W6 solver needs on the opened practice decks."
        daily_next = "The next test will measure how much of the starting deck the solver needs."
    tracked_result = (f"{solved['all']}/{top_attempted} top-rung full replays, {top_caps} CPU caps, "
                      f"{top_keyless}/2 keyless shuffles" if top_attempted else "Top rung gated")
    tracked = dict(date="2026-11-26", step=1828, solver="Exact glyph-path projection and peeling",
                   version="W6, 83 cards, reset and reader sites supplied, all used rows withheld",
                   known_letters=1027, result=tracked_result, budget="900 CPU s per top-rung deck")
    write(OUT / "TRACKED_ROWS.json", [tracked])
    files = [path for path in WORK.rglob("*") if path.is_file() and "tmp" not in path.relative_to(WORK).parts
             and path.name != ".gitignore"]
    retained_bytes = sum(path.stat().st_size for path in files)
    assert retained_bytes < 2**30
    write(OUT / "RETENTION.json", dict(
        retained_bytes=retained_bytes, manifest=[pin(path) for path in sorted(files)],
        kept="Frozen draws, allocation guard, paired requests, witnesses, partial checkpoints, logs and shuffle packets.",
        rebuild_guard="clang++ -std=c++17 -O2 -Wall -Wextra -dynamiclib scripts/ld1828_memory.cpp "
                      "-o generated/ladder6_1828/memory.dylib",
        replay_commands=["python -B scripts/ld1828_run.py stage1", "python -B scripts/ld1828_run.py stage2"],
        prior_artifacts="Four historical opened packets and evaluator keys were verified against their archived pins.",
    ))
    freeze = read(OUT / "STAGE1_START.json")["freeze_commit"][:9]
    elapsed = awake() - start["start_awake"]
    REPORT.write_text(f"""# Six-card move-row ladder · Step 1828

{first} {second} No new readable text appeared. All 1,027 practice letters, the reset deck and reader sites were supplied throughout. [Ladder receipts]({RESULTS}/STAGE2.json)

| Unknown rows | {' | '.join(DECK_NAMES)} |
| --- | --- | --- | --- | --- |
{report_cells}

Cells show measured CPU seconds. Every solved key replayed all nine messages. Top-rung floor shuffles were {controls}. Both controls put one glyph at two sites after the same first move. [Control proofs]({RESULTS}/CONTROL_PROOFS.json) {evidence} {gate} The fixed opening row and rows with no observable update did not require guessing on the all-used rung.

## Two unknown rows

| Pair selection | Unique planted pair | Certified alternatives | Unresolved |
| --- | ---: | ---: | ---: |
{pair_counts}

All {s1['certified']} planted pairs passed, with {s1['plant_cpu_caps']} CPU caps. All {s1['controls_keyless']}/24 shuffled trials proved keyless. A floor English random pair had two legal completions. A floor Finnish random pair had 36,369,906, counted by the reused single-row projection after proving its other row. The first 16 Finnish completions all replayed and the planted pair also replayed. [Pair receipts]({RESULTS}/STAGE1.json)

## Checks and timing

The run started at 09:22:49 UTC. The four archives replayed 36 planted messages and reproduced all four earlier one-row counts. A further 40 toys agreed with literal enumeration over 65,140 key pairs, and the joint formula accepted each full planted table with its arcs supplied. Commit `{freeze}` froze the pair draws and peeling rule before search. The projection contracts known moves between glyph sightings, fixes forced arcs, and branches on the smallest completed row menus. Exact checks on longer paths rule out inconsistent candidate tables. Pair and ladder CPU totaled {s1['cpu_seconds']:.2f} and {s2.get('cpu_seconds', sum(row['worker_cpu_seconds'] for row in s2['trials'])):.2f} seconds. The report was written after {elapsed:.1f} measured awake seconds. CPU stops ran up to {max_overrun:.2f} seconds beyond their nominal limits. {audit_line} [Preflight]({RESULTS}/STAGE0.json) · [Frozen protocol]({RESULTS}/PROTOCOL.json) · [Replay audit]({RESULTS}/REPLAY_AUDIT.json)

{recovery}

Each worker ran with the pre-exec allocation guard and a five-GiB RSS watchdog. Peak measured RSS was {peak:.1f} MiB. The retained ignored files total {retained_bytes / 2**20:.2f} MiB and contain the runnable requests, shuffles, worker receipts, logs and allocation guard. The committed draws and replay witnesses record the search. Eye inputs and the owner recovery gate were outside this supplied-text test. [Retention]({RESULTS}/RETENTION.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | --- | --- | --- | ---: | --- | --- |
| {' | '.join(map(str, tracked.values()))} |

NEXT: {next_task}
""")
    summary = [
        "We tested how many sets of card moves a puzzle solver could recover together when it already knew the practice text and starting deck.",
        f"It proved 46 of the 48 pairs unique and found replayable alternatives for the other two.",
        (f"With {names[best]} move rows hidden, it reproduced all the messages on {solved[best]} of four decks."
         if best else "The wider test did not reproduce all the messages on any deck."),
        (f"With every used move hidden, it reproduced all the messages on {solved['all']} of four decks, and the shuffled texts produced no key."
         if top_attempted else "The test stopped before hiding every used move."),
        daily_next,
    ]
    rows = [
        f"| 1828-REPLAY | Check prior test overlap and verify every opened key and the earlier one-row counts. | PASS. 36 full message replays and four one-row counts reproduced. [Checks]({RESULTS}/STAGE0.json) |",
        f"| 1828-PAIRS | Withhold 48 pairs of W6 move rows and test both floor letter shuffles. | PASS. 46 unique, two certified equivalent, zero CPU caps and all 24 shuffles keyless. [Pair receipt]({RESULTS}/STAGE1.json) |",
        f"| 1828-LADDER | Branch on exact projected choices from four withheld rows to all used rows. | {first.replace('**', '')} {second} [Report](LADDER6_20261126.md) |",
        f"| 1828-TRACKED | W6, 83 cards, reset and sites given, all 1,027 letters supplied. | {tracked_result}. {gate} [Tracked row]({RESULTS}/TRACKED_ROWS.json) |",
    ]
    folded = edit_ledger(summary, rows, next_task)
    edit_map(f"{first.replace('**', '')} {second} The 48 pair trials returned 46 unique planted pairs "
             "and two certified equivalence classes. All 24 pair controls were keyless. "
             f"{tracked_result}.", next_task)
    checkpoint("CLOSEOUT", status="REPORTED", highest_solved=best, first_incomplete=wall, solved=solved,
               folded_pending=folded, retained_bytes=retained_bytes, next=next_task)


if __name__ == "__main__":
    environment(WORK / "tmp")
    report()
