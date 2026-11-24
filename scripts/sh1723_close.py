"""Record a session and fold its Tier 1 results into the research ledger."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from hl1720_run import git, publish
from sh1723_run import ORDER, OUT, PLANTS, SOLVER, WORK, current_clock, deadline, published

NOTE = ROOT / "notes/SEALEDHIDDEN83B_20261124.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
RESULTS = "../results/sealedhidden83_1723_20261124"
NEXT = "Resume the same sealed 83-card panel in lane 1 and grade it after all six decisions are pushed."


def separate_misses(record):
    from nj1606_common import decode, replay
    from ss1686_moves import prefix_hits

    assert all(f"DECISION_{tag}" in record["commits"] for tag in ORDER)
    intake = read(OUT / "SEALED_INPUTS.json")
    ranks = (read(OUT / "MISS_ORACLE.json") or {}).get("rows", {})
    fields = {}
    for tag, result in record["grades"]["plants"].items():
        if result["qualifies"]:
            continue
        packet = read(ROOT / verify(intake["inputs"][tag]["packet"])["path"])
        planted = read(ROOT / verify(record["answer_commitments"][tag])["path"])
        proposal = read(ROOT / verify(record["cases"][tag]["selected"]["proposal"])["path"])
        row = fields[tag] = {}
        for component, key in (("planted_rows", {"q": proposal["q"], "T": planted["T"]}),
                               ("planted_names", {"q": planted["q"], "T": proposal["T"]})):
            hits = prefix_hits(packet, key)
            text = decode(packet, key)
            outcome = dict(supplied_replay=hits, legal_full_replay=False, correct=None)
            if text is not None and hits == 960:
                replay(packet, key | {"plaintext": text}, "L1249")
                outcome.update(legal_full_replay=True, correct=sum(
                    x == y for a, b in zip(text, planted["plaintext"], strict=True)
                    for x, y in zip(a, b, strict=True)))
            row[component] = outcome
        used = {letter for text in planted["plaintext"] for letter in text[:-1]} - dict(packet["moves"]).keys()
        missing = sorted(x for x in used if planted["T"][x] not in proposal["rankings"][x])
        row.update(wrong_reset_names=sum(a != b for a, b in zip(planted["q"], proposal["q"], strict=True)),
                   wrong_used_rows=sum(planted["T"][x] != proposal["T"][x] for x in used),
                   used_full_rows=len(used), missing_stored_rows=missing,
                   missing_full_menu_ranks={x: ranks[tag]["candidate_ranks"][str(x)]["full_rank"]
                                            for x in missing} if tag in ranks else None)
    write(OUT / "MISS_COMPONENTS.json", dict(cases=fields, after_all_decisions_pushed=True, utc=utc()))


def records(session):
    commits = {}
    for name in ("FREEZE", "SEALED_INPUTS", "SELECTIONS", "READ_COMPATIBILITY", "HARD_MEMORY_CORRECTION",
                 *(f"DECISION_{tag}" for tag in ORDER)):
        path = OUT / f"{name}.json"
        if path.exists():
            commits[name] = published(path)
    metadata = read(OUT / "SEALED_INPUTS.json") or {}
    starts_path = WORK / "start_checkpoints.json"
    starts = read(starts_path) or {}
    grades = read(OUT / "GRADES.json")
    footprint = read(OUT / "HARD_MEMORY_CORRECTION.json")
    selected = (read(OUT / "SELECTIONS.json") or {}).get("cases", {})
    rows = {}
    for tag in ORDER:
        stage = (read(OUT / f"STAGE2_S{session}.json") or {}).get("selected", {})
        pick = selected.get(tag, stage.get(tag))
        trials = list(starts.get(tag, {}).values())
        phases = (read(SOLVER / f"{tag}.phases.json") or {}).values()
        decision = read(OUT / f"DECISION_{tag}.json")
        if tag == "fi-shuffle" and footprint and decision.get("memory_correction_commit") != commits["HARD_MEMORY_CORRECTION"]:
            commits.pop(f"DECISION_{tag}")
            decision = None
        rows[tag] = dict(resolved=sum(item["status"] in {"FINISHED", "CPU_CAP", "MEMORY_CAP"} for item in trials),
                         completed=sum(item["status"] == "FINISHED" for item in trials),
                         proposal_cpu_seconds=round(sum(item["cpu_seconds"] for item in trials), 3),
                         read_cpu_seconds=round(sum(item["timing"]["cpu_seconds"] for item in phases), 3),
                         selected=pick, decision=decision["status"] if decision else None,
                         peak_child_rss_bytes=max([item["peak_rss_bytes"] for item in trials] +
                                                  [item["timing"]["peak_rss_bytes"] for item in phases] + [0]))
    directories = {name: sum(path.stat().st_size for path in folder.rglob("*") if path.is_file())
                   for name, folder in (("solver", SOLVER), ("evaluator", WORK / "evaluator"),
                                        ("assets", WORK / "assets"), ("temp", WORK / "tmp"))}
    return dict(session=session, utc=utc(), started=current_clock(session)["start_utc"],
                awake_seconds=round(awake() - current_clock(session)["start_awake"], 3),
                stage0=read(OUT / "STAGE0.json")["status"], cases=rows, commits=commits, grades=grades,
                remained_sealed=grades is None, answer_commitments=metadata.get("evaluator_commitments", {}),
                pending_reads=[tag for tag in ORDER if f"DECISION_{tag}" not in commits],
                start_checkpoints=pin(starts_path) if starts_path.exists() else None, retained_bytes=directories,
                resume_command=("python -B scripts/sh1723_guarded.py run --session 2" if footprint else
                                "python -B scripts/sh1723_resume.py run --session 2" if "READ_COMPATIBILITY" in commits else
                                "python -B scripts/sh1723_run.py run --session 2"),
                peak_child_rss_bytes=max(row["peak_child_rss_bytes"] for row in rows.values()),
                read_cpu_overshoot_seconds={tag: round(row["read_cpu_seconds"] - 1500, 3) for tag, row in rows.items()
                                            if row["read_cpu_seconds"] > 1500},
                time_limit_awake_seconds=14400, synthetic_only=True)


def note_and_summary(record, readable):
    cases = record["cases"]
    decisions = [tag for tag in ORDER if f"DECISION_{tag}" in record["commits"]]
    selected = [tag for tag in ORDER if cases[tag]["selected"] is not None]
    starts = sum(row["resolved"] for row in cases.values())
    grade = record["grades"]
    if readable:
        lead = f"Readable synthetic practice text appeared in {', '.join(readable)} and replayed all nine messages."
    elif any(row["decision"] == "CERTIFIED" for row in cases.values()):
        lead = "A legal practice key reproduced all nine messages. No readable hidden text was confirmed."
    else:
        lead = "No readable text appeared in this session."
    if grade:
        verdict = f"The panel {'passed' if grade['status'] == 'PASS' else 'did not pass'} with {grade['qualified']}/4 qualifying plants."
    else:
        verdict = f"{len(decisions)}/6 decisions were pushed. The four answers stayed locked, and grading is pending."
    next_step = NEXT if grade is None else (
        "Independently replay and inspect the matched controls and model assumptions before any actual-input handoff."
        if grade["status"] == "PASS" else "Analyze the post-grade row and reset-name oracles on the sealed misses.")
    peaks = record["peak_child_rss_bytes"] / (1 << 30)
    total_storage = sum(record["retained_bytes"].values()) / (1 << 20)
    elapsed = record["awake_seconds"] / 60
    lines = ["# Sealed 83-card practice with hidden letters · Step 1723", "",
             f"**{lead}** {verdict}", "",
             f"The session started at {record['started']} and reached closeout after {elapsed:.1f} awake minutes. "
             "The retained control and the step 1720 English witness each reproduced all nine messages and all 1,027 letters. "
             "The panel used synthetic practice inputs. "
             f"[Precheck]({RESULTS}/STAGE0.json)", "",
             "| Case | Starts resolved | Proposal CPU seconds | Selected start / supplied matches | Reading CPU seconds | Decision |",
             "| --- | ---: | ---: | --- | ---: | --- |"]
    for tag in ORDER:
        item = cases[tag]
        choice = item["selected"]
        best = f"{choice['index']} / {choice['supplied_hits']}/960" if choice else "—"
        decision = item["decision"] or "Pending"
        if f"DECISION_{tag}" in record["commits"]:
            decision = f"[{decision}]({RESULTS}/DECISION_{tag}.json)"
        lines.append(f"| {tag} | {item['resolved']}/16 | {item['proposal_cpu_seconds']:.2f} | {best} | "
                     f"{item['read_cpu_seconds']:.2f} | {decision} |")
    lines += ["", f"Two workers resolved {starts}/96 starts and completed {sum(x['completed'] for x in cases.values())}. "
              f"Peak measured child resident memory was {peaks:.2f} GiB. [Frozen settings]({RESULTS}/FREEZE.json)", ""]
    commits = ", ".join(f"{name.lower().replace('_', ' ')} `{commit[:9]}`" for name, commit in record["commits"].items())
    if commits:
        lines += [f"Pushed receipts include {commits}.", ""]
    if "READ_COMPATIBILITY" in record["commits"]:
        repair = read(OUT / "READ_COMPATIBILITY.json")
        lines += ["The first repair hit a 64-bit mask conversion. A width-only correction expanded all 83 bits "
                  f"into the same position array. The {repair['charged_cpu_seconds']:.2f} CPU seconds spent on the failed attempt "
                  f"counted against the Finnish shuffle. [Correction and controls]({RESULTS}/READ_COMPATIBILITY.json)", ""]
    if "HARD_MEMORY_CORRECTION" in record["commits"]:
        guard = read(OUT / "HARD_MEMORY_CORRECTION.json")
        original_peak = guard["ranked_peak_rss_bytes"] / (1 << 30)
        lines += [f"The first ranked worker reached {original_peak:.2f} GiB of resident memory under the address-space limit. "
                  f"Its {guard['ranked_cpu_seconds_charged']:.2f} CPU seconds counted against the Finnish shuffle. "
                  "The replacement installed fatal 5 GiB and 4.5 GiB task footprint limits through the macOS spawn call "
                  "and checked them in each worker. A 64 MiB control was killed and a 256 MiB control completed. "
                  f"[Memory correction]({RESULTS}/HARD_MEMORY_CORRECTION.json) · "
                  "[Apple's XNU implementation](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/kern_exec.c)", ""]
        if (OUT / "FOOTPRINT_OBSERVATION_S1.json").exists():
            lines += ["The guarded Finnish shuffle showed a 4.57 GiB task-footprint peak at one observation. "
                      f"Resident-memory peaks and task footprints use different accounting. "
                      f"[Footprint observation]({RESULTS}/FOOTPRINT_OBSERVATION_S1.json)", ""]
    if record["read_cpu_overshoot_seconds"]:
        overruns = ", ".join(f"{tag} {seconds:.2f} s" for tag, seconds in record["read_cpu_overshoot_seconds"].items())
        lines += [f"The measured CPU time at timer exit exceeded the 1,500-second allowance by {overruns}.", ""]
    if record["pending_reads"]:
        remaining = ", ".join(f"{tag} (selected start {cases[tag]['selected']['index']})" if cases[tag]["selected"]
                              else f"{tag} (selection pending)" for tag in record["pending_reads"])
        lines += [f"Remaining reads in frozen order are {remaining}. Start checkpoints and proposals are in "
                  "`generated/sealedhidden83_1723/solver/` and `generated/sealedhidden83_1723/start_checkpoints.json`. "
                  f"Resume with `{record['resume_command']}`.", ""]
    if grade:
        counts = ", ".join(f"{tag} {grade['plants'][tag]['grade']['correct']:,}/1,027"
                           if grade['plants'][tag]['grade'] else f"{tag} no certificate" for tag in PLANTS)
        lines += [f"The sealed grades were {counts}. Both shuffle outcomes are recorded in the decision table. "
                  f"[Grades]({RESULTS}/GRADES.json)", ""]
        if (OUT / "MISS_COMPONENTS.json").exists():
            lines += [f"After grading, we substituted the planted rows and reset names separately and checked "
                      f"whether the stored menus covered the planted rows. [Miss audit]({RESULTS}/MISS_COMPONENTS.json)", ""]
    lines += [f"Retained {total_storage:.1f} MiB of local packets, answer files, proposals, checkpoints, decisions, and pinned helpers "
              f"for replay or continuation. [Closeout receipt]({RESULTS}/CLOSEOUT.json)", "", f"NEXT: {next_step}", ""]
    NOTE.write_text("\n".join(lines))
    start_summary = ("All ninety-six attempts to propose a key finished." if starts == 96 else
                     f"The workers recorded {starts} of ninety-six attempts to propose a key.")
    readable_summary = ("The first Finnish practice puzzle yielded readable text and a key that reproduced all nine messages."
                        if readable == ["fi0"] else lead)
    plain = ["The known-key control and the earlier English practice reading reproduced all nine messages exactly.",
             "We sealed four new practice puzzles and two shuffled copies with sixty-seven hidden letters each.",
             start_summary,
             readable_summary,
             "The next session will continue the same test and open the answers only after all six decisions are saved."
             if grade is None else "We opened the saved answers after all six decisions were published and scored the readings."]
    header = f"## Daily summary — November 24, 2026 UTC, step 1723 (session {record['session']})"
    section = "\n".join([header, "", *plain, "", "## Step 1723 · SEALEDHIDDEN83B", "",
                         "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
                         "| 1723-REPLAY | Replay the retained control and the step 1720 English witness with their known keys. | Two round trips passed across nine messages each. |",
                         f"| 1723-SEALED960 | Test whether the frozen 83-card route recovers four practice texts with sixty-seven hidden letters and remains silent on two matched shuffles. | {verdict} {len(selected)}/6 selections and {starts}/96 starts at closeout. |",
                         "", "[Report](SEALEDHIDDEN83B_20261124.md)", "", ""])
    return section, lead, verdict


def update_ledger(section):
    ledger = LEDGER.read_text()
    folded = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        original = path.read_bytes()
        digest = sha256(original).hexdigest()
        marker = f"<!-- FOLDED1723 {path.relative_to(ROOT)} {digest} -->"
        if marker not in ledger:
            ledger += f"\n\n{marker}\n{original.decode().rstrip()}\n"
        path.unlink()
        folded.append(path)
    if ledger.startswith(section.splitlines()[0] + "\n"):
        _, separator, rest = ledger.partition("[Report](SEALEDHIDDEN83B_20261124.md)\n\n")
        assert separator
        ledger = rest
    LEDGER.write_text(section + ledger)
    return folded


def update_map(lead, verdict):
    data = json.loads(MAP.read_text())
    node = next(node for node in data["nodes"] if node["id"] == "fg1412-sealed-seven-sixteenths")
    relative = str(NOTE.relative_to(ROOT))
    text = f"Step 1723 SEALEDHIDDEN83B. {lead} {verdict}"
    marker = " Step 1723 SEALEDHIDDEN83B. "
    node["observed"] = node["observed"].split(marker, 1)[0] + " " + text
    for label, path in (("Step 1721 sealed 83-card hidden-letter admission check", "notes/SEALEDHIDDEN83_20261124.md"),
                        ("Step 1723 sealed 83-card hidden-letter panel", relative)):
        if not any(entry["path"] == path for entry in node["evidence"]):
            node["evidence"].append(dict(label=label, path=path))
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", type=int, choices=(1, 2), default=1)
    parser.add_argument("--readable", nargs="*", choices=ORDER, default=[])
    args = parser.parse_args()
    environment(WORK / "tmp")
    assert awake() < deadline(args.session), "Session deadline elapsed"
    git("pull", "--ff-only", "origin", "main")
    record = records(args.session)
    record["readable_cases"] = args.readable
    assert all(record["cases"][tag]["decision"] == "CERTIFIED" for tag in args.readable)
    if record["grades"] and awake() + 300 < deadline(args.session):
        separate_misses(record)
    write(OUT / "CLOSEOUT.json", record)
    section, lead, verdict = note_and_summary(record, args.readable)
    folded = update_ledger(section)
    update_map(lead, verdict)
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], cwd=ROOT, check=True)
    subprocess.run(["node", "tests/test_research_map.cjs"], cwd=ROOT, check=True)
    receipts = [path for path in OUT.glob("*.json") if not path.name.startswith("DECISION_")]
    publish("Record the sealed 83-card hidden-letter panel checkpoint",
            [NOTE, LEDGER, MAP, ROOT / "research-map.html", *folded, *receipts,
             ROOT / "scripts/sh1723_close.py"])


if __name__ == "__main__":
    main()
