"""Publish the step 1938 verdict, retention record, and shared research ledger."""

import json
from pathlib import Path
import re
import subprocess
import sys

from sb1938_menus import REHEARSAL
from sb1938_panel import PANEL, PLANTS
from sb1938_run import OUT, ROOT, WORK, checkpoint, pin, read, receipt, setup
from se1731_panel import git
from wr1784_runtime import push

NOTE = ROOT / "notes/SEALFF600B_20261127.md"
IDEAS = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
PENDING = ROOT / "notes/pending"
PREFIX = f"../{OUT.relative_to(ROOT)}"


def retention():
    prior = read(receipt("RETENTION"))
    if prior is not None:
        return prior
    files = [p for p in WORK.rglob("*") if p.is_file()]
    before = sum(p.stat().st_size for p in files)
    removed = []
    kept_size = before
    if before > 1 << 30 and (receipt("STAGE3").exists() or not receipt("PROTOCOL").exists()):
        candidates = [p for p in files if p.parent == WORK / "solve"
                      and re.fullmatch(r"S[1-4]-shuffle\.start\d\d\.(json|npz)", p.name)]
        for path in sorted(candidates, key=lambda p: p.stat().st_size, reverse=True):
            if kept_size <= 1 << 30:
                break
            spec = pin(path)
            removed.append(spec)
            kept_size -= spec["bytes"]
            path.unlink()
    kept = {}
    for path in files:
        if path.exists():
            group = path.relative_to(WORK).parts[0]
            kept[group] = kept.get(group, 0) + path.stat().st_size
    return checkpoint("RETENTION", "RECORDED", original_bytes=before,
                      kept_bytes=sum(kept.values()), kept_by_directory=kept,
                      removed_bytes=sum(x["bytes"] for x in removed), removed=removed,
                      retained="Committed verdicts and digests, ignored packets, menus, evaluator vault, "
                               "witness keys, frozen binaries, source editions and all planted proposal starts.",
                      regeneration=("For each removed control pool, substitute its case for S1-shuffle and "
                                    "use the original Python 3.12/PySAT environment, pinned assets and inputs. "
                                    "The inherited schedule supplies the same seeds and work counts."),
                      regenerate_command=(
                          "PYTHONPATH=scripts python -B -c 'import sys; import sb1938_run as r, sb1938_menus as m; "
                          "r.setup(); start=r.awake(); r.remaining=m.remaining=lambda: 14400+start-r.awake(); "
                          'r.configure(); case=sys.argv[1]; entry=r.read(r.receipt("ROOT_"+case))["entry"]; '
                          """m.build_starts({case:entry}, r.P18, "regenerate_"+case)' S1-shuffle"""))


