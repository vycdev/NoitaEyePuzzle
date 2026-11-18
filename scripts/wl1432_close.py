"""Publish the compact WORDLAZY results and fold the shared ledger."""
import fcntl
import json
import posixpath
import re
import shutil
import subprocess
import sys

from wl1432_run import (CASES, NULL, OUT, ROOT, WORK, WATCH, before, checkpoint,
                        initialize, load, pin)

DATE = "2026-11-18"
TAG = "WORDLAZY_1432"
REPORT = ROOT / "notes/WORDLAZY_20261118.md"
RECEIPTS = "../results/wordlazy_1432_20261118/"
HEADER = ("|Date / step|Solver and settings|Known|Development result|Budget|\n"
          "|---|---|---|---|---|")
PANEL = (*CASES, NULL, "letters_fi0")


def current(label):
    path = OUT / f"{label}.json"
    return load(path) if path.exists() else {}


def show(value, fmt=","):
    return "—" if value is None else format(value, fmt)


def selected(row, rule):
    choice = row.get("selections", {}).get(rule)
    if choice is None:
        return "—"
    return "Returned" if choice["correct"] is None else show(choice["correct"])


def grade_row(name, row):
    if not row:
        return f"|{name}|Unrun|—|—|—|—|—|—|—|—|"
    status = "Spill cap" if row.get("spill_capped") else row["status"].capitalize()
    return (f"|{name}|{status}|{show(row.get('expanded'))}|"
            f"{show(row.get('word_stats', {}).get('deepest_hidden'))}|{show(row.get('certificates'))}|"
            f"{show(row.get('first_in_budget'), '.2f')}|{show(row.get('best_correct'))}|"
            f"{selected(row, 'C1')}|{selected(row, 'R2')}|{selected(row, 'guarded_R0')}|")


def child_receipts():
    archive = WORK / "receipts"
    archive.mkdir(exist_ok=True)
    for kind in ("CHILD", "LAUNCH"):
        for path in sorted(OUT.glob(f"{kind}_*.json")):
            path.replace(archive / path.name)
    entries = []
    for directory in (archive, WORK / "preflight", WORK / "preflight_watchdog",
                      WORK / "preflight_high_known"):
        for start in sorted(directory.glob("LAUNCH_*.json")):
            tag = start.stem.removeprefix("LAUNCH_")
            reap = directory / f"CHILD_{tag}.json"
            launch = load(start)
            ending = load(reap) if reap.is_file() else None
            if ending:
                assert ending["launch_free_bytes"] == launch["free_bytes"]
            entries.append(dict(tag=tag, phase=directory.name, launch=launch, reap=ending))
    return checkpoint("CHILDREN", entries=entries, launched=len(entries),
                      reaped=sum(row["reap"] is not None for row in entries),
                      max_rss=max((row["reap"]["peak_rss_bytes"] for row in entries if row["reap"]), default=0),
                      minimum_free=min((row["launch"]["free_bytes"] for row in entries), default=None))


def summary_lines(stage0, stage2, stage3):
    if not stage3.get("passing"):
        issue = next((current(f"BLOCKED_{stage}")["reason"] for stage in ("STAGE0", "FREEZE", "STAGE3")
                      if current(f"BLOCKED_{stage}")), "Stage 3 did not produce a graded panel.")
        return (f"The three-eighths practice panel remained incomplete. {issue}",
                "Three-eighths panel incomplete.",
                "Resolve the recorded blocker and rerun the frozen three-eighths practice panel.")
    passed = stage3["passing"]["C1"]
    clean = stage3["null_clean"]
    null = {True: "the shuffle stayed clean", False: "the shuffle crossed the readability rule",
            None: "the shuffle could not be graded"}[clean]
    trace = stage2.get("ranks", {})
    word_under = sum(row["complete"] and row["word_bits"] < row["old_letter_bits"] for row in trace.values())
    if stage3["fresh_gate_handoff"]:
        next_task = "Seal a fresh three-eighths L1249 gate and matched shuffles in lane 3 using the frozen lazy engine and C1."
    elif word_under >= 3:
        next_task = ("Test a fair queue that reserves expansions for shallow word branches on the same four "
                     "three-eighths practice sets and matched shuffle.")
    else:
        next_task = ("Use exact propagation to choose which of the nine tails to continue, and compare the "
                     "planted-path rank cost against the fixed message order.")
    sentence = f"C1 cleared {passed} of four three-eighths-known practice sets, and {null}."
    return sentence, f"C1 {passed}/4 at ≥98%. {null.capitalize()}.", next_task


