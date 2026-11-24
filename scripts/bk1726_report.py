"""Write the step report, lane-one ledger handoff, and retention receipt."""

import bk1726_runtime as rt
import ld1719_runtime as frozen
from fl1714_develop import cpu_seconds

NOTE = rt.ROOT / "notes/BRACKET43_20261124.md"
PENDING = rt.ROOT / "notes/pending/step1726_IDEAS_ROWS.md"
TIERS = dict(TIME_CAP="capped", EXHAUSTED="exhausted", PROVED_KEYLESS="proved keyless", LEGAL_KEY="legal key")


def owned_files():
    return sorted(file for file in rt.WORK.rglob("*") if file.is_file())


def retention():
    start_files = owned_files()
    before = sum(f.stat().st_size for f in start_files)
    timings = [rt.read(f) for f in (rt.WORK / "tmp").glob("*.timing.json")]
    removed = []
    if before > rt.GIB:
        # Preserve sealed progress and opened selected proposal data. The
        # recorded complete opened starts can be replayed from their inputs.
        opened = rt.read(rt.OUT / "STAGE1.json") or {}
        selected = set()
        for rows in opened.get("rungs", {}).values():
            for row in rows.values():
                for kind in ("selection", "original_selection"):
                    proposal = row["case"].get(kind, {}).get("proposal")
                    if proposal:
                        selected.add((rt.ROOT / proposal["path"]).with_suffix(".npz"))
        candidates = [p for p in rt.RUNS.glob("bk1726_opened-*.start-*.npz") if p not in selected]
        candidates += list(rt.TMP.glob("ld1719_opened-*.export.json"))
        for file in candidates:
            removed.append(rt.pin(file))
            file.unlink()
    after_files = owned_files()
    intake = rt.read(rt.OUT / "SEALED_INPUTS.json") or {}
    committed = {spec["path"]: spec for spec in
                 [*intake.get("answer_commitments", {}).values(), *([intake["source_commitment"]]
                                                                  if intake else [])]}
    retained = []
    for file in after_files:
        rel = str(file.relative_to(rt.ROOT))
        if rel in committed:
            assert file.stat().st_size == committed[rel]["bytes"]
            retained.append(committed[rel])
        else:
            retained.append(rt.pin(file))
    return rt.checkpoint("RETENTION", status="COMPLETE", before_bytes=before,
                         kept_bytes=sum(spec["bytes"] for spec in retained),
                         cpu_seconds=cpu_seconds(timings), worker_launches=len(timings),
                         peak_worker_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
                         peak_sampled_worker_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
                         kept=retained, removed=removed)


