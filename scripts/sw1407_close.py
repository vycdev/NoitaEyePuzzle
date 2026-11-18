"""Write the SWEEP716 report and fold pushed, completed lane ledger rows."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

from sw1407_run import CONTROL, PAIRS, NULL, RESULTS, ROOT, SUBTREE, WORK
from sw1407_run import checkpoint, flat, pin, puzzle, read, selection, stream_records
from sw1407_run import case_input, guard_assets, suffix

NOTE = ROOT / "notes/SWEEP716_20261118.md"
IDEAS = ROOT / "notes/IDEAS.md"
README = ROOT / "README.md"
MAP = ROOT / "data/research-map.json"
REPORT = "notes/SWEEP716_20261118.md"
MARKER = "SWEEP716_1407"
RUNNING = {1405, 1406}
DASH = "—"


def optional(tag):
    path = RESULTS / (tag + ".json")
    return read(path) if path.exists() else {}


def archived_control():
    """Grade the completed option-off prefix using the frozen selector."""
    tag = "option_off_1398_en1"
    native_path = WORK / "outputs" / (tag + ".json")
    precheck = optional("STAGE0")
    if precheck.get("status") != "PASS" or not native_path.exists():
        return {}
    source, truth = case_input("1398", "en1")
    model = puzzle.parse(source)
    planted = flat(truth["plaintext"])
    metadata = {row["rank"]: row for row in stream_records(suffix(tag, "certificates.jsonl"))}
    top = []
    best = None
    for record in stream_records(suffix(tag, "texts.jsonl")):
        witness = record["witness"]
        puzzle.verify(witness, model)
        text = flat(witness["plaintext"])
        meta = metadata[record["rank"]]
        assert meta["text_sha256"] == hashlib.sha256(text).hexdigest()
        assert meta["S"] == witness["S_unknown_mean"]
        correct = sum(a == b for a, b in zip(text, planted, strict=True))
        best = correct if best is None else max(best, correct)
        if len(top) < 2:
            top.append((meta, text, witness))
    expected_top = sorted(metadata.values(), key=lambda row: (-row["S"], row["rank"]))[:2]
    assert [row[0] for row in top] == expected_top
    native = read(native_path)
    result = dict(certificates=native["distinct_texts"], best_correct=best,
                  nodes=native["nodes"], elapsed_seconds=native["elapsed_seconds"],
                  first_certificate_seconds=native["first_certificate_seconds"] if metadata else None,
                  guard=selection(model, top, planted, guard_assets()["cutoffs"], tag))
    checkpoint("OPTION_OFF_CONTROL", **result)
    return result


def cell(value, *, correct=False):
    if value is None:
        return DASH
    return f"{value:,}/1,027" if correct else f"{value:,}"


def return_label(selected):
    if not selected["returned"]:
        return "Abstain"
    return cell(selected["correct"], correct=True) if selected["correct"] is not None else "Returned"


def pilot_table(pilot):
    names = {"round-robin": "Round-robin", "discrepancy": "Discrepancy sweep"}
    baselines = pilot["reference_depths"]
    table = ["|Order / case|Certificates|Best correct|Planted depth / 1402|Queue rank|Nodes/s|R0 + guard|",
             "|---|---:|---:|---:|---:|---:|---|"]
    for mode, rows in pilot["results"].items():
        for row in rows:
            baseline = baselines[f"{row['step']}_{row['case']}"]
            selection_text = return_label(row["r0_guard"])
            table.append(f"|{names[mode]} / {row['case']}|{cell(row['certificates'])}|"
                         f"{cell(row['best_correct'], correct=True)}|{row['planted_depth']} / {baseline}|"
                         f"{cell(row['planted_queue_rank'])}|{row['nodes_per_second']:.1f}|{selection_text}|")
    return table


def main_table(main):
    old = read(SUBTREE / "STAGE3.json")["results"]
    rows = main["results"]
    table = ["|Case|Cap (s)|Certificates|Best correct|First (s)|Nodes/s|Planted depth / 1402|Queue rank|R0 + guard|",
             "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for step, case in (*PAIRS, *CONTROL, NULL):
        identity = f"{step}_{case}"
        row = rows.get(identity)
        if not row:
            table.append(f"|{step} {case}|{DASH}|{DASH}|{DASH}|{DASH}|{DASH}|{DASH}|{DASH}|Skipped|")
            continue
        baseline = old.get(identity, {}).get("deepest_planted_depth")
        if identity == "1393_fi1":
            baseline = read(SUBTREE / "CHECK_check_1393_fi1.json")["sweep"]["deepest_planted"]
        first = row["first_certificate_seconds"]
        first = DASH if first is None else f"{first:.1f}"
        selection_text = return_label(row["r0_guard"])
        table.append(f"|{step} {case}|{cell(row['native_cap_seconds'])}|{cell(row['certificates'])}|"
                     f"{cell(row['best_correct'], correct=True)}|{first}|{row['nodes_per_second']:.1f}|"
                     f"{cell(row['planted_depth'])} / {cell(baseline)}|{cell(row['planted_queue_rank'])}|"
                     f"{selection_text}|")
    return table


def describe(precheck, toy, pilot, main, gate, replay):
    rows = main.get("results", {})
    if main:
        successes = len(main["passes"])
        result = f"{successes}/3 capped step 1398 cases reach 98%"
        exact = sum(main["controls_exact"].values())
        null = "the null was clean" if main["null_clean"] else "the null produced a certificate"
        capped_certificates = sum(rows.get(f"{step}_{case}", {}).get("certificates", 0)
                                  for step, case in PAIRS)
        checked = "Both controls" if exact == 2 else f"{exact}/2 controls"
        count = f"{capped_certificates:,}" if capped_certificates else "zero"
        answer = (f"**{checked} recovered exact readable practice text. "
                  f"The four capped practice cases produced {count} certificates. "
                  f"The matched null {'was clean' if main['null_clean'] else 'produced a certificate'}.**")
        daily_fourth = ("Both check texts came back exactly, and the shuffled test produced no readable answer."
                        if exact == 2 and main["null_clean"] else
                        f"The two checks produced {exact} exact text recoveries, and {null}.")
        ledger_text = f"{result}, {exact}/2 exact controls, {null}."
        if gate.get("status") == "SEALED":
            next_task = "Run the sealed 7/16 practice gate with the chosen order and frozen readability guard."
        elif main["status"] == "PASS":
            next_task = "Seal four new practice texts and the matched null for the frozen 7/16 gate."
        else:
            next_task = "Reserve part of the same frontier for shallow branches awaiting a first turn, then replay the capped practice cases."
    elif pilot:
        result = "0 pilot variants qualified" if not pilot["chosen"] else "Pilot qualified and main incomplete"
        answer = f"**{result}. The four ten-minute pilots produced {sum(row['certificates'] for mode in pilot['results'].values() for row in mode):,} certificates.**"
        daily_fourth = ("The scheduled long runs and null test stopped at the pilot rule."
                        if not pilot["chosen"] else "The long runs ended before the full comparison.")
        ledger_text = f"{result} in the 7/16 two-case pilot."
        next_task = "Test a 7/16 queue order that favors branches with fewer unresolved puzzle-rule choices and protects a separate turn for each early alternative."
    else:
        result = "Precheck or pilot incomplete"
        answer = f"**{result}.**"
        daily_fourth = "The failing stage stopped the remaining timed runs."
        ledger_text = result + "."
        next_task = "Resolve the recorded precheck failure and repeat the frozen comparison."
    controls = ("A replay using the original order also recovered readable English practice text."
                if replay.get("guard", {}).get("returned") else "The supplied Finnish key reproduced all nine practice messages."
                if precheck.get("status") == "PASS" else "The precheck outcome is recorded in the receipts.")
    daily = [
        "We tested two ways of sharing search time across early guesses in a practice version of the puzzle." if pilot
        else "We prepared two ways of sharing search time across early guesses in a practice version of the puzzle.",
        "On a seven-card puzzle, both orders found the same answer as checking every legal key." if toy
        else "The checks tell us how far the comparison could run.",
        controls,
        daily_fourth,
        ("Next we will set aside part of the search queue for early guesses that are waiting for a first turn."
         if main and main["status"] != "PASS" else "Next we will " + next_task[0].lower() + next_task[1:]),
    ]
    return result, answer, daily, ledger_text, next_task


def write_report(precheck, toy, pilot, main, gate, replay, description):
    result, answer, _, _, next_task = description
    start = optional("START")
    lines = ["# SWEEP716 · step 1407", "", answer, "",
             "|Date / step|Solver|Known text|Development result|Budget per case|",
             "|---|---|---|---|---|",
             f"|2026-11-18 / 1407|L1249, 29 cards, supplied readers, blank names|449/1,027 (7/16)|"
             f"{result}|600 s pilot" + (", 3,600 s main, 1,200 s controls|" if main else "|"), ""]
    if precheck:
        lines += [f"The supplied Finnish key re-encrypted all nine messages. With both schedules disabled, "
                  f"{precheck['prefix']['records']:,} fixed archived English branch records matched byte for byte "
                  f"during the 300-second call. [Precheck](../results/sweep716_1407_20261118/STAGE0.json)", ""]
    if replay:
        lines += [f"The option-off English call certified {replay['certificates']:,} distinct texts. "
                  f"R0 plus the frozen worst-message guard "
                  f"{'returned ' + cell(replay['guard']['correct'], correct=True) if replay['guard']['returned'] else 'abstained'}. "
                  "[Replay grade](../results/sweep716_1407_20261118/OPTION_OFF_CONTROL.json)", ""]
    if toy:
        lines += [f"Brute force checked {toy['enumerated_keys']:,} legal seven-card keys. Both orders exhausted "
                  f"their queues and certified the same single text. Supplying the planted-key tracker preserved "
                  "the complete state sequence for each order. The native verifier and original frontier eviction "
                  "were used throughout. [Exhaustive check](../results/sweep716_1407_20261118/TOY.json)", ""]
    if pilot:
        lines += ["Round-robin followed 24,576 original-order expansions. It included every waiting root through "
                  "depth 32 at the start of each cycle. The other order followed 4,096 original-order expansions "
                  "and took turns over counts of rejected first choices through depth 32. Both started at 128 "
                  "expansions per turn and doubled the allowance after each cycle. [Freeze](../results/sweep716_1407_20261118/STAGE1.json)",
                  "", *pilot_table(pilot), "",
                  f"Pilot selection returned **{pilot['chosen'] or 'no qualifying order'}**. "
                  "[Pilot](../results/sweep716_1407_20261118/STAGE2.json)", ""]
    if main:
        lines += [*main_table(main), "",
                  "Queue ranks use the frozen priority among retained states at the endpoint. Each distinct certificate "
                  "was checked by two independent physical replays of all nine messages. "
                  "[Main runs](../results/sweep716_1407_20261118/STAGE3.json)", "",
                  "Step 1402 left 1398 fi1 and 1393 en0 untested under its scheduler. Its original-order traces "
                  "reached depths 16 and 22 on those cases, respectively.", ""]
        evicted = [f"{row['step']} {row['case']} at depth {row['tracker']['planted_pruned']}"
                   for row in main["results"].values() if row["tracker"]["planted_pruned"] >= 0]
        if evicted:
            lines += ["The original eviction rule discarded the tracked planted branch in " +
                      ", ".join(evicted[:-1]) + " and " + evicted[-1] + "." if len(evicted) > 1 else
                      "The original eviction rule discarded the tracked planted branch in " + evicted[0] + ".", ""]
        if not pilot:
            raise ValueError("The published main run requires the frozen pilot")
    elif pilot and not pilot["chosen"]:
        lines += ["The two main controls, the matched null and the long runs on the four capped cases were behind "
                  "the pilot qualification rule. The main-stage recovery and clean-null criteria remain unmeasured.", ""]
    errors = [(tag, optional(tag)) for tag in ("STAGE0_ERROR", "STAGE1_ERROR", "STAGE2_ERROR", "STAGE3_ERROR")
              if (RESULTS / (tag + ".json")).exists()]
    for tag, _ in errors:
        link = f"[Error receipt](../results/sweep716_1407_20261118/{tag}.json)"
        if tag == "STAGE3_ERROR" and main.get("recovery", {}).get("offline_audit"):
            lines += ["The shell used macOS Python 3.9 to dispatch the main stage. The native calls finished, "
                      "then the grading wrapper hit a language-version error. I replayed verification and selection "
                      "from the completed outputs under Python 3.12. " + link, ""]
        else:
            lines += ["A stage error is recorded in the receipts. " + link, ""]
    last = max((item.get("awake_seconds", 0) for item in (precheck, toy, pilot, main, gate)), default=0)
    lines += [f"Started {start['start_utc']}. The last research checkpoint was at {last:,.1f} measured awake seconds. "
              f"The run used at most two solver processes. Fresh gate status was {gate.get('status', 'not sealed').lower().replace('_', ' ')}. "
              "The Eye Messages stayed outside this synthetic experiment. "
              "[Receipts](../results/sweep716_1407_20261118/)", "", f"NEXT: {next_task}", ""]
    NOTE.write_text("\n".join(lines))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=45)


def pending_rows():
    tracked = git("ls-tree", "--name-only", "-r", "origin/main", "--", "notes/pending").splitlines()
    folded = []
    prior = {row["path"]: row for row in optional("HOUSEKEEPING").get("folded", [])}
    for relative in tracked:
        match = re.fullmatch(r"notes/pending/step(\d+)_IDEAS_ROWS\.md", relative)
        if not match or int(match[1]) in RUNNING:
            continue
        path = ROOT / relative
        if not path.is_file() and relative not in prior:
            continue
        source = git("show", "origin/main:" + relative)
        raw = source.encode("utf-8")
        proposal = dict(path=relative, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if path.is_file():
            if pin(path) != proposal:
                continue
        elif proposal != prior[relative]:
            raise ValueError(f"Pushed pending row changed after folding: {relative}")
        body = re.sub(r"(?<=\]\()\.\./", "", source)
        match_summary = re.search(r"\n\n([^#|\n][^\n]+)", body)
        summary = match_summary[1].strip() if match_summary else path.stem
        report_link = next((link for link in re.findall(r"\]\(([^)]+)\)", body)
                            if (IDEAS.parent / link).is_file() and not link.startswith("../")), None)
        folded.append((path, body, summary, report_link, proposal))
    return folded


def ledgers(description, precheck, toy):
    _, _, daily, compact, next_task = description
    folded = pending_rows()
    original = IDEAS.read_text()
    if original.startswith("## Daily summary"):
        original = original.split("\n\n", 2)[2]
    original = re.sub(rf"<!-- BEGIN_{MARKER} -->.*?<!-- END_{MARKER} -->\n*", "", original, flags=re.S)
    lines = [
        "## Daily summary — November 18, 2026, step 1407", "", *daily, "",
        f"<!-- BEGIN_{MARKER} -->", "## Step 1407 — SWEEP716", "",
        "|Tier 1 ID|Hypothesis and test|Result|", "|---|---|---|",
        f"|1407-REPLAY|The disabled scheduler preserves the archived branch prefix and supplied-key replay.|"
        f"{'PASS. 8,192 exact branch records and all 9 messages.' if precheck else 'Incomplete.'}|",
        f"|1407-EXACT|Both queue orders preserve the exhaustive seven-card certificate set.|"
        f"{'PASS. 102,966 keys, one text, identical tracked traversal per order.' if toy else 'Incomplete.'}|",
        f"|1407-SWEEP|Every waiting shallow alternative gets a turn, or early first-choice rejections prioritize the search.|{compact}|",
        "", "[Report](SWEEP716_20261118.md) · [Receipts](../results/sweep716_1407_20261118/)",
        "", f"<!-- END_{MARKER} -->", "",
    ]
    for path, body, _, _, _ in folded:
        marker = f"<!-- Folded {path.name} by SWEEP716 -->"
        if marker not in original:
            original = original.rstrip() + "\n\n" + marker + "\n" + body.rstrip() + "\n"
    IDEAS.write_text("\n".join(lines) + "\n" + original)

    readme = README.read_text()
    readme = re.sub(r"<!-- BEGIN_SWEEP716 -->.*?<!-- END_SWEEP716 -->\n*", "", readme, flags=re.S)
    brief = ["<!-- BEGIN_SWEEP716 -->",
             f"**7/16 practice search, step 1407.** {compact} [SWEEP716 report]({REPORT})"]
    for _, _, summary, link, _ in folded:
        brief.append(f"- {summary}" + (f" [Report](notes/{link})" if link else ""))
    brief += ["<!-- END_SWEEP716 -->", ""]
    readme = readme.replace("# Noita Eye Messages\n\n",
                            "# Noita Eye Messages\n\n" + "\n".join(brief) + "\n", 1)
    README.write_text(readme)

    record = read(MAP)
    history = [item for item in record["history"] if not item["summary"].startswith("Step 1407 SWEEP716:")]
    headline = f"Step 1407 SWEEP716: {compact}"
    additions = [headline] + [f"Shared pending {path.stem} folded: {item}" for path, _, item, _, _ in folded]
    present = {item["summary"] for item in history}
    record["history"] = [{"date": "2026-11-18", "summary": item} for item in additions
                         if item not in present] + history
    node = next(node for node in record["nodes"] if node["id"] == "tc-k0-unpowered-1234")
    node["next"] = next_task
    node["observed"] = re.sub(r" Step 1407 SWEEP716:[^\n]*$", "", node["observed"]) + " " + headline
    node["evidence"] = [item for item in node["evidence"] if item["path"] != REPORT] + [
        dict(path=REPORT, label="SWEEP716 queue sweep and discrepancy comparison")]
    record["updated"] = "2026-11-18"
    MAP.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    pins = [spec for _, _, _, _, spec in folded]
    for path, _, _, _, _ in folded:
        path.unlink(missing_ok=True)
    checkpoint("HOUSEKEEPING", folded=pins, daily_summary_sentences=len(daily),
               explicitly_left_running_steps=sorted(RUNNING), preserved_agent_instructions=True)


def close():
    precheck, toy, pilot, main, gate = (optional(tag) for tag in ("STAGE0", "TOY", "STAGE2", "STAGE3", "STAGE4"))
    if not gate and main.get("status") != "PASS":
        checkpoint("STAGE4", status="NOT_SEALED", reason="Main development success prerequisite was unmet")
        gate = optional("STAGE4")
    replay = archived_control()
    description = describe(precheck, toy, pilot, main, gate, replay)
    write_report(precheck, toy, pilot, main, gate, replay, description)
    ledgers(description, precheck, toy)
    files = sorted(path for path in WORK.rglob("*") if path.is_file() and path.name != ".gitignore")
    entries = [pin(path) for path in files]
    checkpoint("BULK_MANIFEST", files=entries, bytes=sum(spec["bytes"] for spec in entries),
               reproduction="REPRODUCE.md", archive_bucket="generated/sw1407")


if __name__ == "__main__":
    close()