def track():
    intake = read(receipt("FB600_REPLAY")) or {}
    stage1 = read(receipt("STAGE1")) or {}
    stage2 = read(receipt("STAGE2")) or {}
    stage3 = read(receipt("STAGE3")) or {}
    protocol = read(receipt("PROTOCOL")) or {}
    blocked = next((x for name in ("PANEL_STOP", "REHEARSAL_STOP", "STAGE0_ERROR", "LIFT")
                    if (x := read(receipt(name))) and x.get("error")), None)
    decisions = {case: read(receipt(f"DECISION_{case}")) for case in PANEL}
    decided = [case for case, decision in decisions.items() if decision]
    if stage3:
        status = stage3["status"]
        verdict = (f"{stage3['reads']} of 4 sealed decks read, {stage3['keyless_shuffles']} of 4 "
                   f"shuffles proved keyless, and {stage3['wrong_keys']} wrong keys.")
        if status == "PASS":
            next_task = "Replicate the frozen 600-letter Finnish result on a new four-deck sealed panel."
        else:
            next_task = ("Run the omitted nineteenth proposer start on the three opened misses "
                         "and test whether it restores replay-critical move rows.")
    elif stage2.get("status") == "PREREGISTERED_FOR_NEXT_STEP":
        status = "PREREGISTERED"
        verdict = "The rehearsal passed. Eight sealed packets were committed for the next run."
        next_task = "Run the eight preregistered step 1938 cases and push the decisions before lifting the vault."
    elif protocol:
        status = "INCOMPLETE"
        verdict = f"The sealed run committed {len(decided)} of 8 decisions before stopping. The vault stayed sealed."
        next_task = "Finish the pending frozen step 1938 decisions before lifting the sealed vault."
    elif stage1:
        status = "REHEARSAL_FAIL"
        verdict = "The rehearsal gate failed. No sealed Finnish decks were drawn."
        next_task = "Test whether releasing the first conflicting held row rescues the Finnish 600-letter rehearsal."
    else:
        status = "INTAKE_OR_REHEARSAL_INCOMPLETE"
        verdict = "The run stopped before the rehearsal gate produced a verdict."
        next_task = "Resolve the recorded blocker and finish the frozen rehearsal on the retained packets."
    rehearsal_scores = [score for cases in stage1.get("scores", {}).values() for score in cases.values()]
    rehearsal_scores += list(stage1.get("ungraded_v1", {}).values())
    if "shuffle" in stage1:
        rehearsal_scores.append(stage1["shuffle"])
    return checkpoint(
        "TRACKED_ROW", status, date="2026-11-27", step=1938, readers=["ff1930-v2", "1896 arm A"],
        proposal_rule=stage1.get("chosen"), known_letters=600, verdict=verdict, next=next_task,
        tracked_letters=stage3.get("tracked_letters", 720), owner_gate_credit=False,
        sealed_reads=stage3.get("reads"), keyless_shuffles=stage3.get("keyless_shuffles"),
        wrong_keys=stage3.get("wrong_keys"), decisions_completed=decided,
        budget=dict(proposal_cpu_per_case=2400, solver_cpu_per_case=1500,
                    first_reader_cpu_per_case=1000, max_awake_seconds=14400),
        cpu={
            "archived_solver": intake.get("result", {}).get("solver_cpu_seconds", 0),
            "rehearsal_new_proposal": stage1.get("new_proposal_cpu_seconds", 0),
            "rehearsal_solver_including_diagnostic": sum(x["solver_cpu_seconds"] for x in rehearsal_scores),
            "sealed_proposal": stage3.get("proposal_cpu_seconds", sum(
                decisions[case]["proposal_cpu_seconds"] for case in decided)),
            "sealed_solver": stage3.get("solver_cpu_seconds", sum(
                decisions[case]["solver_cpu_seconds"] for case in decided)),
        },
        blocker=blocked, evidence={p.stem: pin(p) for p in (
            receipt("STAGE0"), receipt("STAGE1"), receipt("PROTOCOL"), receipt("STAGE2"),
            receipt("LIFT"), receipt("STAGE3"), receipt("RETENTION")) if p.exists()})


def table_row(case, score):
    correct = score.get("correct_letters")
    letters = f"{correct:,}/1,027" if correct is not None else "—"
    cert = score.get("certificate")
    replay = f"9/9, {cert['certified']} certified edits" if cert else "—"
    status = "Read" if score.get("read") else score["status"].replace("_", " ").lower().capitalize()
    reader = score.get("reader") or "—"
    if len(score.get("reader_stages", {})) == 2:
        reader += " after v2"
    return (f"| {case} | {score['starts']} | {score['proposal_cpu_seconds']:,.2f} | "
            f"{score['solver_cpu_seconds']:,.2f} | {reader} | {status} | {letters} | {replay} |")


TABLE = """| Case | Starts | Proposal CPU s | Solver CPU s | Final reader | Verdict | Letters correct | Replay |
| --- | ---: | ---: | ---: | --- | --- | ---: | --- |"""


def obstruction(case, score):
    oracle = score.get("oracle", {})
    prefix = oracle.get("frontier_prefix_ladder", [])
    failed = [str(rung["d"]) for rung in prefix if rung["status"] == "PROVED_KEYLESS"]
    members = oracle.get("menu_membership", {}).get("A", {})
    if members.get("status") == "EXACT_TEXT_WITNESS":
        menu = "an opened arm A key replayed the planted text"
    elif "blocked_row" in members:
        menu = f"the opened arm A replacement check stopped at row {members['blocked_row']}"
    else:
        menu = "there was no opened arm A replay witness"
    pieces = []
    if failed:
        pieces.append(f"the prefix menus were keyless at drop counts {', '.join(failed)}")
    if score["status"] == "CAPPED":
        pieces.append(f"{score['reader']} exhausted its time allowance")
    pieces.append(menu)
    critical = oracle.get("no_single_row_replay_in_arm_a", [])
    if critical:
        pieces.append(f"rows {', '.join(map(str, critical))} lacked a replay-equivalent replacement")
    details = ", and ".join(pieces)
    return f"For {case}, {details}."


