"""Grade the opened practice panel and fold the lane-one research ledger."""
from argparse import ArgumentParser
from pathlib import Path
import posixpath
import re
from shutil import rmtree

from cw1655_worker import coordinates
from cw1656_run import FREEZE, OUT, WORK, ROOTS, begin, checkpoint
from cw1656_worker import leaf_id
from fm1577_common import GIB, ROOT, read, write
from gp1581_runtime import pin, same_bytes
from wf1641_fullcrop import INPUT_ROOT, OUT as BASELINE, checked, verify_key

NOTE = ROOT / "notes/WIDTHFIVEFINISH29_20261123.md"
SUPPORT = ROOT / "results/supportladder5_1653_20261123/INPUTS.json"
IDEAS = ROOT / "notes/IDEAS.md"


def present(rows):
    return {tag: read(OUT / f"{name}.json") for tag, name in rows.items()
            if (OUT / f"{name}.json").is_file()}


def diagnostic(runs, settings):
    answers = read(SUPPORT)["roots"]
    result, kept = {}, []
    for tag in ROOTS:
        specification = answers[tag]["source_and_key"]
        data = read(checked(settings["inputs"][tag]))
        answer = read(checked(specification, INPUT_ROOT / f"answers/{tag}.json"))
        assert answer["plaintext"] == data["crib"]
        assert verify_key(data, answer)["exact_letters"] == 1027
        if tag not in runs:
            result[tag] = dict(plant_key_verified=True, status="NO_SEARCH", leaf=None, rank=None)
            continue
        arm = runs[tag]
        detail = arm["detail"]
        order = list(map(tuple, detail.get("order", [])))
        plan = detail.get("split", [])
        bits = tuple(int(answer["T"][letter][site] != site) for letter, site in coordinates(plan))
        assert bits in order
        actual = detail.get("found_leaf")
        rank = order.index(bits) + 1
        alternate = sorted(order).index(bits) + 1
        is_found = actual is not None and tuple(actual) == bits
        assert is_found or bits in set(map(tuple, detail["open_leaves"])), (
            tag, "An independently verified planted key fell in a closed leaf", bits)
        result[tag] = dict(plant_key_verified=True, status=arm["status"], leaf=leaf_id(bits),
                           rank=rank, initially_open=len(order), alternate_rank=alternate,
                           alternate_visits_earlier=alternate < rank,
                           actual_leaf=leaf_id(actual) if actual is not None else None,
                           true_leaf_returned_key=is_found,
                           true_leaf_native_seconds=detail["leaf_seconds"][leaf_id(bits)],
                           true_leaf_visits=detail["leaf_visits"][leaf_id(bits)],
                           prior_true_leaf_seconds=settings["continuations"].get(tag, {}).get(
                               "previous_leaf_seconds", {}).get(leaf_id(bits)),
                           time_to_verified_witness=detail.get("verification_seconds"),
                           counterfactual_runtime="Unknown because the solver shares learned clauses")
        if arm["status"] == "SAT":
            out = WORK / "outputs" / f"{tag}.json"
            assert same_bytes(pin(out), arm["output_pin"])
            recovered = read(out)["certificate"]
            assert verify_key(data, recovered) == arm["independent_replay"]
            result[tag]["planted_key_itself_returned"] = all(recovered[k] == answer[k]
                                                             for k in ("q", "T"))
            location = WORK / "witnesses" / f"{tag}.json"
            location.parent.mkdir(exist_ok=True)
            write(location, recovered)
            kept.append(pin(location))

    row = checkpoint("STAGE5", status="DIAGNOSTIC_ONLY", roots=result, witness_files=kept)
    return row, kept


def curve(arm):
    detail = arm["detail"]
    counts = {str(row["allowance"]): row["closed"] for row in detail.get("rounds", [])}
    durations = detail.get("leaf_seconds", {})
    slow = max(durations, key=durations.get) if durations else None
    return dict(status=arm["status"], seconds=arm["dispatch_seconds"],
                known_budget_seconds=arm["budget_seconds"], closed=counts,
                open=len(detail.get("open_leaves", [])), slowest_leaf=slow,
                slowest_leaf_seconds=durations[slow] if slow is not None else None,
                rounds=detail.get("rounds", []), independent_replay=arm["independent_replay"])