def write_report(stage0, stage2, stage3, summary, tracked, next_task, children):
    timed = [*stage2.get("grades", {}).values(), *stage3.get("grades", {}).values()]
    if any(grade.get("readable") for grade in timed):
        lead = "Readable synthetic text appeared in the timed search."
    elif stage0:
        lead = "Readable synthetic text appeared in the exactness controls. The benchmark searches produced no readable text."
    else:
        lead = "The required exactness checks were incomplete."
    text = ["# WORDLAZY · step 1432", "", f"**{lead}** {summary}", ""]
    if stage0:
        speed = stage0["speed"]
        first = current("CONTROL_FIRST")
        toy = current("CONTROL_TOY")
        text += [
            f"In paired 120 s runs on five-eighths-known EN_a, lazy search expanded "
            f"{speed['lazy']['expanded']:,} states ({speed['lazy']['per_second']:.2f}/s) versus "
            f"{speed['eager']['expanded']:,} ({speed['eager']['per_second']:.2f}/s) for the rebuilt "
            f"1431 eager search, a {speed['ratio']:.2f}× rate. The frozen word and letter probabilities "
            "stay the same. The queue scores one pending child per parent and runs exact propagation on pop. "
            "Forced progress enters the score after propagation. "
            f"[Speed receipt]({RECEIPTS}STAGE0.json)", "",
            f"The seven-card solution set matched brute force at {toy['keys']} key and {toy['texts']} text "
            f"across {toy['brute_force_candidates']:,} candidates, and the wrong row was UNSAT. The supplied "
            "keys recovered all 1,027 characters and replayed all nine messages in each of four sets. The "
            "lazy streams reproduced all four planted paths. On the small unknown-key control with "
            f"{first['known']:,} of {first['total']:,} characters supplied on {first['deck']} cards, lazy and eager "
            f"returned the same first text ({first['correct']:,}/{first['total']:,}) and "
            f"{'the same key' if first['same_key'] else 'different legal keys'}. "
            f"[Exactness receipts]({RECEIPTS}STAGE0.json)", ""]
    preliminary = current("PREFLIGHT")
    if preliminary:
        text += ["The initial 7/8 EN_a agreement probe produced zero certificates in 240 s per engine."]
    full_limit = current("HIGH_KNOWN_LIMIT")
    if full_limit:
        completed = sum(row["status"] == "FIRST" for row in full_limit["grades"].values())
        text += [f"The 31/32 EN_a probe produced a certificate in {completed} of two engines within 240 s each."]
    if preliminary or full_limit:
        text.append("")
    if stage2.get("ranks"):
        text += ["|Practice set|Lexicon coverage|1430 letter bits|Lazy word-path bits|",
                 "|---|---:|---:|---:|"]
        for case in CASES:
            row = stage2["ranks"][case]
            lex = row["coverage"]
            text.append(f"|{case}|{lex['covered']}/{lex['tokens']} ({lex['fraction']:.1%})|"
                        f"{row['old_letter_bits']:.2f}|{show(row['word_bits'], '.2f')}|")
        text += ["", "Word cost is the sum of log₂ ranks of surviving planted children, scored with the "
                 "1431 trie oracle. These answer-guided ranks follow the planted words where possible. "
                 "Coverage counts hidden tokens, including fragments at message ends. "
                 f"[Ranking receipt]({RECEIPTS}STAGE2.json)", ""]
        if current("RANK_SUPPLEMENT"):
            text += ["The initial rank probes reached their time caps. A diagnostic after the frozen panel "
                     "counted only edges ahead of the planted choice and reproduced every overlapping rank. "
                     f"[Rank completion]({RECEIPTS}RANK_SUPPLEMENT.json)", ""]
    text.extend(["|Run|Status|Expanded|Deepest hidden|Certs|First (s)|Best|C1|R2|Guarded R0|",
                 "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    pilot = stage2.get("grades", current("PILOT").get("grades", {}))
    text.append(grade_row("5/8 EN_a words", pilot.get("pilot_words")))
    text.append(grade_row("5/8 EN_a letters", pilot.get("pilot_letters")))
    for name in PANEL:
        text.append(grade_row(name, stage3.get("grades", {}).get(name)))
    text += ["", "Accuracy is out of 1,027 for distinct, in-budget certified texts. A dash indicates "
             "no certificate or selector return. The pilots had 1,200 s each. The four plants had "
             "1,800 s each, the shuffle 1,200 s and the Finnish letter control 900 s. "
             f"[Freeze]({RECEIPTS}FREEZE.json) · [Panel receipt]({RECEIPTS}STAGE3.json)", "",
             HEADER, tracked, ""]
    start = current("START")
    missing = children["launched"] - children["reaped"]
    reap_note = (f"The first watchdog left {missing} preflight calls without controller reap receipts. "
                 "The final reruns of both reachability checks were reaped. " if missing else "")
    text += [
        f"Started {start['start_utc']} with {start['initial_free_bytes']/2**30:.1f} GiB free. "
        f"Recorded {children['reaped']} reaps for {children['launched']} timed launches. "
        f"{reap_note}The launch floor was "
        "6 GiB, the memory watchdog 4 GiB and the spill limit 15 GiB per child. The practice result "
        "earns zero owner-gate credit. "
        f"[Child receipts]({RECEIPTS}CHILDREN.json)", "", f"NEXT: {next_task}"]
    REPORT.write_text("\n".join(text)+"\n")


def fold(stage0, stage2, stage3, summary, tracked, next_task):
    ledger_path, readme_path, map_path = (ROOT / path for path in
                                         ("notes/IDEAS.md", "README.md", "data/research-map.json"))
    ledger, readme, mapping = ledger_path.read_text(), readme_path.read_text(), load(map_path)
    node = next(item for item in mapping["nodes"] if item["id"] == "tc-k0-unpowered-1234")
    begin, end = f"<!-- BEGIN_{TAG} -->", f"<!-- END_{TAG} -->"
    speed = stage0.get("speed", {}).get("ratio")
    exact = ("PASS. Seven-card sets match, wrong row UNSAT, 4/4 exact replays and paths, same first certificate."
             if stage0 else "Incomplete. See the recorded blocker.")
    speed_row = f"{speed:.2f}× expanded states per second in the paired 120 s comparison." if speed else "Unmeasured."
    pilot = stage2.get("grades", current("PILOT").get("grades", {}))
    pilot_row = (f"{pilot['pilot_words']['certificates']} word and {pilot['pilot_letters']['certificates']} "
                 "letter certificates in 1,200 s per arm." if pilot else "Unrun.")
    panel_result = ("SIGNAL" if stage3.get("fresh_gate_handoff") else "NOTHING") if stage3 else "UNCLEAR"
    daily_speed = ("The new search handled more states per second." if speed and speed > 1 else
                   "We measured how quickly the new search handled guesses." if speed else
                   "The speed comparison remained incomplete.")
    daily_exact = ("The practice messages all replayed with their original card setups."
                   if stage0 else "The exact checks remained incomplete.")
    if begin not in ledger:
        ledger = f"""## Daily summary — November 18, 2026, step 1432

We changed when the practice solver checks each word guess.
{daily_exact}
{daily_speed}
{summary}
Next we will {next_task[0].lower() + next_task[1:]}

{begin}
## Step 1432 · WORDLAZY

|Tier 1 ID|Hypothesis and test|Result|
|---|---|---|
|1432-EXACT|Defer word propagation and compare legal solutions and replay with the reference.|{exact}|
|1432-SPEED|Expand more states in the same 120 s on EN_a with five-eighths known.|{speed_row}|
|1432-PILOT|Compare word and letter branches at five-eighths and measure surviving planted ranks.|{pilot_row}|
|1432-PANEL|Return three of four practice texts at 98% with exact replay and a clean shuffle.|{panel_result}. {summary}|

{HEADER}
{tracked}

[Report]({REPORT.name}) · [Receipts]({RECEIPTS})
{end}

""" + ledger
    if begin not in readme:
        title = "# Noita Eye Messages\n\n"
        brief = f"{begin}\n**Lazy word search, step 1432.** {summary} [Report](notes/{REPORT.name})\n{end}\n\n"
        assert readme.count(title) == 1
        readme = readme.replace(title, title+brief, 1)
        header = ("|Date / step|Solver / version|Known|Development result|Budget per plant|\n"
                  "|---|---|---|---|---|\n")
        assert readme.count(header) == 1
        readme = readme.replace(header, header+tracked+"\n", 1)

    evidence = dict(label="Step 1432 L1249 lazy word search", path=f"notes/{REPORT.name}")
    if evidence not in node["evidence"]:
        node["evidence"].append(evidence)
        node["observed"] += f" Step 1432 WORDLAZY. {summary}"
        mapping["history"].insert(0, dict(date=DATE, summary=f"Step 1432 WORDLAZY. {summary}"))

    def move_link(match):
        target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
        return "](" + posixpath.relpath(target, "notes") + ")"

    archive = WORK / "pending"
    archive.mkdir(exist_ok=True)
    folded, skipped = [], []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        match = re.fullmatch(r"step(\d+)_IDEAS_ROWS\.md", path.name)
        step = match[1] if match else path.stem
        if step in ("1426", "1429"):
            marker = ROOT.parents[1] / "eyeloop/last" / f"iter{step}_last.md"
            if not marker.is_file() or marker.stat().st_size == 0:
                skipped.append(dict(path=str(path.relative_to(ROOT)), reason=f"step {step} still running"))
                continue
        spec = pin(path)
        body = re.sub(r"\]\((\.\./[^)]+)\)", move_link, path.read_text().strip())
        stamp = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        if stamp not in ledger:
            ledger += f"\n\n{stamp}\n{body}\n"
        lead = next((line for line in body.splitlines() if line and not line.startswith(("#", "|", "<", "["))),
                    f"Step {step} results are in the shared ledger.")
        lead = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", lead).strip("*")
        reports = re.findall(r"\]\(([^/:()]+\.md)(?:#[^)]*)?\)", body)
        report = next((name for name in reports if name != "IDEAS.md" and (ROOT / "notes" / name).is_file()),
                      "IDEAS.md")
        target = f"notes/{report}"
        readme_stamp = f"<!-- FOLDED_{TAG}_{path.stem} -->"
        if readme_stamp not in readme:
            readme = readme.replace(end, f"- {lead} [Step {step}]({target}) {readme_stamp}\n{end}", 1)
        entry = dict(label=f"Step {step} folded ledger row", path=target)
        if entry not in node["evidence"]:
            node["evidence"].append(entry)
            mapping["history"].insert(1, dict(date=DATE, summary=f"Pending step {step} folded. {lead}"))
        copy = archive / path.name
        shutil.copyfile(path, copy)
        folded.append(dict(source=spec, archive=pin(copy)))
    ledger_path.write_text(ledger)
    readme_path.write_text(readme)
    map_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2)+"\n")
    for entry in folded:
        (ROOT / entry["source"]["path"]).unlink()
    checkpoint("PENDING_FOLD", folded=folded, skipped=skipped)