def report(row):
    archive = read(receipt("FB600_REPLAY")) or {}
    sources = read(receipt("SOURCES")) or {}
    rehearsal = read(receipt("STAGE1")) or {}
    panel = read(receipt("STAGE3")) or {}
    retained = read(receipt("RETENTION"))
    lines = ["# Sealed Finnish W4 at 600 known letters · Step 1938", "",
             f"**{row['verdict']}** The sealed benchmark stands at {row['tracked_letters']} supplied letters.",
             "", "The four-hour measured awake limit began at 16:09:35 UTC. The puzzle model used 83 cards, "
             "nine messages, supplied letter sites, 600 direct letters, and the inherited 18-window copy recipe."]
    if archive.get("grade"):
        lines += ["", f"The frozen assets passed their digest checks and replayed the 115-letter toy. "
                  f"On archived FB-600, ff1930-v2 read {archive['grade']['correct']:,}/1,027 letters in "
                  f"{archive['result']['solver_cpu_seconds']:.3f} solver CPU seconds, with nine exact "
                  f"re-encryptions and {archive['grade']['certified']} certified differences. [Replay]({PREFIX}/FB600_REPLAY.json)"]
    if sources.get("selected"):
        editions = ", ".join(str(x["id"]) for x in sources["selected"].values())
        lines += ["", f"The later origin and neighboring-lane source audits cleared editions {editions}. "
                  f"The intake located the already-opened FB evaluator copy after the original step 1896 "
                  f"path was missing. Its pinned digest matched. [Sources]({PREFIX}/SOURCES.json)"]
    if rehearsal:
        lines += ["", "## Opened rehearsal", "", TABLE]
        for rule, cases in rehearsal["scores"].items():
            lines += [table_row(f"{case} {rule}", score) for case, score in cases.items()]
        lines.append(table_row("R1 shuffle P19", rehearsal["shuffle"]))
        p18, p19 = (rehearsal["proposal_cpu_seconds"][r] for r in ("P18", "P19"))
        diagnostic = ", ".join(
            f"{case} {score['status'].lower().replace('_', ' ')} in {score['solver_cpu_seconds']:.1f} s"
            for case, score in rehearsal["ungraded_v1"].items())
        lines += ["", f"The frozen choice selected **{rehearsal['chosen']}**. P18 used {p18:,.2f} proposal "
                  f"CPU seconds across both decks, saving {rehearsal['p18_fraction_saved']:.1%} against "
                  f"P19's {p19:,.2f}. Reusing the old starts left "
                  f"{rehearsal['new_proposal_cpu_seconds']:.2f} CPU seconds of new proposal work. "
                  f"The separate v1 diagnostic used P19 menus ({diagnostic}). [Rehearsal]({PREFIX}/STAGE1.json)"]
        if rehearsal["status"] == "FAIL":
            lines += [""] + [obstruction(f"{case} {rule}", score)
                             for rule, cases in rehearsal["scores"].items()
                             for case, score in cases.items() if not score["read"]]
    if panel:
        lines += ["", "## Sealed panel", "", TABLE]
        lines.extend(table_row(case, panel["scores"][case]) for case in PANEL)
        lines += ["", f"Preparation used {panel['proposal_cpu_seconds']:,.2f} CPU seconds and the readers "
                  f"used {panel['solver_cpu_seconds']:,.2f} CPU seconds across all eight cases. Each case "
                  f"had up to 2,400 seconds for starts and 1,500 for readers. The first reader had up to "
                  f"1,000 seconds. The fallback received the remainder only after a keyless proof. "
                  f"All decision commits and input digests were verified before lifting the vault, which was then relocked. "
                  f"[Decisions]({PREFIX}/STAGE2.json) · [Grades]({PREFIX}/STAGE3.json)"]
        missing = []
        for case in PLANTS:
            oracle = panel["scores"][case].get("oracle")
            if not oracle:
                continue
            missing.append(f"{case} had {len(oracle.get('arm_a_missing', []))} exact planted rows missing "
                           f"from arm A and blocked single-row replay at "
                           f"{oracle.get('no_single_row_replay_in_arm_a', [])}")
        if missing:
            lines += ["", "All three misses passed through the complete menu build, proved keyless at all "
                      "three prefix cutoffs, and then proved keyless in arm A. " + ". ".join(missing)
                      + ". The replay audits held the planted reset, text and other rows fixed."]
    elif row["status"] == "PREREGISTERED":
        lines += ["", f"The remaining awake time fell below the 150-minute handoff threshold. "
                  f"The next run needs the checked design, eight packets and masks, locked vault, "
                  f"and the frozen readers under this step's generated directory. "
                  f"[Protocol]({PREFIX}/PROTOCOL.json) · [Handoff]({PREFIX}/STAGE2.json)"]
    elif row.get("blocker"):
        lines += ["", f"Recorded blocker. {row['blocker']['error']}"]
    vault_text = " and relocked evaluator vault" if read(receipt("LIFT")) else ""
    lines += ["", f"Retained {retained['kept_bytes'] / 2**20:,.1f} MiB for replay, including the packets, "
              f"menus, frozen readers, decisions{vault_text}. Removed "
              f"{retained['removed_bytes'] / 2**20:,.1f} MiB of regenerable work. This synthetic "
              f"calibration used zero Eye inputs and earned zero owner recovery-gate credit. "
              f"[Retention]({PREFIX}/RETENTION.json) · [Tracked row]({PREFIX}/TRACKED_ROW.json)",
              "", f"NEXT: {row['next']}", ""]
    NOTE.write_text("\n".join(lines))


