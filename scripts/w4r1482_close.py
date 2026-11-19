"""Report the W4 repair result and pin task-local bulk captures."""
from pathlib import Path
import shutil
import sys

from sc1409_replay_io import pin, read, verify, write
from w4r1482_run import CASES, ENGLISH, OLD, start_stage
from w4r1482_watch import OUT, WORK, checkpoint, setup

REPORT = Path("notes/W4REPAIR_20261119.md")
PENDING = Path("notes/pending/step1482_IDEAS_ROWS.md")
LINK = "../results/w4repair_1482_20261119"


def row(name):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else {}


def sec(value):
    return "—" if value is None else f"{value:.1f}"


def field(value):
    return "—" if value is None else str(value)


def cell(result):
    if result is None:
        return "not run"
    selected = result.get("C1")
    return " / ".join((
        str(result["certificates"]), sec(result["first_raw_from_launch"]),
        sec(result["first_certificate_from_launch"]), field(result.get("best_correct")),
        "abstain" if selected is None else str(selected["correct"]),
    ))


def current_picks(pilot, panel):
    return [q for q in {**pilot.get("cases", {}), **panel.get("cases", {})}.values()
            if q.get("C1") and q.get("origin") != "1476"]


def next_task(pilot, panel, handoff):
    if handoff == "HANDOFF_WRITTEN":
        return "Run the sealed W4 7/16 gate and matched shuffle in lane 3."
    if panel.get("status") == "FAIL":
        bad = [x for x in panel["cases"].values() if x.get("arm") == "PR"
               and x.get("case") in ENGLISH and x.get("miss") == "selection-limited"]
        if bad:
            return ("Replay C1 on the exact new_en_A pool with and without repair candidates to locate "
                    "the English abstention.")
    if pilot.get("P_new_en_C1_first_SAT") is not None:
        return "Test assumption-guided suffix replay on opened English W4 cases to turn early SAT assignments into nine-message certificates."
    return "Test exact support from one shared move row across repeated known-prefix card paths on the opened English W4 first-model control."


def archived_oracles():
    from cl1466_engine import load_case
    from lr1434_score import Model
    from w4r1482_run import matching, manifest, records, score_comparison, verified_path, verified_record

    specs = row("STAGE0")["inputs"]
    entries = manifest(OLD)
    audited = {}
    for name, rung in (("A_en", "A"), ("C_en", "C")):
        case = load_case(verify(specs[name]["packet"])["path"])
        truth = read(verify(specs[name]["answer"])["path"])["plaintext"]
        model = Model(case)
        pool = []
        for arm in ("O1", "O2", "O3", "O4"):
            path = f"generated/w4e1476/outputs/{name}_{arm}.json"
            for record in records(verified_path(entries[path], path)):
                text = record["witness"]["plaintext"]
                pool.append((matching(truth, text), model.score(text), arm, record))
        best = max(pool, key=lambda entry: entry[:2])
        strongest = max(pool, key=lambda entry: entry[1])
        rows = {}
        for tag, entry in (("best_characters", best), ("highest_S5", strongest)):
            verified_record(case, entry[3], rung)
            rows[tag] = dict(arm=entry[2], **score_comparison(case, truth, entry[3]))
        audited[name] = rows
    return audited


def repair_audit(stages):
    from cl1466_engine import load_case
    from lr1434_score import Model
    from w4c1471_grade import replay, w4_physical
    from w4r1482_engine import changes_outside

    checked = {}
    inputs = row("STAGE0")["inputs"]
    for stage in stages:
        for tag, report in stage.get("cases", {}).items():
            if report.get("arm") != "PR" or report.get("output") is None:
                continue
            capture = read(verify(report["output"])["path"])
            case = load_case(verify(inputs[report["case"]]["packet"])["path"])
            model = Model(case)
            records = {record["text_sha256"]: record for record in capture["certificates"]}
            accepted = {trial["accepted"]["text_sha256"]: trial for trial in capture["repair_attempts"]
                        if trial["accepted"] is not None}
            # The watchdog can interrupt an attempt after its accepted witness was
            # snapshotted but before the window metadata snapshot. Record the count.
            repaired = {digest: record for digest, record in records.items() if record["origin"] == "window"}
            assert set(accepted) <= set(repaired)
            for digest, trial in accepted.items():
                previous = records[trial["incumbent_sha256"]]["witness"]["plaintext"]
                new = repaired[digest]["witness"]["plaintext"]
                interval = (trial["message"] - 1, trial["first"] - 1, trial["last"])
                assert not changes_outside(case, previous, new, interval)
                assert model.score(previous) == trial["incumbent_S5"]
                assert model.score(new) == trial["accepted"]["S5"] > model.score(previous)
                replay(case, repaired[digest], w4_physical)
            checked[tag] = dict(verified_window_repairs=len(accepted),
                                missing_window_metadata=len(repaired) - len(accepted))
    return checked


