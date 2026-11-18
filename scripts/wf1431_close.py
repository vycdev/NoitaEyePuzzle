"""Publish the bounded word-search results and fold the shared research ledger."""
import json
import posixpath
import re
import shutil
import subprocess

import bl1427_run as watchdog
from lb1394_common import ROOT, load, pin
from wf1431_inputs import CASES, NULL, OUT, PRIOR, WORK

REPORT = "WORDFILL_20261118.md"
TAG = "WORDFILL_1431"
DATE = "2026-11-18"
STEPS = ("STAGE0_START", "STAGE1_FREEZE_START", "STAGE1_START",
         "STAGE2_START", "STAGE3_START", "OPTIONAL_START", "STAGE4_START")
TABLE = ("|Date / step|Solver and settings|Known|Development result|Budget|\n"
         "|---|---|---|---|---|")
PANEL_TAGS = (*CASES, NULL, "letters_EN_a", "letters_fi0")
watchdog.WORK, watchdog.OUT = WORK, OUT


def current(label, default=None):
    path = OUT / f"{label}.json"
    return load(path) if path.exists() else default


def show(value, fmt=","):
    return "—" if value is None else format(value, fmt)


def selected(row, rule):
    choice = row.get("selections", {}).get(rule)
    if choice is None:
        return "—"
    return "Returned" if choice["correct"] is None else f"{choice['correct']:,}"


def table_row(case, row):
    if row is None:
        return f"|{case}|Unrun|—|—|—|—|—|—|—|"
    return (f"|{case}|{row['status']}|{show(row.get('expanded'))}|{show(row.get('certificates'))}|"
            f"{show(row.get('first_in_budget'), '.2f')}|{show(row.get('best_correct'))}|"
            f"{selected(row, 'C1')}|{selected(row, 'R2')}|{selected(row, 'guarded_R0')}|")


def child_receipt():
    archive = WORK / "receipts"
    for kind in ("CHILD", "LAUNCH"):
        for file in OUT.glob(f"{kind}_*.json"):
            file.replace(archive / file.name)
    starts = {file.stem.removeprefix("LAUNCH_"): load(file)
              for file in sorted(archive.glob("LAUNCH_*.json"))}
    ends = {file.stem.removeprefix("CHILD_"): load(file)
            for file in sorted(archive.glob("CHILD_*.json"))}
    assert starts.keys() == ends.keys()
    assert all(ends[name]["launch_free_bytes"] == entry["free_bytes"]
               for name, entry in starts.items())
    return watchdog.checkpoint("CHILDREN", launches=starts, reaps=ends,
                               earliest_start=min((row["awake_seconds"] for row in starts.values()), default=None),
                               min_free_bytes=min((row["free_bytes"] for row in starts.values()), default=None),
                               max_rss_bytes=max((row["peak_rss_bytes"] for row in ends.values()), default=None))


def statuses():
    stage0, pilot, panel = (current(stage, {}) for stage in ("STAGE0", "STAGE1", "STAGE3"))
    if panel.get("passing"):
        wins = panel["passing"]["C1"]
        null = "the shuffle stayed clean" if panel["null_clean"] is True else "the shuffle did not clear"
        summary = f"Whole-word search cleared {wins}/4 three-eighths-known practice cases under C1, and {null}."
        result = f"C1 {wins}/4 at ≥98%; " + ("clean null." if panel["null_clean"] is True else "null criterion unmet.")
        next_task = ("Seal a fresh four-plant three-eighths L1249 gate and matched shuffles for the frozen word engine."
                     if panel["fresh_gate_handoff"] else
                     "Run the same word scorer on answer-guided practice paths with message order chosen by exact propagation, and measure the cost of the first unresolved word.")
    elif pilot.get("status") == "STOP_POWER_CHECK":
        words = pilot["word"]["certificates"]
        letters = pilot["letter_only"]["certificates"]
        summary = (f"The five-eighths-known pilot produced {words} word-search and {letters} letter-only "
                   "certificates, with the word search below 98%. The three-eighths panel stayed unrun.")
        result = "5/8 word pilot missed 98%. 3/8 panel unrun."
        next_task = ("Let the search queue score and pull word completions incrementally, then repeat "
                     "the five-eighths-known pilot at the same budget.")
    else:
        blocked = next((current(f"BLOCKED_{step}") for step in ("PANEL", "RANKS", "PILOT", "FREEZE", "STAGE0")
                        if current(f"BLOCKED_{step}")), {})
        reason = blocked.get("reason", "A required stage did not finish.")
        summary = f"The three-eighths panel did not finish. {reason}"
        result = "3/8 panel incomplete."
        next_task = "Restore the missing prerequisite and rerun the frozen five-eighths-known pilot."
    tracked = f"|{DATE} / 1431|L1249 word search, 29 cards, names and moves unknown, supplied readers|3/8 (385/1,027)|{result}|1,800 s per planned plant|"
    return stage0, pilot, panel, summary, tracked, next_task