def show(report, preflight, sealed, seal, info):
    rungs = report.get("rungs", {})
    lowest = report.get("lowest_eligible")
    break_rung = report.get("break_rung")
    readable = any(row["grade"]["qualifying"] for rows in rungs.values() for row in rows.values())
    readable |= bool(sealed.get("qualifying"))
    if not rungs:
        title = "The preflight stopped the bracket." if preflight.get("status") != "PASS" else "No opened rung finished."
    elif lowest is not None:
        title = f"Readable practice text appeared in both languages at {lowest} supplied letters."
    elif readable:
        title = "Readable practice text appeared. No rung qualified for the sealed panel."
    else:
        title = "No readable practice text appeared in the opened bracket."
    lines = ["# 43-card supplied-letter bracket · Step 1726", "", f"**{title}**", ""]
    if preflight.get("status") == "PASS":
        begin = rt.read(rt.START)["start_utc"]
        lines.append(f"Started {begin} UTC. The frozen asset and dependency pins, five-GiB allocation "
                     "probe, known-key round trip and zero-tolerance 1724 witness replay passed.")
    else:
        lines.append(str(preflight.get("reason", "No preflight result.")))
    if rungs:
        lines.extend(["", "| Supplied | Language | Correct / 1,027 | Proposal replay | Wrong used rows | Wrong reset names | Planted rows missing | Route | CPU s |",
                      "| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |"])
        for rung in (720, 600, 480, 780):
            for label, row in rungs.get(str(rung), {}).items():
                metric, grade = row.get("metrics") or {}, row["grade"]
                correct = grade["correct"] if grade["correct"] is not None else "—"
                replayed = f"{metric['proposal_hits']}/{rung}" if metric else "—"
                counts = [len(metric[k]) if metric else "—"
                          for k in ("wrong_used_rows", "wrong_reset_names", "missing_planted_rows")]
                route = row["route"] or "—"
                if row["blocker"] and row["case"].get("selection", {}).get("handoff", {}).get("status") == "IMPROVED":
                    route = "repair capped, reranked engine unrun"
                elif row["blocker"]:
                    route += " (stage limit)"
                elif grade["correct"] is None:
                    arm = row["case"].get("v2", row["case"])
                    state = arm.get("repair", arm.get("primary", {})).get("status")
                    if state:
                        route += f" ({TIERS.get(state, state.lower().replace('_', ' '))})"
                lines.append(f"| {rung} | {label[:2].upper()} | {correct} | {replayed} | "
                             f"{counts[0]} | {counts[1]} | {counts[2]} | {route} | {row['cpu_seconds']:.1f} |")
        lines.extend(["", "The proposal columns describe the frozen first choice and its stored top 128 rows per letter. "
                      "The correct count comes from the legal replay witness. The same two synthetic plants "
                      "were reused across the nested masks."])
        if break_rung is not None:
            lines.extend(["", f"The first confirmed break was at {break_rung} supplied letters."])
        elif report.get("first_unqualified_rung") is not None:
            lines.extend(["", f"The first rung without two qualifying reads was {report['first_unqualified_rung']}. "
                          "The stage limit blocked a full reranked engine allocation."])
        for tag, diagnostic in report.get("oracle", {}).items():
            if "wrong_names" not in diagnostic:
                lines.append(f"{tag} oracle stopped at the awake limit.")
                continue
            metric = rungs[tag.split("-")[-1]][tag.split("-")[-2]]["metrics"]
            rows, names = diagnostic.get("rows", {}), diagnostic.get("names", {})
            lines.append(f"{tag} replayed {diagnostic['only_rows_hits']} supplied positions with planted rows "
                         f"and {diagnostic['only_names_hits']} with planted names. "
                         f"The row-only and name-only search decisions were {oracle_route(rows)} and "
                         f"{oracle_route(names)}, respectively. The initial first choice omitted "
                         f"{len(metric['missing_planted_rows'])} used planted rows, of which "
                         f"{len(metric['missing_from_all_completed_starts'])} were absent across all completed starts.")
            for label, arm in (("planted rows", rows), ("pinned reset names", names)):
                fixed = arm.get("grade") or arm.get("repair_grade") or {}
                if fixed.get("correct") is not None:
                    lines.append(f"Using the {label} recovered {fixed['correct']}/1,027 letters with a legal key.")
    if (rt.OUT / "STAGE1_RESUME.json").exists():
        lines.extend(["", "The wrapper restarted from saved engine and repair receipts after an import "
                      "registered a signal handler in a supervising thread."])
    if report.get("shuffles"):
        desc = []
        for tag, row in report["shuffles"].items():
            desc.append(f"{tag.removesuffix('-shuffle')} {TIERS[row['status']]} ({row['timing']['cpu_seconds']:.1f} CPU s)")
        lines.extend(["", "Opened shuffles each received 480 s. " + ", ".join(desc) + ". "
                      "A cap records the search outcome and leaves keylessness unresolved."])
    if report.get("blockers"):
        lines.extend(["", "Awake-limit or execution blockers. " + " ".join(report["blockers"])])
    if lowest is not None:
        lines.extend(["", f"The sealed rung was {lowest}."])
    if seal:
        done = len(seal["finished"])
        if sealed:
            lines.append(f"The sealed panel graded {sealed['qualifying']}/4 qualifying plants, "
                         f"with status `{sealed['status']}`.")
        else:
            lines.append(f"The sealed panel is ungraded, with {done}/6 decisions pushed. "
                         f"{seal.get('reason') or 'All decisions are available for grading.'} "
                         f"Input commit `{seal['inputs_commit'][:12]}`.")
        for label in seal["finished"]:
            row = rt.read(rt.OUT / f"{seal['tags'][label]}.json")
            decision = TIERS.get(row["status"], row["status"].lower().replace("_", " "))
            lines.append(f"{label} {decision} via {row['route']} in {row['cpu_seconds']:.1f} CPU s.")
    lines.extend(["", ("Stored move-row coverage fell as supplied letters dropped, even with exact reset names. "
                        "The measurements provide no path to zero supplied letters."
                        if rungs else "The run did not measure a curve toward zero supplied letters."),
                  f"The synthetic practice runs carry zero owner-gate credit. All workers used "
                  f"{info['cpu_seconds']:.1f} CPU s in total. Kept "
                  f"{info['kept_bytes']/2**20:.1f} MiB of task-local inputs, answer material, and solver files for "
                  "replay or continuation.",
                  "Initial filename discovery traversed the results directory. Archived result contents were "
                  "read through named paths.",
                  "", "[Compact receipts](../results/bracket43_1726_20261124/)",
                  "", f"NEXT: {next_task(report, seal, sealed)}"])
    NOTE.write_text("\n".join(lines) + "\n")