def close():
    initialize()
    stage0, stage2, stage3 = (current(label) for label in ("STAGE0", "STAGE2", "STAGE3"))
    rank_apps = ["scripts/wl1432_rank.py", "scripts/wl1432_rank.h"]
    needs_ranks = stage3 and any(not row["complete"] for row in stage2.get("ranks", {}).values())
    if needs_ranks and not current("RANK_SUPPLEMENT"):
        from wl1432_rank import supplement
        try:
            supplement()
        except (AssertionError, RuntimeError, OSError, TimeoutError, ValueError) as error:
            checkpoint("RANK_SUPPLEMENT_ERROR", reason=f"{type(error).__name__}: {error}")
        try:
            subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=ROOT, timeout=60, check=False)
        except subprocess.TimeoutExpired:
            checkpoint("PENDING_SYNC_LIMIT", reason="Pre-fold git pull exceeded 60 seconds.")
    if needs_ranks:
        stage2["ranks"].update(current("RANK_SUPPLEMENT").get("ranks", {}))
        subprocess.run(["git", "add", "--", *rank_apps], cwd=ROOT, timeout=30, check=True)
    checkpoint("STAGE4_START")
    summary, result, next_task = summary_lines(stage0, stage2, stage3)
    tracked = (f"|{DATE} / 1432|L1249 lazy word engine, 29 cards, names and moves unknown, "
               f"supplied readers|3/8 (385/1,027)|{result}|1,800 s per plant|")
    children = child_receipts()
    write_report(stage0, stage2, stage3, summary, tracked, next_task, children)
    fold(stage0, stage2, stage3, summary, tracked, next_task)
    checks = []
    for command in ([sys.executable, "-B", "scripts/build_research_map.py"],
                    ["node", "tests/test_research_map.cjs"]):
        completed = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
        print(completed.stdout, end="")
        checks.append(dict(command=command, output=completed.stdout.strip()))

    files = [path for path in sorted(WORK.rglob("*"))
             if path.is_file() and path.relative_to(WORK).parts[0] != "cache"]
    checkpoint("BULK_MANIFEST", files=[pin(path) for path in files],
               regeneration=[f"{sys.executable} -B scripts/wl1432_run.py {stage}"
                             for stage in ("stage0", "freeze", "stage2", "stage3")]
                            + ([f"{sys.executable} -B scripts/wl1432_rank.py"] if needs_ranks else []),
               dependencies="Use the frozen 1431 generated source, models, packets and practice witnesses "
                            "pinned in INPUTS and FREEZE. Rebuild in a clean owned generated/wl1432 area with "
                            "Apple Clang C++17 and -lcompression. Reachability and practice inputs are deterministic. "
                            "Timed search counts vary with machine load. Push the freeze before stages 2 and 3.")
    checkpoint("STAGE4", status="RESEARCH_AND_LEDGER_CLOSED", checks=checks, tracked=tracked,
               result=result, next=next_task, report=pin(REPORT))


if __name__ == "__main__":
    with (WORK / "cache/close.lock").open("w") as claim:
        try:
            fcntl.flock(claim, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("A WORDLAZY closeout is already running.")
        if current("STAGE4"):
            raise SystemExit("WORDLAZY closeout receipts already exist.")
        close()
