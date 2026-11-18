"""Summarize step 1393 and fold finished lane ledger entries."""
from collections import Counter
import re

from nc1393_run import (
    FREEZE, HARD, RECEIPTS, ROOT, WORK, checkpoint, elapsed, pin, prior, read,
)

NOTE = ROOT / "notes/NODECOST2_20261117.md"
IDEAS = ROOT / "notes/IDEAS.md"
CASES = ("en0", "en1", "fi1", "fi0")
MARKER = "NODECOST2_1393"


def available(name, default=None):
    path = RECEIPTS / f"{name}.json"
    return read(path) if path.is_file() else default


def yes(value):
    return "yes" if value else "no"


def formatted_departure(event):
    if not event:
        return "—"
    return f"{event['node']:,} / {event['depth']} / {event['nodes_below_inclusive']:,}"


def reports():
    stage0 = available("STAGE0", {})
    prefix = available("TRACE_PREFIX", {})
    traces = {case: trace for case in CASES if (trace := available(f"TRACE_{case}"))}
    control = available("TRACES", {})
    oracle = available("ORACLES", {})
    speed = available("STAGE2", {})
    decode = available("STAGE3", {})
    rows = decode.get("rows", {})
    english = decode.get("qualifying_english", [])
    readable = [f"{row['case']} ({row['correct']:,}/1,027)"
                for row in rows.values() if row["selected"] and row["correct"] is not None]
    english_reads = [row for row in readable if row.startswith("en")]
    if control.get("control_readable"):
        readable.append(f"fi0 control ({control['control_correct']:,}/1,027)")
    alive = [case for case in CASES if case in traces and traces[case]["alive_at_cap"]]
    issues = [f"{path.stem.removesuffix('_ERROR')}: {read(path)['error']}"
              for path in sorted(RECEIPTS.glob("*_ERROR.json"))]
    kept = speed.get("kept")
    factor = speed.get("speedup")
    if english:
        details = []
        for tag in english:
            row = rows[tag]
            budget = int(tag.rsplit("_", 1)[1])
            residuals = len(row["certified_residuals"])
            details.append(f"{row['case']} at {row['correct']:,}/1,027 under {budget:,} seconds, "
                           f"with {residuals} certified differences")
        lead = "Frozen R2 recovered readable synthetic English from " + " and ".join(details) + "."
        fi1 = rows.get("decode_fi1_1200", {})
        if fi1.get("passes"):
            lead += f" It also recovered {fi1['correct']:,}/1,027 characters of fi1 under 1,200 seconds."
    elif english_reads:
        lead = "R2 returned readable English below the 98% recovery threshold on " + ", ".join(english_reads) + "."
    elif readable:
        lead = "Readable text appeared in the " + ", ".join(readable) + ". The English recovery threshold was never reached."
    elif decode.get("status") == "COMPLETE":
        lead = "R2 returned no readable text on the tested synthetic cases."
    else:
        lead = "The run did not establish an English recovery."
    if alive:
        lead += f" The exact planted key was still reachable at the trace cap in {', '.join(alive)}."
    if factor is not None:
        lead += f" The candidate ran **{factor:.2f}×** as fast on en1 and was {'kept' if kept else 'rejected'}."
    if oracle.get("early_close"):
        lead += " Both English traces left the planted rows by depth two, and only the eight-decision oracle rung certified. The early-close rule ended the speed and budget tests."

    clock = read(RECEIPTS / "START.json")
    clock_rows = list(prior.records(RECEIPTS / "CLOCK.jsonl"))
    children = list(prior.records(RECEIPTS / "CHILDREN.jsonl"))
    free = min((row["free_bytes"] for row in clock_rows if "free_bytes" in row), default=0)
    launched = Counter(row["pid"] for row in children if row["event"] == "launch")
    reaped = Counter(row["pid"] for row in children if row["event"] == "reap")
    assert launched == reaped
    active = set()
    peak_workers = 0
    for event in children:
        pid = event["pid"]
        if event["event"] == "launch":
            assert pid not in active
            active.add(pid)
            peak_workers = max(peak_workers, len(active))
        else:
            active.remove(pid)
    assert not active and peak_workers <= 2

    if decode.get("handoff_eligible"):
        next_task = "Run a freshly sealed 7/16 gate under the handed-off 3,600-second budget."
    elif traces:
        next_task = "Test breadth-first ties on the unscored plateau of the revealed English plants with frozen scoring and R2."
    else:
        next_task = "Repair the reported reference check and repeat the five-minute prefix audit before tracing."

    lines = [
        "# NODECOST2 — step 1393", "", lead, "",
        f"**Stage 0.** {'PASS' if stage0 else 'Incomplete'}. "
        + (f"All pins and {stage0['prefix']['records']:,} complete five-minute branch records matched."
           if stage0 else "See the error receipt."),
    ]
    if prefix:
        lines[-1] += f" The logging build matched {prefix['prefix']['records']:,} more records in its own five-minute run."
    if traces:
        lines += [
            "", "**Stage 1.** en0, en1 and fi1 ran for 600 seconds. The fi0 control ran for 300 seconds. "
            "Departures below are the first incompatible node on the path at the cap, "
            "given as expansion / depth / total expansions in that subtree. "
            "The other departure over time and minute-by-minute depths are in the trace receipts.", "",
            "|Case|Row departure|Deepest row depth on current path / maximum reached|Planted key queued rank at cap|Propagation / scoring / bookkeeping / I/O|",
            "|---|---:|---:|---:|---:|",
        ]
        for case, trace in traces.items():
            groups = trace["seconds_by_group"]
            total = sum(groups.values())
            split = " / ".join(f"{100 * groups[key] / total:.1f}%"
                               for key in ("propagation", "scoring", "bookkeeping", "io"))
            rank = trace["full_frontier"]["rank"]
            lines.append(f"|{case}|{formatted_departure(trace['last']['row_departure'])}|"
                         f"{trace['last']['deepest_rows']} / {trace['max_row_depth']}|{rank or '—'}|{split}|")
    if "fi0" in traces:
        fi0 = traces["fi0"]
        last = fi0["last_row_departure"]
        terminal = fi0["terminal_truth"]
        if terminal and last != fi0["last"]["row_departure"]:
            lines += ["",
                      f"fi0 reached the planted key at node {terminal[0]['node']:,}, depth {terminal[0]['depth']}. "
                      f"It last entered a new inconsistent subtree at {formatted_departure(last)}. The cap was in an earlier subtree."]
    archive = available("HISTORICAL_CAP", {}).get("cases", {})
    archived_alive = [case for case, item in archive.items() if item["queued_through_last_complete_archived_node"]]
    if archived_alive:
        lines += ["", "The same planted branch also remained queued through the last complete "
                  "expansion of the archived 1,200-second run in " + " and ".join(archived_alive) + "."]
    if oracle:
        runs = [run for case in oracle.get("runs", {}).values() for run in case.values()]
        if runs and all(not run["distinct_texts"] for run in runs):
            lines += ["", f"None of the {len(runs)} probes found a certificate within 300 seconds. "
                      "They supplied the first 2, 8, 1 or 4 planted binary decisions."]
        elif runs:
            cells = []
            for case, rungs in oracle["runs"].items():
                times = [f"{rungs[str(k)]['first_certificate_seconds']:.2f} s"
                         if str(k) in rungs and rungs[str(k)]["distinct_texts"]
                         else "cap" if str(k) in rungs else "skipped" for k in (2, 8, 1, 4)]
                cells.append(f"{case} " + " / ".join(times))
            lines += ["", "Time to first certificate for the 2 / 8 / 1 / 4 planted-decision probes was "
                      + " and ".join(cells) + "."]
    if factor is not None:
        checks = speed.get("checks", {})
        detail = ""
        if len(checks) == 3:
            a, b = (checks[k]["branch_records"] for k in ("en1", "dev_en0"))
            detail = (f" All records in the first 20,000 expansions matched "
                      f"({a:,} en1, {b:,} reference en0), and fi0's first certificate matched and re-encrypted.")
        en1 = speed["runs"]["baseline"]["nodes_per_second"]
        fast = speed["runs"]["fast"]["en1"]["nodes_per_second"]
        desc = available("FAST_METHOD", {}).get("summary", "The candidate speeds up row-domain propagation.")
        lines.extend(["", f"**Stage 2.** {desc} en1 ran at {en1:.2f} frozen and {fast:.2f} candidate nodes/s." + detail])
    if rows:
        lines += ["", "**Stage 3.** R2 returns at the cap counted. Plant passes require at least "
                  "1,007 correct characters and independent exact all-nine replay of both legal keys.", "",
                  "|Case / seconds|Nodes|Nodes/s|Certificates|R2 correct / 1,027|Null verdict|",
                  "|---|---:|---:|---:|---:|---|"]
        for tag, row in sorted(rows.items(), key=lambda pair: (int(pair[0].rsplit("_", 1)[-1]), pair[0])):
            run = row["run"]
            case = f"{row['case']} / {tag.rsplit('_', 1)[-1]}"
            correct = f"{row['correct']:,}" if row["correct"] is not None else row["r2"]
            null = ("clean" if row["null_clean"] else "readable") if "null_clean" in row else "—"
            lines.append(f"|{case}|{run['nodes']:,}|{run['nodes_per_second']:,.1f}|{run['distinct_texts']:,}|{correct}|{null}|")
    english_replay = available("DECODE_AUDIT", {}).get("english", {})
    if english_replay:
        lines += ["", "Both runs with 3,600-second budgets reproduced every complete branch record from their shorter runs."]
        for case, case_audit in english_replay.items():
            if case_audit.get("first_certificate_matches_plant"):
                secs = case_audit["first_certificate"]["seconds"]
                lines.append(f"{case}'s first certificate matched the plant at {secs:,.1f} seconds.")
            result = rows[f"decode_{case}_3600"]["run"]
            if result["status"] == "BEAM_EXHAUSTED":
                lines.append(f"Its bounded queue emptied after {result['elapsed_seconds']:,.1f} seconds.")
    if issues:
        lines += ["", "Recorded issues " + " / ".join(issues) + "."]
    passes = sum(row["passes"] is True for row in rows.values())
    null = "clean" if decode.get("null_clean") else "readable" if "null_clean" in decode else "untested"
    budget = "1,200 s, English also 3,600 s" if any(tag.endswith("_3600") for tag in rows) else (
        "1,200 s" if rows else "300 s reference")
    decode_result = f"{passes}/{sum(row['passes'] is not None for row in rows.values())} plant runs pass, null {null}" if rows else "no development recovery grade"
    numeric = [
        "|Step|Law and settings|Known|Budget per case|Development result|",
        "|---|---|---|---|---|",
        f"|1393|L1249, 29 cards, blank names, supplied readers|7/16, 449/1,027|{budget}|{decode_result}|",
    ]
    lines += ["", *numeric, "",
              f"Started {clock['start_utc']}. At the report checkpoint, {elapsed():,.0f} of {HARD:,} awake seconds "
              f"had elapsed, {sum(reaped.values())} children were reaped, and minimum free disk was {free / 2**30:.1f} GiB. "
              "All cases were synthetic development data. The Eye input stayed untouched. "
              "These revealed cases supply development evidence. "
               + ("[Fresh-gate handoff](../results/nodecost2_1393_20261117/HANDOFF.md) · "
                 if decode.get("handoff_eligible") else "")
              + "[Receipts](../results/nodecost2_1393_20261117/)",
              "", f"NEXT: {next_task}"]
    NOTE.write_text("\n".join(lines) + "\n")

    ledger_rows = [
        f"|1393-PREFIX|Match both five-minute replay logs to the archived branch order.|"
        f"{'SIGNAL for reproducibility only' if prefix else 'UNCLEAR'}. Frozen {stage0.get('prefix', {}).get('records', 0):,}, "
        f"logging {prefix.get('prefix', {}).get('records', 0):,} identical complete records.|",
        f"|1393-TRACE|Use revealed rows to locate the departure, queued truth and per-node cost.|"
        f"{'SIGNAL for search diagnosis only' if traces else 'UNCLEAR'}. "
        f"The planted key remained reachable at the cap in {', '.join(alive) or 'no measured case'}.|",
        f"|1393-SPEED|Test exact faster propagation against frozen branches and first certificate.|"
        f"{'SIGNAL' if kept else 'UNCLEAR'}. {speed.get('status', 'no comparison')}"
        f"{f', {factor:.2f}×' if factor is not None else ''}.|",
        f"|1393-DECODE|Check certified 98% recovery using R2 at the per-case budgets.|"
        f"{'SIGNAL on revealed plants' if passes else 'NOTHING within budget'}. {decode_result}.|",
    ]
    daily = [
        f"The five-minute replay matched {stage0['prefix']['records']:,} earlier search records."
        if stage0 else "The fixed search replay ended before the reference check passed.",
        f"The exact planted answer was still waiting in the search queue in {len(alive)} traced practice cases."
        if traces else "The run produced no completed search trace.",
        f"The redesigned decoder ran {factor:.2f} times as fast on the measured English case."
        if factor is not None else "The faster decoder did not reach a measured comparison.",
        f"The selection rule returned readable text in {len(readable)} practice runs."
        if readable else "No completed practice run yielded readable text under the selection rule.",
        "Next we will " + next_task[0].lower() + next_task[1:],
    ]
    return daily, numeric, ledger_rows, next_task