def oracle_route(result):
    status = result.get("status", "unrun")
    if "repair" in result:
        status += f" / {result['repair']['status']}"
    return status


def next_task(opened, seal, sealed):
    if seal.get("remaining"):
        return "Resume the published sealed 43-card panel in its fixed order with the same allocations."
    if seal and not sealed:
        return "Verify all six published decisions, then grade the locked 43-card panel."
    if opened.get("break_rung") is not None:
        return "Measure planted move-row candidate coverage on fresh 43-card pairs at the bracket boundary."
    if opened.get("lowest_eligible") is not None:
        return "Repeat the lowest qualifying rung on fresh 43-card pairs before moving the supplied-letter limit."
    return "Complete the first unfinished opened rung under the frozen 1719 allocations."


def ledger(opened, seal, sealed):
    rungs = opened.get("rungs", {})
    rung_text = ", ".join(f"{rung} " + "/".join(
        str(row["grade"]["correct"]) if row["grade"]["correct"] is not None else "no witness"
        for row in rows.values()) for rung, rows in rungs.items()) or "opened bracket unrun"
    read_count = sum(row["grade"]["qualifying"] for rows in rungs.values() for row in rows.values())
    lowest = opened.get("lowest_eligible")
    judgment = "UNCLEAR" if lowest is None else "NOTHING for Eye evidence"
    rows = ["# Step 1726 pending Tier 1 rows", "",
            "| ID | Hypothesis and expected observation | Test | Result |",
            "| --- | --- | --- | --- |",
            f"| 1726-BRACKET43 | The frozen 43-card pipeline can recover both synthetic languages below 840 with legal replay. | Descending opened masks and a single 780 check if both fail at 720. | {judgment}. {rung_text} of 1,027, {read_count} qualifying reads. |"]
    if seal:
        status = f"{sealed['qualifying']}/4 qualifying" if sealed else f"{len(seal['finished'])}/6 decisions pushed, ungraded"
        rows.append(f"| 1726-SEALED43 | An opened rung holds on fresh English and Finnish practice cases. | Locked 2+2 panel with matched full-budget shuffles at {lowest}. | UNCLEAR for Eye evidence. {status}. |")
    first = (f"The opened 43-card bracket had {read_count} qualifying practice readings"
             + (f", and {lowest} supplied letters qualified for a sealed panel." if lowest is not None else "."))
    second = ("The fresh panel used synthetic puzzle messages and grants zero Eye recovery credit."
              if seal else "The work used synthetic puzzle messages and grants zero Eye recovery credit.")
    rows.extend(["", first + " " + second, "", "[Report](../BRACKET43_20261124.md)"])
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text("\n".join(rows) + "\n")


def opened_draw():
    from sc1409_replay_io import text_hash

    evaluator = frozen.EVALUATOR
    sources = evaluator / "ld1719_opened_sources.json"
    if not sources.exists():
        return
    works = rt.read(sources)["works"]
    draws = {}
    for label, work in works.items():
        answer = evaluator / f"ld1719_opened-{label}.answer.json"
        if answer.exists():
            truth = rt.read(answer)
            draws[label] = dict(source=work, answer=rt.pin(answer), base_seed=truth["draw_seed"],
                                draw=truth["draw"], plaintext_sha256=text_hash(truth["plaintext"]))
    rt.checkpoint("OPENED_DRAW", status="RECORDED", source_commitment=rt.pin(sources),
                  draws=draws, generation="ld1719_packets.generate('opened', label, work)",
                  pipeline=rt.pin(rt.FREEZE1719))


def main():
    rt.setup()
    opened_draw()
    opened = rt.read(rt.OUT / "STAGE1.json") or {}
    preflight = rt.read(rt.OUT / "STAGE0.json") or {}
    sealed = rt.read(rt.OUT / "STAGE3.json") or {}
    sessions = sorted(rt.OUT.glob("SESSION[1-9].json"))
    seal = rt.read(sessions[-1]) if sessions else {}
    info = retention()
    show(opened, preflight, sealed, seal, info)
    ledger(opened, seal, sealed)
    tracked = [NOTE, PENDING, *sorted(rt.OUT.glob("*.json")),
               *sorted((rt.ROOT / "scripts").glob("bk1726_*.py"))]
    revision = frozen.publish(tracked, "Report the frozen 43-card supplied-letter bracket")
    print("RESULT_COMMIT", revision, flush=True)


if __name__ == "__main__":
    main()