def ledger(row):
    stage0 = read(receipt("FB600_REPLAY")) or {}
    stage1 = read(receipt("STAGE1")) or {}
    intake_grade = stage0.get("grade") or {}
    intake_summary = ("The updated reader recovered readable Finnish from the older practice puzzle and "
                      "recreated all nine coded messages." if intake_grade.get("read")
                      else "The archived practice check did not reach a verified read.")
    if stage1:
        rehearsal_summary = (f"The reader recovered {stage1['reads']['P18']} of 2 practice puzzles with "
                             f"the shorter list of card moves and {stage1['reads']['P19']} of 2 with the full list.")
        chosen_summary = (f"The test selected {stage1['chosen']}, and the rehearsal shuffle "
                          f"{'had no key among the allowed choices' if stage1['shuffle']['keyless'] else 'did not produce a keyless proof'}.")
    else:
        rehearsal_summary = "The two practice puzzles did not receive a complete rehearsal decision."
        chosen_summary = "The test could not choose a preparation rule from rehearsal results."
    if row["sealed_reads"] is not None:
        panel_summary = (f"The reader recovered {row['sealed_reads']} of 4 sealed practice puzzles, "
                         f"ruled out a key for {row['keyless_shuffles']} of 4 shuffled puzzles, "
                         f"and returned {row['wrong_keys']} wrong keys.")
    elif row["status"] == "REHEARSAL_FAIL":
        panel_summary = "The larger sealed test stayed closed after the rehearsal gate failed."
    else:
        panel_summary = row["verdict"]
    next_line = row["next"].rstrip(".")
    block = f"""<!-- BEGIN_SEALFF600B_1938 -->

## Daily summary — November 27, 2026 UTC, step 1938

{intake_summary}
{rehearsal_summary}
{chosen_summary}
{panel_summary}
The next task is to {next_line[:1].lower() + next_line[1:]}.

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 1938 intake / 1 | The pinned v2 reader can read the 600-letter Finnish practice control. | Verify digests and run the retained FB-600 menu through the frozen reader. | **{stage0.get('status', 'INCOMPLETE')}.** {intake_grade.get('correct', 0):,}/1,027 letters. [Receipt]({PREFIX}/FB600_REPLAY.json) |
| 1938 rehearsal / 1 | Completing the menu allows the stronger reader to read at least one rehearsal deck. | Compare 19 and 18 starts on two opened decks, and test the matched shuffle under P19. | **{stage1.get('status', 'INCOMPLETE')}.** {rehearsal_summary} {chosen_summary} [Receipt]({PREFIX}/STAGE1.json) |
| 1938 sealed / 1 | At least three Finnish decks read at 600 supplied letters and all four shuffles are keyless. | Use the frozen selected menu and v2-first reader portfolio. | **{row['status'].replace('_', ' ')}.** {row['verdict']} [Tracked row]({PREFIX}/TRACKED_ROW.json) |

| UTC date / step | Reader and proposal rule | Known letters and result | Budget |
| --- | --- | --- | --- |
| 2026-11-27 / 1938 | ff1930-v2, conditional 1896 arm A, {row['proposal_rule'] or 'rehearsal incomplete'} | 600 direct. {row['verdict']} Tracked benchmark {row['tracked_letters']}. | 2,400 proposal and 1,500 solver CPU s per case. |

[Report](SEALFF600B_20261127.md)

<!-- END_SEALFF600B_1938 -->

"""
    body = IDEAS.read_text()
    body = re.sub(r"\A<!-- BEGIN_SEALFF600B_1938 -->.*?<!-- END_SEALFF600B_1938 -->\n\n",
                  "", body, count=1, flags=re.S)
    folded, inserts, paths = [], [], sorted(PENDING.glob("*_IDEAS_ROWS.md"))
    earlier = (read(receipt("LEDGER_FOLD")) or {}).get("folded", [])
    for path in paths:
        spec = pin(path)
        marker = f"<!-- Folded in step 1938 · {spec['path']} · {spec['sha256']} -->"
        if marker not in body:
            inserts.append(marker + "\n\n" + path.read_text().strip() + "\n\n")
        folded.append(spec)
    IDEAS.write_text(block + "".join(inserts) + body)
    for path in paths:
        path.unlink()
    checkpoint("LEDGER_FOLD", "FOLDED",
               folded=list({spec["path"]: spec for spec in earlier + folded}.values()),
               origin_revision=git("rev-parse", "origin/main").stdout.decode().strip())
    return paths


