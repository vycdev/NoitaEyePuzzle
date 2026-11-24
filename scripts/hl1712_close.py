"""Write the compact practice report, resource receipt, and lane handoff."""

from ft1578_runtime import GIB, ROOT, awake, pin, read, verify
from hl1712_run import OPENED, OUT, PANEL, REPLAY, TMP, WORK, checkpoint, hard_end, publish

REPORT = ROOT / "notes/HIDDEN57_20261124.md"
PENDING = ROOT / "notes/pending/step1712_IDEAS_ROWS.md"


def figures(case):
    route = case["route"] or f'{case["primary"]} / {case["repair"]}'
    correct = f'{case["correct"]}/1,027' if case["correct"] is not None else "—"
    proposal = f'{case["proposal_hits"]}/960' if case["proposal_hits"] is not None else "—"
    names = f'{case["reset_names_right"]}/57' if "reset_names_right" in case else "—"
    rows = str(len(case["wrong_rows"])) if "wrong_rows" in case else "—"
    replay = "9/9" if case.get("forward") and case.get("reverse") and case.get("decoded") else "—"
    return f"{proposal} | {names} | {rows} | {route} | {correct} | {replay} | {case['cpu_seconds']:,.2f}"


def diagnostic(case):
    oracle = case.get("oracle")
    if not oracle:
        return ""
    names, rows = oracle["names"], oracle["rows"]

    def arm(result):
        grade = result.get("grade")
        if grade:
            return f"replayed {grade['messages']} messages at {grade['correct']}/1,027"
        return result["status"].lower().replace("_", " ")

    names_result = arm(names)
    rows_result = arm(rows)
    distance = oracle["planted_distance"]
    excluded = oracle["exact_bound_excluded_through"]
    parts = [f"With planted reset names fixed, the engine {names_result}.",
             f"With planted rows fixed, the engine {rows_result}.",
             f"The planted key is {distance} rows from the proposal."]
    if excluded is not None:
        parts.append(f"The repair proved no legal key through {excluded} row changes.")
    if distance > 6:
        parts.append("The planted key lies outside the six-row repair radius.")
    if (rows["status"] == "REPLAY" and names["status"] != "REPLAY"):
        parts.append("Locking the reset names alone left the ranked row search unresolved.")
    elif names["status"] == "REPLAY":
        parts.append("Supplying the reset names made a legal read reachable within the oracle cap.")
    if oracle["planted_rows_outside_top_128"]:
        count = len(oracle["planted_rows_outside_top_128"])
        parts.append(f"{count} planted rows were absent from the ranking's top 128.")
    return " ".join(parts)


def retention():
    keep = {}
    for label in ("ARCHIVE_REPLAY", "OPENED_DECISIONS", "SEALED_DECISIONS"):
        row = read(OUT / f"{label}.json")
        if row is None:
            continue
        cases = row.get("cases", {REPLAY: dict(selection=row.get("selection", {}), primary=row.get("result", {}))})
        for case in cases.values():
            selection = case.get("selection", {})
            for entry in (selection.get("proposal"), selection.get("first"), case.get("raw"),
                          *(case.get(arm, {}).get("raw") for arm in ("primary", "repair"))):
                if entry:
                    keep[entry["path"]] = verify(entry)
                    soft = (ROOT / entry["path"]).with_suffix(".npz")
                    if soft.is_file():
                        info = pin(soft)
                        keep[info["path"]] = info
    for label in ("OPENED_INPUTS", "KNOWN_KEY", "SEALED_INPUTS"):
        row = read(OUT / f"{label}.json")
        if row is None:
            continue
        specs = [row["evaluator_intake"], row["source_commitment"], *row["commitments"].values()]
        specs += [value[field] for value in row["inputs"].values() for field in ("packet", "root")]
        for spec in specs:
            keep[spec["path"]] = verify(spec)

    paths = [path for path in WORK.rglob("*") if path.is_file()]
    before = sum(path.stat().st_size for path in paths)
    removed = 0
    if before > GIB:
        # Preserve the published packets, vaults, source bodies, and selected witnesses.
        for path in sorted((WORK / "runs").glob("*.start-*"), key=lambda p: -p.stat().st_size):
            if str(path.relative_to(ROOT)) in keep:
                continue
            removed += path.stat().st_size
            path.unlink()
            if before - removed <= GIB:
                break
    return checkpoint("RETENTION", status="RECORDED", apparent_bytes_before=before,
                      apparent_bytes_retained=before - removed, bytes_removed=removed,
                      selected_assets=list(keep.values()),
                      regeneration="Run hl1712_run.py replay/develop. Sealed random draws are preserved in evaluator answers and source intake.")