def restore_finnish_p():
    from w4r1482_panel import frozen, grade, persist
    from w4r1482_run import BUDGET, inputs, puzzle_job
    from w4r1482_watch import GIB, remaining, solo

    plan = row("PANEL_PLAN")
    if not any(o["case"] == "C_fi" and o["arms"] == ["P"] for o in plan["omitted"]):
        return
    # This is the last queued control. Once reaped there is a spare worker,
    # even when the other lane is still finishing its English control.
    assert row("CAPTURE_panel_control_C_fi")["child"]["reaped"]
    if remaining() < BUDGET + 210 or shutil.disk_usage(WORK).free < 6 * GIB:
        checkpoint("STAGE3_SUPPLEMENT", status="SKIPPED_TIME_OR_DISK")
        return
    freeze = frozen()
    tag = "panel_P_C_fi"
    spec = inputs(include_answers=True)["C_fi"]
    checkpoint("STAGE3_SUPPLEMENT_START", status="RESTORING_OMITTED_FI_P")
    child = solo(puzzle_job(tag, spec, "C", "P", seed=freeze["seed"]))
    persist(tag, child)
    result = grade(tag, "C_fi", "P", "C", spec, child)
    checkpoint("STAGE3_SUPPLEMENT", status="COMPLETE", cases={tag: result})