def finish_report(stage0, pilot, panel, summary, tracked, next_task, children):
    ranked = current("STAGE2", {}).get("cases", {})
    previous = load(PRIOR / "STAGE1.json")["cases"]
    all_runs = [pilot.get("word"), pilot.get("letter_only"), *panel.get("grades", {}).values()]
    readable = any(row and row.get("readable", 0) for row in all_runs)
    supplied = stage0.get("status") == "PASS"
    if readable:
        lead = "Readable synthetic text appeared in the timed search."
    elif supplied:
        lead = "Readable synthetic text appeared in the four supplied-key controls."
    else:
        lead = "The required exactness checks remained incomplete."
    lines = [f"# WORDFILL · step 1431", "", f"**{lead}** {summary}", ""]
    corpus = current("CORPUS", {}).get("models", {})
    if corpus:
        lines += [
            f"The word model contains {corpus['en']['types']:,} English and {corpus['fi']['types']:,} Finnish "
            "word types from the four works used to train R2’s letter tables. The English texts are "
            "Project Gutenberg 75157 and 75164. The Finnish texts are Wikisource’s *Naisten etuja koskevat "
            "kysymykset viime valtiopäivillä* and *Kymmenniekka*. The four training works passed the "
            "recorded alias and body-hash comparison against the practice works and shuffle source. "
            "Word counts back off to unigrams. A word child emits its remaining letters and the following "
            "space or ends the message. A fallback letter uses half its R2 probability. "
            "[Sources and pins](../results/wordfill_1431_20261118/CORPUS.json)", ""]
    if supplied:
        toy = stage0["toy"]
        lines += [
            f"Exactness checks passed. The seven-card oracle and search both found {toy['keys']} key and "
            f"{toy['texts']} text among {toy['brute_force_keys']:,} brute-force candidates. The wrong row "
            "was rejected. The four supplied-key cases each recovered 1,027/1,027 and independently "
            "replayed all nine messages. The planted tails remained reachable with names and moves unknown. "
            "[Checks](../results/wordfill_1431_20261118/STAGE0.json)", ""]
    lines += ["|Practice set|Lexicon coverage|1430 letter bits|1431 word/fallback bits|",
              "|---|---:|---:|---:|"]
    for case in CASES:
        cover = stage0.get("word_coverage", {}).get(case)
        ratio = f"{cover['covered']}/{cover['tokens']} ({cover['fraction']:.1%})" if cover else "—"
        cost = ranked.get(case, {}).get("word_bits")
        old_bits = previous[case]["left_control"]["cost_bits"]
        lines.append(f"|{case}|{ratio}|{old_bits:.2f}|{show(cost, '.2f') if ranked else 'Unrun'}|")
    if ranked:
        lines += ["", "Costs sum log₂ surviving planted-child ranks. Lexicon coverage counts spellings with "
                  "at least one hidden character, including fragments at message ends. Ranking was descriptive."]
    else:
        lines += ["", "Stage 0 checked reachability without ranking the surviving children. "
                  "Lexicon coverage includes clipped tokens at message ends."]
    lines += ["", "|Run|Status|Nodes|Certs|First cert (s)|Best|C1|R2|Guarded R0|",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|",
              table_row("5/8 EN_a words", pilot.get("word"))]
    if pilot.get("letter_only"):
        lines.append(table_row("5/8 EN_a letters", pilot["letter_only"]))
    for tag in PANEL_TAGS:
        lines.append(table_row(tag, panel.get("grades", {}).get(tag)))
    lines += ["", "Accuracy columns give correct characters out of 1,027 for complete certified texts. "
              "A dash means no applicable text or selection. Each timed pilot arm had a 600 s cap. "
              "The frozen panel assigned 1,800 s to each word-search plant, 1,200 s to the shuffle and "
              "900 s to each letter-only control. The practice rule required three C1 returns at "
              "1,007 or more correct, exact all-message replay and a clean shuffle. "
              "[Freeze](../results/wordfill_1431_20261118/FREEZE.json)", ""]
    if pilot.get("status") == "STOP_POWER_CHECK":
        depths = [row.get("word_stats", {}).get("deepest_hidden") for row in (pilot["word"], pilot["letter_only"])]
        word_children = pilot["word"].get("word_stats", {}).get("word_children")
        lines += [f"The word run queued {show(word_children)} word children. The deepest queued states "
                  f"assigned {show(depths[0])} and {show(depths[1])} of 385 hidden "
                  "characters in the word and letter pilots, respectively. The 5/8 pilot used 642 known characters apportioned by message length. The power check withheld "
                  "the word-rank totals, the three-eighths runs, the shuffle, the quarter-known runs "
                  "and the fresh-gate handoff.", ""]
    lines.extend([TABLE, tracked, ""])
    start = load(OUT / "START.json")
    lines.extend([
        f"Started {start['start_utc']} with {start['initial_free_bytes']/2**30:.1f} GiB free. "
        f"The final build and protocol reaped {len(children['reaps'])} timed children, with two workers "
        "at most, a 4 GiB watchdog and a 6 GiB disk floor. "
        "All search inputs were synthetic. [Child receipts](../results/wordfill_1431_20261118/CHILDREN.json)",
        "", f"NEXT: {next_task}"])
    (ROOT / "notes" / REPORT).write_text("\n".join(lines) + "\n")


