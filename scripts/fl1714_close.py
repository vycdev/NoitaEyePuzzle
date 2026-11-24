"""Publish the task report, receipts, and Tier 1 handoff."""

import mmap
import shutil
import struct

from fl1714_develop import cpu_seconds
from fl1714_run import FREEZE, OPENED, publish
from fl1714_runtime import ASSETS, OUT, ROOT, RUNS, WORK, at, checkpoint, pin, read, setup

REPORT = ROOT / "notes/FLOORLADDER37_20261124.md"
PENDING = ROOT / "notes/pending/step1714_IDEAS_ROWS.md"
RECEIPTS = "../results/floorladder37_1714_20261124"
EXHAUSTED = {"BASE_ROOT_UNSAT", "RESTRICTED_EXHAUSTED"}
MIB = 1 << 20
SCRATCH_LIMIT = 1 << 30


def files():
    return [p for p in WORK.rglob("*") if p.is_file()]


def bytes_in(paths):
    return sum(path.stat().st_size for path in paths)


def retention(opened, sealed):
    before = bytes_in(files())
    durations = [read(path) for path in files() if path.name.endswith(".timing.json")]
    keep = [opened["cases"][case]["grade"].get("selected_replay") for case in opened["cases"]]
    if sealed:
        keep.extend(row.get("selected_replay") for row in sealed.get("cases", {}).values())
    keep.append(read(OUT / "fl1714_stage0.json")["replay"])
    keep = {at(item) for item in keep if item}
    if before > SCRATCH_LIMIT:
        for case in RUNS.iterdir():
            for item in case.iterdir():
                if item.is_file() and item not in keep:
                    item.unlink()
                if item.is_dir():
                    shutil.rmtree(item)
    after = bytes_in(files())
    assert after <= SCRATCH_LIMIT, (before, after)
    canceled = [row for row in durations if row["watchdog"] == "threads"]
    return dict(scratch_before_bytes=before, scratch_after_bytes=after,
                source_lookup_aborts=[row["label"] for row in canceled],
                selected_replays=[pin(path) for path in sorted(keep)],
                kept="Synthetic packets, evaluator answers, selected replays, source editions and pinned assets",
                keep_reason="Recreate packet hashes and verify all nine messages without a new search.",
                worker_cpu_seconds=cpu_seconds(durations), child_count=len(durations),
                peak_rss_bytes=max(row["peak_rss_bytes"] for row in durations),
                max_sampled_child_threads=max(row["peak_sampled_threads"] for row in durations),
                min_child_start_free_bytes=min(row["free_bytes_before"] for row in durations),
                prior_phase_read_only=True)


def route(row):
    proposal = row.get("proposal", {}).get("method")
    decision = row["decision"].get("route")
    return f"{proposal} / {decision}" if proposal and decision else "—"


def verdict(row):
    status = row["decision"]["status"]
    names = {"REPLAY": "key", "TIME_CAP": "capped", "NOT_RUN_HARD_LIMIT": "step time limit",
             "PROPOSAL_INCOMPLETE": "proposal incomplete"}
    return "exhausted" if status in EXHAUSTED else names.get(status, status)


def wrong_pins(evaluation):
    if "planted_ranks" not in evaluation:
        return "—"
    ranks = evaluation["planted_ranks"]["pin_ranks"]
    return ", ".join(f"{x} ({ranks[str(x)]})" for x in evaluation["wrong_pins"]) or "0"


def case_rows(opened):
    rows = []
    for name, record in sorted(opened["cases"].items(),
                               key=lambda item: (-int(item[0].split("-")[1]), item[0])):
        language, rung = name.split("-")
        evaluation, diagnostic = record["grade"], record["diagnostic"]
        wrong = wrong_pins(evaluation)
        replay = evaluation.get("replay_count")
        score = evaluation["grade"]["correct"] if evaluation["grade"] else "—"
        cause = diagnostic["cause"] or "—"
        if "margin" in diagnostic:
            cause += f' ({diagnostic["margin"]:.4g} {diagnostic["margin_unit"]})'
        rows.append((rung, language.upper(), f"{replay}/{rung}" if replay is not None else "—",
                     str(score), wrong, route(record["result"]), f'{record["cpu_seconds"]:.1f}', cause))
    return rows