def fold_update(daily, numeric, rows):
    original = IDEAS.read_text()
    if original.startswith("## Daily summary"):
        original = original.split("\n\n", 2)[2]
    original = re.sub(rf"<!-- BEGIN_{MARKER} -->.*?<!-- END_{MARKER} -->\n*", "", original, flags=re.S)
    folded = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        assert not path.is_symlink()
        marker = f"<!-- Folded {path.name} by NODECOST2 -->"
        if marker not in original:
            snippet = re.sub(r"(?<=\]\()\.\./", "", path.read_text())
            original = original.rstrip() + "\n\n" + marker + "\n" + snippet.rstrip() + "\n"
        folded.append(pin(path))
    lines = [
        "## Daily summary — November 18, 2026, step 1393", "", *daily, "",
        f"<!-- BEGIN_{MARKER} -->", "## Step 1393 — NODECOST2", "",
        "|Tier 1 ID|Hypothesis and test|Result|", "|---|---|---|", *rows,
        "", *numeric, "", "[Report](NODECOST2_20261117.md) · "
        "[Receipts](../results/nodecost2_1393_20261117/)", "", f"<!-- END_{MARKER} -->", "",
    ]
    IDEAS.write_text("\n".join(lines) + "\n" + original)
    for entry in folded:
        (ROOT / entry["path"]).unlink()
    return folded


def close():
    daily, numeric, ledger, _ = reports()
    folded = fold_update(daily, numeric, ledger)
    files = [path for subdir in ("inputs", "outputs")
             for path in sorted((WORK / subdir).iterdir()) if path.is_file()]
    files += [WORK / name for name in ("trace.cpp", "trace", "fast.cpp", "fast", "fast_audit")
              if (WORK / name).is_file()]
    checkpoint("BULK_MANIFEST", files=[pin(path) for path in files],
               bytes=sum(path.stat().st_size for path in files))
    previous = available("HOUSEKEEPING", {})
    checkpoint("HOUSEKEEPING", folded=previous.get("folded", []) + folded,
               daily_summary_sentences=5, scope=dict(
                   model="L1249, 29 cards, supplied readers, blank names, 449/1027 known",
                   development_only=True, eye_access=False,
                   selected_inputs=[str(prior.FAIR / "SEAL_OFF_REPLAY_en0.json"),
                                    str(prior.FRESH_RECEIPTS / "SEALED_INPUTS.json")],
                   owned_bulk=str(WORK.relative_to(ROOT)), recovery_gate_changed=False))


if __name__ == "__main__":
    close()