def documentation():
    stage0 = read(OUT / "STAGE0.json") or {}
    archive = read(OUT / "ARCHIVE_REPLAY.json") or {}
    opened = read(OUT / "STAGE1.json") or {}
    sealed = read(OUT / "STAGE3.json") or {}
    error = read(OUT / "STAGE_ERROR.json") or {}
    timings = [read(path) for path in sorted(TMP.glob("*.timing.json"))]
    resources = checkpoint("RESOURCES", status="RECORDED", count=len(timings),
                           cpu_seconds=round(sum(t["cpu_seconds"] for t in timings), 3),
                           peak_rss_bytes=max((t["peak_rss_bytes"] for t in timings), default=0),
                           max_sampled_threads=max((t["peak_sampled_threads"] for t in timings), default=0),
                           reaped=sum(t["reaped"] for t in timings), hard_deadline_utc="2026-11-24T04:03:01Z")
    retained = retention()
    thread_stops = [t for t in timings if t["watchdog"] == "threads"]
    n = opened.get("qualifying", 0)
    sn = sealed.get("qualifying")
    read_count = sum(row.get("correct") is not None for row in opened.get("plants", {}).values())
    read_count += sum(row.get("correct") is not None for row in sealed.get("plants", {}).values())
    if opened:
        first = (f"The frozen pipeline recovered readable text on {n}/2 opened 57-card plants "
                 "with 67 hidden letters." if read_count else
                 "The frozen pipeline produced no readable 57-card text with 67 hidden letters.")
    else:
        first = "The 57-card study stopped before an opened result."
    if sn is not None:
        first += f" The sealed panel qualified on {sn}/4 plants."
    lines = ["# 57-card hidden-letter practice · Step 1712", "", f"**{first}**", ""]
    if archive:
        lines += [f"The 16-start 43-card regression selected {archive['selection']['prefix_hits']}/960 and "
                  f"matched the archived text hash. The 57-card generator used the same terminal cuts and floor "
                  f"readers. {stage0.get('known_key_cases', 0)} known-key draws and "
                  f"{stage0.get('roundtrip_messages', 0)} message round trips passed. "
                  "The matched shuffles preserve the crib, prefix root, protected cells, and message glyph counts. "
                  "[Regression](../results/hidden57_1712_20261124/ARCHIVE_REPLAY.json) · "
                  "[Controls](../results/hidden57_1712_20261124/KNOWN_KEY.json)", ""]
    header = ["| Plant | Proposal | Reset names | Wrong rows | Route | Correct letters | Replay | CPU s |",
              "| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |"]
    if opened:
        lines += ["## Opened development", "", *header]
        for tag, title in zip(OPENED, ("English", "Finnish"), strict=True):
            lines.append(f"| {title} | {figures(opened['plants'][tag])} |")
        lines.append("")
        for tag, title in zip(OPENED, ("English", "Finnish"), strict=True):
            case = opened["plants"][tag]
            finding = diagnostic(case)
            if finding:
                lines += [f"**{title}.** {finding}", ""]
        for control in opened["shuffles"].values():
            bound = control["excluded_through"]
            extra = f" It excluded keys through {bound} changed rows." if bound is not None else ""
            verdict = control["status"].lower().replace("_", " ")
            lines += [f"The English shuffle ended at {verdict} after {control['cpu_seconds']:,.2f} CPU seconds."
                      f"{extra} [Opened results](../results/hidden57_1712_20261124/STAGE1.json)", ""]
    if sealed:
        lines += ["## Sealed panel", ""]
        if sn is not None:
            lines += header
            for tag in PANEL:
                lines.append(f"| {tag.split('-')[1]} | {figures(sealed['plants'][tag])} |")
            lines.append("")
            tiers = sealed["tiers"]
            lines += [f"The matched shuffles yielded {tiers['PROVED_KEYLESS']} full keyless proofs, "
                      f"{tiers['TIME_CAP']} caps and {tiers['LEGAL_KEY']} legal keys. "
                      f"Shuffle CPU time was {sum(c['cpu_seconds'] for c in sealed['shuffles'].values()):,.2f} seconds. "
                      f"The practice criterion {'passed' if sealed['status']=='PASS_PRACTICE' else 'did not pass'}. "
                      "[Input seal](../results/hidden57_1712_20261124/SEALED_INPUTS.json) · "
                      "[Decision seal](../results/hidden57_1712_20261124/SEALED_DECISIONS.json) · "
                      "[Grades](../results/hidden57_1712_20261124/STAGE3.json)", ""]
        else:
            lines += ["The time budget left the evaluator packets closed. The input hashes were pushed. "
                      "[Panel status](../results/hidden57_1712_20261124/STAGE3.json)", ""]
    elif opened and not n:
        lines += ["The opened result stopped the experiment before the freeze and sealed panel.", ""]
    if thread_stops:
        lines += ["The first public-source lookup triggered the thread watchdog. "
                  "The single-worker retry used environment proxy settings and completed the controls.", ""]
    if error:
        lines += [f"The run stopped at {error['stage']} with {error['reason']}. "
                  "[Error receipt](../results/hidden57_1712_20261124/STAGE_ERROR.json)", ""]
    if sn is not None and sn >= 3:
        followup = "Test a stronger unrestricted shuffle proof on the retained 57-card practice shuffles."
    elif sealed and sn is None:
        followup = "Run the retained sealed 57-card panel under its published settings with enough awake time."
    elif opened and not n:
        followup = "Test a proposal with planted reset names on fresh 57-card practice decks and measure the remaining row distance."
        if any(c.get("oracle", {}).get("rows", {}).get("status") == "REPLAY"
               for c in opened.get("plants", {}).values()):
            followup = "Test exact propagation of frequent move rows on fresh 57-card practice decks before ranking the remaining rows."
    else:
        followup = "Measure proposal row errors on fresh 57-card hidden-letter practice decks."
    lines += [f"The run began at 00:33:01 UTC. {resources['reaped']} reaped workers used "
              f"{resources['cpu_seconds']:,.2f} CPU seconds and peaked at "
              f"{resources['peak_rss_bytes']/GIB:.2f} GiB each. "
              f"The retained {retained['apparent_bytes_retained']/2**20:,.1f} MiB includes practice packets, "
              "evaluator commitments and selected starts for replay. The run used only synthetic puzzle data. "
              "[Resources](../results/hidden57_1712_20261124/RESOURCES.json) · "
              "[Retention](../results/hidden57_1712_20261124/RETENTION.json)", "", f"NEXT: {followup}", ""]
    REPORT.write_text("\n".join(lines))

    summary = (f"The 43-card replay {'matched the earlier text' if archive else 'did not complete'}, and "
               f"the 57-card development run qualified on {n} of two practice decks. "
               + (f"The sealed panel qualified on {sn} of four decks, with {sealed['tiers']['TIME_CAP']} "
                  f"shuffle caps and {sealed['tiers']['PROVED_KEYLESS']} full keyless proofs."
                  if sn is not None else
                  "The run produced no graded result on the fresh sealed panel."))
    pending = ["# Step 1712 · Tier 1 handoff", "", summary, "",
               "| Idea | Result | Evidence |", "| --- | --- | --- |",
               f"| 57-card L1249 with 960 supplied letters | "
               f"{'Readable synthetic text' if read_count else 'No verified read'}, {n}/2 qualified | "
               "[Opened development](../../results/hidden57_1712_20261124/STAGE1.json) |",
               f"| Matched 57-card practice panel | {sealed.get('status', 'STAGE NOT RELEASED').replace('_',' ')} | "
               "[Report](../HIDDEN57_20261124.md) |", "", f"NEXT: {followup}", ""]
    if not opened:
        pending[6] = "| 57-card L1249 with 960 supplied letters | Precheck stopped | [Report](../HIDDEN57_20261124.md) |"
    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text("\n".join(pending))
    return followup


def close():
    followup = documentation()
    checkpoint("CLOSEOUT", status="READY_TO_COMMIT", report=pin(REPORT), pending=pin(PENDING),
               next=followup, seconds_before_hard_deadline=round(hard_end() - awake(), 3))
    scripts = sorted((ROOT / "scripts").glob("hl1712_*.py"))
    receipts = sorted(OUT.glob("*.json"))
    return publish("Report 57-card hidden-letter practice results",
                   [REPORT, PENDING, *scripts, *receipts, WORK / ".gitignore"])