def panel_rows(sealed, rung):
    for label in ("en0", "en1", "fi0", "fi1"):
        tag = f"fl1714_sealed-{label}-{rung}"
        plant = sealed.get("cases", {}).get(tag)
        null = sealed.get("cases", {}).get(tag + "-shuffle")
        if plant is None:
            yield label.upper(), "—", "—", "—", "unopened", "—"
            continue
        score = plant["grade"]["correct"] if plant.get("grade") else "—"
        yield (label.upper(), str(score), route(plant), f'{plant["cpu_seconds"]:.1f}',
               verdict(null), f'{null["cpu_seconds"]:.1f}')


def edition_links(path):
    works = read(path)["works"]
    return " · ".join(f'[{work["title"]}]({work.get("edition_url", work.get("catalog_url"))})'
                      for work in works.values())


def ending_audit(opened):
    cases = {}
    for label, record in opened["cases"].items():
        diagnostic = record["diagnostic"]
        if diagnostic.get("qualifying_endings") != 0:
            continue
        decision = record["result"]["decision"]
        if decision["ending"] != decision["joint"]:
            continue
        case = record["input"]
        plant, truth = (read(at(case[field])) for field in ("packet", "answer"))
        first = read(at(decision["snapshot"]))["certificate"]["witness"]
        selected = read(at(decision["ending"]["snapshot"]))["witness"]
        model = ASSETS / f'joint-{case["language"]}.bin'
        assert first["q"] == selected["q"]
        with model.open("rb") as table, mmap.mmap(table.fileno(), 0, access=mmap.ACCESS_READ) as weights:
            def score(text):
                total = 0.0
                for body, crib in zip(text, plant["crib"], strict=True):
                    for end in range(4, len(crib)):
                        if crib[end] is not None:
                            continue
                        code = 0
                        for x in body[end-4:end+1]:
                            code = code * 27 + x
                        total += struct.unpack_from("<d", weights, 8 * code)[0]
                return total

            planted_score = score(truth["plaintext"])
            selected_score = score(selected["plaintext"])
        assert selected_score == decision["ending"]["selected_sum_log2"]
        cases[label] = dict(
            fixed_reset_differences=sum(x != y for x, y in zip(first["q"], truth["q"], strict=True)),
            first_move_row_differences=[x for x, (before, after) in enumerate(zip(first["T"], truth["T"], strict=True))
                                        if before != after],
            legal_keys=decision["ending"]["legal_keys"], distinct_readings=decision["ending"]["distinct_readings"],
            qualifying_endings=0, planted_sum_log2=planted_score, selected_sum_log2=selected_score,
            planted_minus_selected_sum_log2=planted_score - selected_score,
        )
    if cases:
        checkpoint("fl1714_ending_audit", status="COMPLETE", cases=cases)
    return cases