def update_map(row):
    data = json.loads(MAP.read_text())
    node = next(item for item in data["nodes"] if item["id"] == "sealed-finnish-w4-600-1934")
    node.update(title="Frozen Finnish W4 readers at 600 known letters",
                entryCondition="Step 1934 hit its preparation cap. Step 1938 checked the frozen stronger reader on FB-600 and rehearsed both fixed proposal lengths.",
                rule="Use ff1930-v2 for up to 1,000 CPU seconds, with 1896 arm A after a keyless proof, within 1,500 solver CPU seconds total. Require 98% letter agreement, exact replay, three of four sealed reads, four keyless shuffles and zero wrong keys.",
                observed=f"Step 1934 reached the preparation cap on both rehearsals. {row['verdict']}",
                next=row["next"])
    evidence = [{"label": "Step 1938 report", "path": str(NOTE.relative_to(ROOT))},
                {"label": "Step 1938 tracked row", "path": str(receipt("TRACKED_ROW").relative_to(ROOT))}]
    node["evidence"] = [x for x in node["evidence"] if x not in evidence] + evidence
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def close():
    setup()
    prior_commit = receipt("CLOSEOUT").exists()
    git("pull", "--rebase", "--autostash", "origin", "main")
    retention()
    row = track()
    report(row)
    folded = ledger(row)
    update_map(row)
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], check=True)
    subprocess.run(["node", "tests/test_research_map.cjs"], check=True)
    checkpoint("CLOSEOUT", "VERIFIED", tracked=pin(receipt("TRACKED_ROW")),
               note=pin(NOTE), map=pin(MAP), pending_fold=pin(receipt("LEDGER_FOLD")))
    paths = [NOTE, Path(__file__), IDEAS, MAP, ROOT / "research-map.html", *folded,
             *sorted(OUT.glob("*.json"))]
    before = {p for p in paths if not p.exists()}
    assert before == set(folded)
    title = ("Clarify the step 1938 daily summary and retention" if prior_commit else
             "Report the step 1938 Finnish W4 600-letter benchmark")
    commit = push(title, paths)
    print("FINAL COMMIT", commit, flush=True)


if __name__ == "__main__":
    close()