def fold(stage0, pilot, panel, summary, tracked, next_task):
    ledger_path, readme_path, map_path = (ROOT / path for path in
                                         ("notes/IDEAS.md", "README.md", "data/research-map.json"))
    ledger, readme, mapping = ledger_path.read_text(), readme_path.read_text(), load(map_path)
    node = next(item for item in mapping["nodes"] if item["id"] == "tc-k0-unpowered-1234")
    marker = f"<!-- BEGIN_{TAG} -->"
    end = f"<!-- END_{TAG} -->"
    exact = ("PASS. Four full replays, the exhaustive seven-card check, the wrong-row rejection and four reachable tails."
             if stage0.get("status") == "PASS" else "Incomplete.")
    pilot_row = pilot.get("word", {})
    letter_row = pilot.get("letter_only")
    if pilot_row:
        powered = (f"{'PASS' if pilot['status'] == 'PASS' else 'NOTHING'}. "
                   f"The 600 s word run had {pilot_row['certificates']} certificates and best "
                   f"{show(pilot_row.get('best_correct'))}/1,027.")
        if letter_row is not None:
            powered += f" The letter control had {letter_row['certificates']} certificates."
    else:
        powered = "Unrun."
    if panel.get("passing"):
        panel_row = f"C1 cleared {panel['passing']['C1']}/4. Null clean = {panel['null_clean']}."
        daily_search = f"The shorter-prefix search passed {panel['passing']['C1']} of four practice cases."
        daily_panel = ("The shuffled control stayed clean." if panel["null_clean"] is True
                       else "The shuffled control did not pass its check.")
    else:
        panel_row = "Unrun." if not panel else panel.get("status", "Incomplete.")
        daily_search = ("The longer-prefix word search fell short of the required accuracy."
                        if pilot.get("status") == "STOP_POWER_CHECK" else "The three-eighths panel remained incomplete.")
        daily_panel = "The main trial stayed unrun." if not panel else "The practice result is recorded with its limits."
    if marker not in ledger:
        daily_exact = "All four sets of practice messages replayed with the correct card setup." if stage0 else "The exact replay checks remained incomplete."
        ledger = f"""## Daily summary — November 18, 2026, step 1431

We tried completing whole words in practice messages with known beginnings.
{daily_exact}
{daily_search}
{daily_panel}
The next step is to {next_task[0].lower() + next_task[1:]}

{marker}
## Step 1431 · WORDFILL

|Tier 1 ID|Hypothesis and test|Result|
|---|---|---|
|1431-EXACT|Check that word and letter branches preserve each legal solution using brute force and planted-key replays.|{exact}|
|1431-PILOT|Certify at least 98% accuracy on an English set with five-eighths supplied.|{powered}|
|1431-PANEL|Return three of four practice texts at 98% with exact legal replay and a clean shuffle.|{panel_row}|

{TABLE}
{tracked}

[Report]({REPORT}) · [Receipts](../results/wordfill_1431_20261118/)
{end}

""" + ledger
    if marker not in readme:
        top = "# Noita Eye Messages\n\n"
        readme = readme.replace(top, top + f"{marker}\n**Three-eighths-known word search, step 1431.** "
                                       f"{summary} [Report](notes/{REPORT})\n{end}\n\n", 1)
        header = ("|Date / step|Solver / version|Known|Development result|Budget per plant|\n"
                  "|---|---|---|---|---|\n")
        assert readme.count(header) == 1
        readme = readme.replace(header, header + tracked + "\n", 1)
    evidence = dict(label="Step 1431 word branching and power check", path=f"notes/{REPORT}")
    if evidence not in node["evidence"]:
        node["evidence"].append(evidence)
        mapping["history"].insert(0, dict(date=DATE, summary=f"Step 1431 WORDFILL. {summary}"))

    def relative(match):
        target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
        return "](" + posixpath.relpath(target, "notes") + ")"

    pending = WORK / "pending"
    pending.mkdir(exist_ok=True)
    folded, skipped = [], []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        match = re.fullmatch(r"step(\d+)_IDEAS_ROWS\.md", path.name)
        step = match[1] if match else path.stem
        if step in ("1426", "1429"):
            done = ROOT.parents[1] / "eyeloop" / "last" / f"iter{step}_last.md"
            if not done.is_file() or done.stat().st_size == 0:
                skipped.append(dict(path=str(path.relative_to(ROOT)), reason=f"step {step} still running"))
                continue
        spec = pin(path)
        body = re.sub(r"\]\((\.\./[^)]+)\)", relative, path.read_text().strip())
        stamp = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        if stamp not in ledger:
            ledger += f"\n\n{stamp}\n{body}\n"
        lead = next((line for line in body.splitlines() if line and not line.startswith(("#", "|", "<", "["))),
                    f"Step {step} results are in the shared ledger.")
        lead = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", lead).strip("*")
        reports = re.findall(r"\]\(([^/:()]+\.md)(?:#[^)]*)?\)", body)
        report = next((name for name in reports if name != "IDEAS.md" and (ROOT / "notes" / name).is_file()),
                      "IDEAS.md")
        label = f"notes/{report}"
        readme_marker = f"<!-- FOLDED_{TAG}_{path.stem} -->"
        if readme_marker not in readme:
            readme = readme.replace(end, f"\n- {lead} [Step {step}]({label}) {readme_marker}\n{end}", 1)
        entry = dict(label=f"Step {step} folded ledger row", path=label)
        if entry not in node["evidence"]:
            node["evidence"].append(entry)
            mapping["history"].insert(1, dict(date=DATE, summary=f"Pending step {step} folded. {lead}"))
        copy = pending / path.name
        shutil.copyfile(path, copy)
        folded.append(dict(source=spec, archive=pin(copy)))
    ledger_path.write_text(ledger)
    readme_path.write_text(readme)
    map_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n")
    for entry in folded:
        (ROOT / entry["source"]["path"]).unlink()
    watchdog.checkpoint("PENDING_FOLD", folded=folded, skipped=skipped)