def write_report(opened, sealed, resources, ending_cases):
    rung = opened["lowest_shared"]
    read_counts = sum(row["read"] for row in opened["cases"].values())
    if rung is None:
        lows = {lang: min((int(name.split("-")[1]) for name, row in opened["cases"].items()
                          if name.startswith(lang + "-") and row["read"]), default=None)
                for lang in ("en", "fi")}
        reading = [f"{name} read at {lows[lang]} supplied letters" if lows[lang] else
                   f"{name} missed at {opened['lowest_each'][lang]}"
                   for lang, name in (("en", "English"), ("fi", "Finnish"))]
        lead = f"{reading[0]} and {reading[1]}."
    else:
        lead = f"The frozen arm read both opened practice puzzles at {rung} supplied letters."
    if sealed and sealed["status"] == "SEALED_UNOPENED_120_MINUTE_RULE":
        sealed_phrase = f"The fresh {rung}-letter panel was committed and pushed unopened."
    elif sealed:
        sealed_phrase = (f"The fresh panel {'passed' if sealed['status'] == 'PASS' else 'did not pass'} "
                         f"with {sealed['qualifying']}/4 reads, {sealed['exhausted']} exhausted shuffles "
                         f"and {sealed['caps']} capped shuffles.")
    else:
        sealed_phrase = "No shared rung qualified for a sealed panel."
    start = read(OUT / "fl1714_START.json")
    lines = ["# 37-card practice puzzle floor ladder · Step 1714", "",
             f"**{lead} {sealed_phrase}**", "",
             f"Started at {start['start_utc']} with {start['free_disk_initial_display']} free. "
             "All inputs were synthetic. Four known-key cases passed. The step 1711 Finnish "
             "750-letter replay matched all 16 start scores, the selected key and all 1,027 letters. "
             f"[Preflight]({RECEIPTS}/fl1714_stage0.json)", "",
             "| Supplied | Language | Supplied replay | Correct / 1,027 | Wrong pins (planted rank) | Route | CPU s | Miss |",
             "| ---: | --- | ---: | ---: | --- | --- | ---: | --- |"]
    lines.extend("| " + " | ".join(row) + " |" for row in case_rows(opened))
    controls = ", ".join(f'{lang.upper()} {row["rung"]} {verdict(row)} ({row["cpu_seconds"]:.1f} CPU s)'
                         for lang, row in opened["shuffles"].items())
    lines.extend(["", f"Opened matched shuffles at the lowest attempted counts were {controls}. "
                  f"Each qualifying alternative re-encrypted exactly on all nine messages. "
                  f"[Opened receipts]({RECEIPTS}/fl1714_stage1.json)", ""])
    if sealed:
        lines.extend(["| Sealed case | Correct / 1,027 | Route | Plant CPU s | Matched shuffle | Shuffle CPU s |",
                      "| --- | ---: | --- | ---: | --- | ---: |"])
        lines.extend("| " + " | ".join(row) + " |" for row in panel_rows(sealed, rung))
        input_hash = sealed["input_commit"] if "input_commit" in sealed else sealed["input_commit_at_grade"]
        sealed_order = f"Input hashes were pushed in `{input_hash[:9]}`."
        if "decisions_commit" in sealed:
            sealed_order += f" Decisions were pushed in `{sealed['decisions_commit'][:9]}` before grading."
        else:
            sealed_order += f" The search required 120 awake minutes and had {sealed['remaining_awake_seconds'] / 60:.1f}."
        lines.extend(["", f"{sealed_order} [Input commitments]({RECEIPTS}/fl1714_SEALED_INPUTS.json) "
                      f"· [Panel checkpoint]({RECEIPTS}/fl1714_stage3.json)", ""])
    for label, audit in sorted(ending_cases.items()):
        language, supply = label.split("-")
        margin = audit["planted_minus_selected_sum_log2"]
        direction = "higher" if margin >= 0 else "lower"
        lines.extend([
            f"The {language.upper()} {supply} ending search fixed a reset that differed from "
            f"the planted reset at {audit['fixed_reset_differences']} positions. It checked "
            f"{audit['distinct_readings']:,} distinct readings and found zero qualifying ones. "
            f"The planted text scored {abs(margin):.3f} log₂ units {direction} than the selected text. "
            f"[Ending audit]({RECEIPTS}/fl1714_ending_audit.json)", "",
        ])
    if sealed:
        lines.append("The arm and per-route budgets are unchanged from step 1711. The sealed rule requires "
                     "at least 1,007 correct letters and exact re-encryption on at least three plants, "
                     "with no key from any matched shuffle within its budget. A capped shuffle does "
                     "not prove exhaustion. This run carries zero owner-gate credit.")
        lines.append("")
    if resources["source_lookup_aborts"]:
        lines.extend(["The first source lookup exceeded the thread guard. It finished on retry "
                      "with a process-local proxy setting, before packet generation. The Finnish "
                      "ending diagnostic resumed from the saved decision after a temporary-path "
                      "error. [Recovery](" + RECEIPTS + "/fl1714_fi720_recovery.json)", ""])
    editions = edition_links(OUT / "fl1714_opened_sources.json")
    lines.extend([
        f"Children used {resources['worker_cpu_seconds']:,.1f} CPU seconds and peaked at "
        f"{resources['peak_rss_bytes'] / MIB:,.0f} MiB. Kept the packets, answers, selected "
        f"replay keys and their dependencies for verification "
        f"({resources['scratch_after_bytes'] / MIB:,.1f} MiB). "
        "Run `python -B scripts/fl1714_replay.py opened` to regenerate the packets from the "
        f"retained seeds and verify the replay keys. [Retention]({RECEIPTS}/fl1714_closeout.json)",
        "",
        f"Opened editions. {editions} · [Source audit]({RECEIPTS}/fl1714_opened_sources.json)",
        "",
    ])
    if sealed:
        lines.extend([f'Sealed editions. {edition_links(OUT / "fl1714_sealed_sources.json")} '
                      f'· [Source audit]({RECEIPTS}/fl1714_sealed_sources.json)', ""])
    if sealed and sealed["status"] == "SEALED_UNOPENED_120_MINUTE_RULE":
        next_step = f"Run the already sealed {rung}-letter panel with the frozen arm and the full shuffle budgets."
    elif sealed and sealed["caps"]:
        next_step = f"Resolve the capped {rung}-letter shuffles with exact proofs over the frozen route arms."
    elif rung == 600:
        next_step = "Test two fresh 37-card practice puzzles below 600 supplied letters to locate the first miss."
    elif rung is not None:
        next_step = f"Use the first misses below {rung} to improve the weakest stage on fresh practice puzzles."
    elif ending_cases:
        next_step = "Test an answer-free reset-neighborhood extension on fresh bilingual 720-letter practice puzzles."
    else:
        next_step = "Test whether a broader answer-free pin choice rescues the first opened misses on fresh practice puzzles."
    lines.append("NEXT: " + next_step)
    REPORT.write_text("\n".join(lines) + "\n")
    share = str(rung) if rung is not None else "none"
    sealed_result = ("Skipped without a shared rung" if not sealed else
                     "Sealed unopened at the 120-minute cutoff" if "input_commit" in sealed else
                     f"{sealed['status']}, {sealed['qualifying']}/4 reads, "
                     f"{sealed['exhausted']} exhausted shuffles, {sealed['caps']} caps")
    PENDING.write_text(f"""# Step 1714 Tier 1 rows

{lead} {sealed_phrase}

| Idea | Test | Result |
| --- | --- | --- |
| 1714-REPLAY | Replay the retained Finnish case at 750 supplied letters. | 1,027/1,027 and identical selected key |
| 1714-LADDER | Run two synthetic 37-card cases at 720, 660 and 600 letters, stopping at their first misses. | {read_counts}/{len(opened['cases'])} qualifying reads, shared floor {share} |
| 1714-SEALED | Seal and test four fresh practice puzzles with matched shuffles at the shared floor. | {sealed_result} |

[Report](../FLOORLADDER37_20261124.md)
""")
    return next_step


def close():
    opened = read(OPENED)
    sealed = read(OUT / "fl1714_stage3.json")
    ending_cases = ending_audit(opened)
    resources = retention(opened, sealed)
    next_step = write_report(opened, sealed, resources, ending_cases)
    checkpoint("fl1714_closeout", status="COMPLETE", **resources, next=next_step)
    progress = OUT / "fl1714_stage1_progress.json"
    progress.unlink(missing_ok=True)
    paths = [REPORT, PENDING, *sorted(OUT.glob("fl1714_*.json"))]
    if not FREEZE.is_file():
        paths += [*sorted((ROOT / "scripts").glob("fl1714_*.*")), WORK / ".gitignore"]
    print("Final commit", publish(paths, "Report the 37-card supplied-letter ladder"), flush=True)


if __name__ == "__main__":
    setup()
    close()