def proposal(curves):
    capped = [tag for tag in ROOTS[:2] if curves[tag]["status"] in {"ARM_CAP", "PER_LEAF_CAP"}]
    path = OUT / "LONG_JOB_PROPOSAL.md"
    if not capped:
        return None
    lines = ["# Width-five practice continuation proposal", "",
             "Status **unsubmitted**. Continue the existing tree on one worker and keep the true moved sites withheld.",
             "",
             "| English root | Closures at 60 / 240 / 960 s | Open | Last-round closures per awake minute | "
             "Proposed cumulative allowance | Fresh-process ceiling |",
             "| --- | --- | ---: | ---: | ---: | ---: |"]
    for tag in capped:
        row = curves[tag]
        last = row["rounds"][-1]
        rate = 60 * last["closed"] / last["seconds"] if last["seconds"] else 0
        increase = 3840 if last["allowance"] == 960 else 960
        planned_native = row["open"] * increase
        total = planned_native + max(180, planned_native // 100)
        lines.append(f"| {tag} | {closed_cells(row)} | {row['open']} | {rate:.3f} | {increase:,} s | "
                     f"{total:,} s ({total/3600:.2f} h) |")
    lines += ["", "The ceiling budgets the proposed allowance afresh on each remaining leaf with at least 180 seconds "
              "for formula construction and teardown. Retain the frozen relative order and import only "
              "recorded exclusions. The previous in-memory learning cannot be restored. The measured closure "
              "rate covers the final visited round and does not estimate the time to a key.", "",
              "Require the same exact nine-body replay. Stop on the first verified key, complete exhaustion, "
              "or the stated budget. Reuse the prior matched-shuffle exclusions. This proposal uses opened "
              "practice roots and cannot earn fresh-panel or recovery-gate credit.", ""]
    path.write_text("\n".join(lines))
    return min(capped, key=lambda tag: (curves[tag]["open"], tag))


def closed_cells(row):
    return " / ".join(str(row["closed"].get(str(t), "—")) for t in (60, 240, 960))


def clean_scratch(kept):
    retain = {ROOT / spec["path"] for spec in kept}
    if kept:
        retain.add(WORK / ".gitignore")
    files = [path for path in WORK.rglob("*") if path.is_file()]
    remove = [path for path in files if path not in retain]
    bytes_removed = sum(path.stat().st_size for path in remove)
    if not retain:
        rmtree(WORK)
    else:
        for path in remove:
            path.unlink()
        for directory in sorted((path for path in WORK.rglob("*") if path.is_dir()),
                                key=lambda path: len(path.parts), reverse=True):
            if not any(directory.iterdir()):
                directory.rmdir()
    return checkpoint("RETENTION", status="CLEANED", files_removed=len(remove),
                      bytes_removed=bytes_removed,
                      largest_retained_bytes=max((path.stat().st_size for path in retain), default=0),
                      kept_witnesses=kept, local_ignore_kept=bool(kept))


def seconds(value):
    return f"{value:,.2f} s" if value is not None else "—"


def report(tracked, checks, curves, diagnostic_row, retention, close, stage4):
    read_now = [tag for tag in ROOTS if tag in curves and curves[tag]["status"] == "SAT"]
    if read_now:
        lead = (f"Readable synthetic practice text replayed on {', '.join(read_now)}. "
                f"Each verified key reproduced 1,027 supplied letters and all nine bodies. "
                f"The four-root development count is **{tracked['roots_read']}/4** including FI0.")
    else:
        lead = ("Neither English continuation produced readable practice text or a key. "
                "FI1 stayed closed because both English roots had to replay exactly. "
                "FI0 remains the only read in the four-root development panel.")
    prefix = f"../{OUT.relative_to(ROOT)}"
    texts = ["# Width-five split continuation · November 23, 2026 UTC", "", lead, "",
             "All roots used 29 cards, 27 floor readers, a common reset and all 1,027 source letters. "
             "The English workers started on the prior 19 and 48 open leaves, with earlier exclusions restored "
             "as clauses. The frozen order favored longer propagation trails. Each sweep shared learning across "
             "its leaves. The three cumulative allowances were 60, 240 and 960 native awake seconds. "
             "Previous search time was recorded separately. New arm caps included formula construction. "
             "A solve result had to arrive within its native cutoff. Measured dispatch times include worker reaping. "
             f"[Freeze]({prefix}/FREEZE.json) · [Input record]({prefix}/STAGE0.json)", "",
             f"The tiny suite matched {checks['keys']} literal keys in {checks['leaves']} selected leaves across "
             f"{checks['cases']} fixtures. Fresh Glucose instances rejected all {checks['empty']} empty "
             f"leaves and confirmed exhaustion after blocking the keys on {checks['nonempty']} others. "
             f"[Exactness]({prefix}/STAGE1.json)", "",
             "| Root | Result and this run's awake time | Closed at 60 / 240 / 960 s | Open | Slowest leaf | Shuffle |",
             "| --- | --- | --- | ---: | --- | --- |"]
    for tag in ROOTS:
        row = curves.get(tag)
        shuffle = tracked["shuffles"][tag]
        shuffle_cell = (f"{'ruled out' if shuffle['status'] == 'UNSAT' else shuffle['status']} · "
                        f"{seconds(shuffle['seconds'])}" if shuffle["seconds"] is not None else "skipped")
        if row is None:
            texts.append(f"| {tag} | Skipped | — | — | — | {shuffle_cell} |")
            continue
        outcome = {"SAT": "Read", "ARM_CAP": "Arm cap", "PER_LEAF_CAP": "Leaf cap"}.get(
            row["status"], row["status"])
        slow = f"`{row['slowest_leaf']}` · {seconds(row['slowest_leaf_seconds'])}"
        texts.append(f"| {tag} | {outcome} · {seconds(row['seconds'])} | {closed_cells(row)} | "
                     f"{row['open']} | {slow} | {shuffle_cell} |")
    caps_before_960 = [tag for tag in ROOTS[:2] if curves[tag]["status"] == "ARM_CAP"
                       and "960" not in curves[tag]["closed"]]
    early_cap = ""
    if len(caps_before_960) == 2:
        early_cap = " Both English arms reached their caps before the 960-second round."
    elif caps_before_960:
        early_cap = f" {caps_before_960[0]} reached its arm cap before the 960-second round."
    texts += ["", "English shuffles are from step 1655. A dash marks a round the solver never entered."
              f"{early_cap} "
              f"[English results]({prefix}/STAGE2.json) · [Second English root]({prefix}/STAGE3.json) · "
              f"[FI1 decision]({prefix}/STAGE4.json)", "", "## Planted leaves, revealed after grading", "",
              "| Root | Planted leaf | Frozen rank | Binary-index rank | Time on planted leaf |",
              "| --- | --- | ---: | ---: | --- |"]
    for tag, row in diagnostic_row["roots"].items():
        if row["status"] == "NO_SEARCH":
            texts.append(f"| {tag} | No split run | — | — | — |")
        else:
            verdict = "key returned" if row["true_leaf_returned_key"] else "no key returned there"
            texts.append(f"| {tag} | `{row['leaf']}` | {row['rank']}/{row['initially_open']} | "
                         f"{row['alternate_rank']}/{row['initially_open']} | "
                         f"{seconds(row['true_leaf_native_seconds'])}, {verdict} |")
    english_diagnostics = [diagnostic_row["roots"][tag] for tag in ROOTS[:2]]
    ranking = ("Both planted English leaves already ranked first under both orders. "
               if all(row["rank"] == row["alternate_rank"] == 1 for row in english_diagnostics)
               else "The binary-index ranking shows which planted leaves move earlier in a sweep. ")
    texts += ["", ranking +
              "Changing the order also changes learned clauses, so elapsed time to a key remains unknown. "
              f"[Diagnostic]({prefix}/STAGE5.json)", "",
              f"Tracked row · step 1656 · width five · 29 cards · full text supplied · "
              f"**{tracked['roots_read']}/4 opened roots** including FI0 at 135.743 s from step 1641. "
              f"New budgets were 2,400 s for EN0, 3,000 s for EN1 and, conditional on both English reads, "
              f"2,700 s for FI1 plus 450 s for its shuffle. Recovery-gate credit was zero. "
              f"[Tracked row]({prefix}/TRACKED_ROW.json) · [FI0](FULLWIDTHFIVE_20261122.md)", ""]
    start = read(OUT / "START.json")["utc"].split(".")[0]
    retained = retention["kept_witnesses"]
    kept_note = (f"Kept {len(retained)} ignored synthetic witness files for independent replay."
                 if retained else "Removed all step-owned ignored scratch.")
    custody = (" During EN0, the Finnish shuffle handoff was restricted to split coordinates and scores."
               f" [Custody]({prefix}/CUSTODY_AMENDMENT.json) ·"
               if (OUT / "CUSTODY_AMENDMENT.json").exists() else "")
    texts += [f"Started {start} UTC. Workers used {close['worker_cpu_seconds']:,.2f} CPU seconds and "
              f"peaked at {close['peak_worker_rss_bytes']/GIB:.2f} GiB RSS. {kept_note}{custody} "
              f"[Resources]({prefix}/CLOSEOUT.json) · [Retention]({prefix}/RETENTION.json)", ""]
    if (OUT / "LONG_JOB_PROPOSAL.md").exists():
        texts += [f"[Unsubmitted long-job proposal]({prefix}/LONG_JOB_PROPOSAL.md)", ""]
    texts += [f"NEXT: {tracked['next']}", ""]
    NOTE.write_text("\n".join(texts))


def fold_pending():
    text = IDEAS.read_text()
    ledger_path = OUT / "LEDGER_FOLD.json"
    already = read(ledger_path)["folded"] if ledger_path.exists() else []
    folded = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        mark = f"<!-- Folded {path.name} sha256:{spec['sha256']} -->"
        if mark not in text:
            def move_link(match):
                absolute = posixpath.normpath(posixpath.join("notes/pending", match[1]))
                return "](" + posixpath.relpath(absolute, "notes") + ")"

            snippet = re.sub(r"\]\((\.\.?/[^)]+)\)", move_link, path.read_text().strip())
            text += "\n\n" + mark + "\n" + snippet + "\n"
        if spec not in already:
            folded.append(spec)
    IDEAS.write_text(text)
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        path.unlink()
    checkpoint("LEDGER_FOLD", status="FOLDED", folded=already+folded, daily_summary_sentences=5)


def ledger(tracked, checks, curves, stage4):
    prefix = f"../{OUT.relative_to(ROOT)}"
    english = [curves[tag] for tag in ROOTS[:2]]
    en_sentence = (f"The first English search left {english[0]['open']} groups of keys open, "
                   f"and the second left {english[1]['open']}.")
    if stage4["status"] == "SKIPPED":
        fi_sentence = "Both earlier English shuffles were ruled out, and the Finnish follow-up was skipped."
    elif stage4["shuffle"] == "UNSAT":
        fi_sentence = "The two earlier English shuffles and the Finnish follow-up shuffle were ruled out."
    else:
        fi_sentence = "The two earlier English shuffles were ruled out, and the Finnish follow-up shuffle remained unresolved."
    header = [
        "## Daily summary — November 23, 2026 UTC, step 1656", "",
        "The longer search accounted for every answer in the chosen branches of the small practice puzzles.",
        en_sentence, fi_sentence,
        f"Across the four practice sets, {tracked['roots_read']} reproduced all nine messages with the letters supplied.",
        f"The next task is to {tracked['next'][0].lower() + tracked['next'][1:].rstrip('.')}.", "",
        "## Step 1656 · WIDTHFIVEFINISH29", "",
        "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
        f"| 1656-W5-SCHEDULE-EXACT | Enumerate the chosen leaves under the new scheduler and check empty leaves in fresh Glucose instances. | PASS. {checks['keys']} literal keys across {checks['leaves']} leaves, {checks['empty']} independently empty. |",
        f"| 1656-W5-EN-CONTINUE | Give the 19 EN0 and 48 EN1 survivors longer on their frozen split. | "
        f"EN0 {english[0]['status']} at {seconds(english[0]['seconds'])} with {english[0]['open']} open. "
        f"EN1 {english[1]['status']} at {seconds(english[1]['seconds'])} with {english[1]['open']} open. |",
        f"| 1656-W5-FI-FOLLOWUP | Run the full frozen split and matched shuffle on FI1 only after both English reads. | "
        f"{stage4['status']}. FI1 plant {stage4.get('plant', 'skipped')}, shuffle {stage4.get('shuffle', 'skipped')}. "
        f"Opened panel {tracked['roots_read']}/4 including FI0. Zero recovery-gate credit. |",
        "", f"[Report](WIDTHFIVEFINISH29_20261123.md) · [Tracked row]({prefix}/TRACKED_ROW.json)", "", ""
    ]
    IDEAS.write_text("\n".join(header) + IDEAS.read_text())
    fold_pending()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--fold-only", action="store_true")
    args = parser.parse_args()
    if args.fold_only:
        fold_pending()
        return
    settings = read(FREEZE)
    runs = present(dict(EN0="STAGE2", EN1="STAGE3", FI1="STAGE4_PLANT"))
    stage4 = read(OUT / "STAGE4.json")
    assert all(row["reaped"] for row in runs.values())
    assert stage4["status"] in {"MEASURED", "SKIPPED"}
    begin("STAGE5")
    cases = read(OUT / "STAGE1.json")["detail"]["cases"]
    checks = dict(cases=len(cases), keys=sum(row["projected_keys"] for row in cases.values()),
                  leaves=sum(row["selected_leaves"] for row in cases.values()),
                  empty=sum(row["independent_empty_leaves"] for row in cases.values()),
                  nonempty=sum(row["independent_exhausted_after_models"] for row in cases.values()))
    diagnostic_row, kept = diagnostic(runs, settings)
    curves = {tag: curve(row) for tag, row in runs.items()}
    priority = proposal(curves)
    fi0 = read(BASELINE / "FI0_RUN.json")
    control = read(BASELINE / "FI0-shuffle_RUN.json")
    shuffles = settings["prior_shuffles"] | {
        "FI0": dict(status=control["status"], seconds=control["seconds"],
                    receipt=pin(BASELINE / "FI0-shuffle_RUN.json"))}
    extra = present({"FI1": "STAGE4_SHUFFLE"})
    if extra:
        fi_control = extra["FI1"]
        assert fi_control["reaped"]
        shuffles["FI1"] = dict(status=fi_control["status"], seconds=fi_control["dispatch_seconds"],
                               receipt=pin(OUT / "STAGE4_SHUFFLE.json"))
    else:
        shuffles["FI1"] = dict(status="SKIPPED", seconds=None)
    roots_read = int(fi0["status"] == "SAT") + sum(row["status"] == "SAT" for row in runs.values())
    silent = all(row["status"] == "UNSAT" for row in shuffles.values())
    if roots_read >= 3 and silent:
        next_step = "Run a fresh sealed two-English, two-Finnish practice panel with the same frozen protocol."
    elif priority:
        next_step = f"Continue the remaining {priority} leaves under the unsubmitted one-worker long-job proposal."
    else:
        next_step = "Finish the matched FI1 shuffle under a separately frozen allowance."
    tracked = checkpoint("TRACKED_ROW", status="OPENED_DEVELOPMENT", date="2026-11-23", step=1656,
                         cards=29, width=5, known_letters=1027, roots_read=roots_read, roots_total=4,
                         roots=curves | {"FI0": dict(status=fi0["status"], seconds=fi0["seconds"],
                                                   budget_seconds=fi0["cap_seconds"],
                                                   receipt=pin(BASELINE / "FI0_RUN.json"))},
                         shuffles=shuffles, owner_gate_credit=0, next=next_step)
    retention = clean_scratch(kept)
    arms = [read(OUT / "STAGE1.json"), *runs.values(), *extra.values()]
    summary = checkpoint("CLOSEOUT", status="RESEARCH_COMPLETE",
                         workers_reaped=sum(row["reaped"] for row in arms),
                         worker_cpu_seconds=sum(row["cpu_seconds"] for row in arms),
                         peak_worker_rss_bytes=max(row["peak_rss_bytes"] for row in arms),
                         dispatch_seconds=sum(row["dispatch_seconds"] for row in arms))
    report(tracked, checks, curves, diagnostic_row, retention, summary, stage4)
    ledger(tracked, checks, curves, stage4)


if __name__ == "__main__":
    main()