def finish():
    watchdog.initialize()
    watchdog.checkpoint("STAGE4_START")
    result = statuses()
    stage0, pilot, panel, _, tracked, next_task = result
    if not current("STAGE2"):
        watchdog.checkpoint("STAGE2", status="WITHHELD", reason=pilot.get("status", "required prior stage incomplete"))
    if not panel:
        watchdog.checkpoint("STAGE3", status="WITHHELD", reason=pilot.get("status", "required prior stage incomplete"))
    children = child_receipt()
    finish_report(*result, children)
    fold(*result)
    checks = []
    for command in (
        ["/Users/vycdev/eyeloop/venv/bin/python", "-B", "scripts/build_research_map.py"],
        ["node", "tests/test_research_map.cjs"],
    ):
        outcome = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
        print(outcome.stdout, end="")
        checks.append(dict(command=command, output=outcome.stdout.strip()))
    files = [WORK / "wordfill", WORK / "wordfill.cpp"]
    for name in ("inputs", "outputs", "sources", "receipts", "tmp", "pending"):
        files.extend(path for path in sorted((WORK / name).rglob("*")) if path.is_file())
    watchdog.checkpoint(
        "BULK_MANIFEST", files=[pin(file) for file in files if file.is_file()],
        commands=[f"/Users/vycdev/eyeloop/venv/bin/python -B scripts/wf1431_run.py {stage}"
                  for stage in ("stage0", "freeze", "pilot", "ranks", "panel")],
        restoration="Use pinned step 1430 materialized source, practice inputs and witnesses, "
                    "the public training sources and R2 tables in CORPUS and INPUTS. "
                    "Rebuild in a clean owned generated/wf1431 directory. The freeze must reach "
                    "origin/main before the timed pilot. Ranks and panel require a passing pilot. "
                    "Compile with Apple clang++ C++17, -O3 and -lcompression.",
        stage_starts={name: current(name) for name in STEPS if current(name)},
        prefreeze_setup_retried=True)
    watchdog.checkpoint("STAGE4", status="RESEARCH_AND_LEDGER_CLOSED", report=pin(ROOT / "notes" / REPORT),
                        fresh_gate_handoff=panel.get("fresh_gate_handoff", False), tracked=tracked, next=next_task, checks=checks)


if __name__ == "__main__":
    finish()