def close():
    s0, s1, s2, s3, s4 = (row(f"STAGE{i}") for i in range(5))
    additional = row("STAGE3_SUPPLEMENT")
    restored = additional.get("status") == "COMPLETE"
    if restored:
        s3["cases"].update(additional["cases"])
        s3["omitted"] = [omit for omit in s3["omitted"]
                         if not (omit["case"] == "C_fi" and omit["arms"] == ["P"])]
    handoff = s4.get("status", "NOT_AUTHORIZED")
    nxt = next_task(s2, s3, handoff)
    oracles = archived_oracles()
    picks = current_picks(s2, s3)
    best_pick = max((q["C1"]["correct"] for q in picks), default=None)
    language = ("C1 selected no new readable synthetic text." if best_pick is None else
                f"C1 selected readable synthetic text, with a best selection of {best_pick:,}/1,027.")
    result = {
        "PASS": (f'The opened W4 panel passed with {s3.get("English_PR_passes", 0)}/5 English '
                 "P+R selections and an exact Finnish selection."),
        "FAIL": (f'The opened W4 panel failed with {s3.get("English_PR_passes", 0)}/5 English '
                 "P+R selections at or above 1,007."),
        "SKIPPED_PILOT_STOP": "The pilot stopped the W4 development panel.",
        "INCOMPLETE": "The awake-time launch floor left the W4 development panel incomplete.",
    }.get(s3.get("status"), "The W4 development panel was not reached.")
    exact_pr = [name for name in CASES
                if s3.get("cases", {}).get(f"panel_PR_{name}", {}).get("best_correct") == 1027]
    if exact_pr:
        exact_text = " and ".join(exact_pr)
        headline = f"P+R recovered exact synthetic text on {exact_text}. {result}"
    else:
        headline = f"{language} {result}" if best_pick is not None else f"{result} {language}"
    lines = [
        "# W4REPAIR · step 1482", "", f"**{headline}**", "",
        "## Archived diagnosis", "",
        "All five planted keys reproduced nine messages. Three English archives had solver certificates. "
        "Replays for both empty new C archives used the opened planted keys.", "",
        "| Puzzle | Correct in best wrong text | Errors by message 1–9 | S5 truth / wrong |",
        "| --- | ---: | --- | ---: |",
    ]
    for case in ("A_en", "C_en", "new_en_A"):
        item = s0.get("cases", {}).get(case, {}).get("best_wrong")
        if item:
            counts = ", ".join(str(x["length"]-x["correct"]) for x in item["by_message"])
            score = item["total"]["S5"]
            lines.append(f'| {case} | {item["correct"]} | {counts} | {score["truth"]:.4f} / {score["candidate"]:.4f} |')
    lines += [
        "",
        "Truth scored higher in every changed message under both tables. The new_en_A archive also had "
        f"an exact text. [Contiguous runs and scores]({LINK}/STAGE0.json)", "",
        "Supplied-clue archives peaked at 970 on A_en and 917 on C_en, both below the planted S5. "
        f"[Oracle comparison]({LINK}/ARCHIVED_ORACLES.json)", "",
        "## Exactness and pilot", "",
    ]
    if s1.get("status") == "PASS":
        t = s1["toys"]
        r = t["R"]
        profiles = s1["P_at_449_known"]
        count = ", ".join(f'{label} {q["clauses_added"]:,}' for label, q in profiles.items())
        lines += [
            f'P and the pinned engine matched exhaustive search on {t["toys"]} seven-card toys, '
            f'with {t["keys"]:,} legal keys and {t["texts"]:,} case-level texts. R matched all '
            f'{r["exact_neighborhoods"]} exact window sets with {r["legal_alternatives"]} alternatives, '
            f'accepted {r["improved"]} score improvements and rejected {r["rejected"]} legal proposals '
            f'on score. [Exactness]({LINK}/STAGE1.json)', "",
            f'At 449 known letters, added clauses were {count}. The native masks already had '
            "the single-arc reachability closure on all seven builds. P added direct card-position "
            "supports and two-step move implications for SAT search.", "",
            "R ranked 16-, 32- and 64-letter windows by C1’s five-gram terms, with starts eight letters "
            "apart plus run boundaries and 18 seconds per window. Accepted repairs preserved outside-window "
            f"letters, improved total S5 and re-encrypted nine messages. [Settings]({LINK}/FREEZE.json)", "",
        ]
    if s2:
        lines += [
            "Each cell gives distinct certificates / first raw SAT seconds / first legal certificate "
            "seconds / best correct / C1 correct. Timing includes startup. An em dash marks unavailable "
            "data. The seeded pilot counts the archived starting certificate.", "",
            "| Pilot puzzle and arm | Certificates / raw s / legal s / best / C1 |",
            "| --- | --- |",
        ]
        for name, item in s2["cases"].items():
            label = {"pilot_PR_A_en": "A_en · rung A P+R",
                     "pilot_P_new_en_C1": "new_en_C1 · rung C P",
                     "pilot_variance_new_en_C1": "new_en_C1 · rung C control, seed 1482"}[name]
            lines.append(f"| {label} | {cell(item)} |")
        a = s2["cases"].get("pilot_PR_A_en", {})
        lines += [
            "",
            f'A_en tried {a.get("repair_attempts", 0)} windows, accepted {a.get("accepted_repairs", 0)} '
            f'and gained {field(s2["A_en_repair_gain"])} correct characters. The pilot required a '
            f'30-character gain or a first raw SAT assignment on new_en_C1. The original seed-1409 '
            f'1476 control had five raw assignments and zero certificates on this puzzle. [Pilot]({LINK}/STAGE2.json)', "",
        ]
    lines += ["## W4 tracking", ""]
    if s3.get("cases"):
        lines += [
            "| Puzzle | P | P+R | Frozen control |",
            "| --- | --- | --- | --- |",
        ]
        for case in CASES:
            cols = " | ".join(cell(s3["cases"].get(f"panel_{arm}_{case}"))
                              for arm in ("P", "PR", "control"))
            lines.append(f"| {case} | {cols} |")
        lines += [
            "",
            f'P+R had {s3["paired_PR_passes"]}/{len(s3["paired_English"])} paired English passes '
            f'versus {s3["paired_control_passes"]} for the control. '
            + ("C1 selected the exact Finnish P+R text. " if s3["Finnish_exact"] else
               "The Finnish P+R arm missed exact C1 recovery. ")
            + f"[Panel]({LINK}/STAGE3.json)", "",
        ]
        if restored:
            lines += [f"The anticipated Finnish P-only drop was restored in the spare worker slot. "
                      f"[Supplement]({LINK}/STAGE3_SUPPLEMENT.json)", ""]
        if s3["omitted"]:
            omissions = ", ".join(f'{"/".join(o["arms"])} on {o["case"]}' for o in s3["omitted"])
            lines += [f"Awake-time or score-rule omissions were {omissions}.", ""]
    else:
        lines += [f"The conditional panel did not run. [Panel checkpoint]({LINK}/STAGE3.json)", ""]
    lines += [
        'W4, floor readers supplied, 29 cards, unknown names, 7/16 known (449/1,027). '
        f'{"Lane 3 received a sealed gate handoff." if handoff == "HANDOFF_WRITTEN" else "No gate handoff or new qualifying tracked rung."} '
        f'Start {s0["start"]["utc"]}, {s0["start"]["free_bytes"] / (1 << 30):.2f} GiB free. '
        "All solver inputs were synthetic. The initial filename listing included the results tree. "
        "Archive content reads used the named opened paths. "
        f'[Clock and artifacts]({LINK}/CLOSEOUT.json) · [Reproduction]({LINK}/REPRODUCE.md)', "",
        f"NEXT: {nxt}", "",
    ]
    REPORT.write_text("\n".join(lines))
    write(OUT / "ARCHIVED_ORACLES.json", oracles)
    if s2:
        summary = (f"Known-prefix propagation matched brute force on {s1['toys']['toys']} seven-card puzzles, "
                   f"and seeded window repair gained {field(s2['A_en_repair_gain'])} characters on the English pilot.")
    else:
        summary = "The pinned opened English certificates were independently replayed."
    tier_line = ("The opened panel passed and the gate handoff went to lane 3." if handoff == "HANDOFF_WRITTEN" else
                 "The run earned no new qualifying W4 7/16 tracked result.")
    pilot_grade = s2.get("status", "NOT_RUN")
    panel_grade = s3.get("status", "NOT_RUN")
    tracked = f"Pilot {pilot_grade}. Panel {panel_grade}. Gate {handoff}."
    PENDING.write_text(f"""# Step 1482 · November 19, 2026

{summary} {tier_line}

| Date / step / tier | Hypothesis and test | Result | Receipt |
| --- | --- | --- | --- |
| 2026-11-19 / 1482 / Tier 1 | Known-prefix card paths bring forward the first complete SAT assignment on opened English W4 puzzles. 29 cards, floor readers, names unknown, 7/16 known. | Exact toy sets. First new_en_C1 raw SAT at {sec(s2.get("P_new_en_C1_first_SAT"))} s. {tracked} | [W4REPAIR](../W4REPAIR_20261119.md) |
| 2026-11-19 / 1482 / Tier 1 | Exact hidden-text windows with frozen C1 scoring improve an archived 909-character certificate under 1,200 awake seconds. | A_en gained {field(s2.get("A_en_repair_gain"))} correct characters. {tracked} | [Pilot](../../results/w4repair_1482_20261119/STAGE2.json) |
""")
    manifest_path = OUT / "BULK_MANIFEST.json"
    write(manifest_path, dict(
        root=str(WORK), reproduction="REPRODUCE.md",
        files=[pin(file) for sub in ("outputs", "inputs")
               for file in sorted((WORK / sub).iterdir()) if file.is_file()],
    ))
    checkpoint("CLOSEOUT", status="COMPLETE", start=read(WORK / "start.json"),
               report=pin(REPORT), pending=pin(PENDING), manifest=pin(manifest_path),
               free_disk_bytes=shutil.disk_usage(WORK).free, next_task=nxt,
               repair_audit=repair_audit((s2, s3)), exact_PR_cases=exact_pr,
               readable_C1_picks=len(picks), best_new_C1=best_pick,
               handoff_written=handoff == "HANDOFF_WRITTEN")


def skip_gate():
    start_stage(4, reserve=45)
    stage = row("STAGE3")
    assert stage.get("status") != "PASS", "A passing panel requires a sealed handoff"
    checkpoint("STAGE4", status="NOT_AUTHORIZED", reason="The required opened development panel did not pass")


if __name__ == "__main__":
    setup()
    {"restore-finnish-p": restore_finnish_p, "skip-gate": skip_gate, "close": close}[sys.argv[1]]()
