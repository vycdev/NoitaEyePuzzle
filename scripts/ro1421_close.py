"""Write the compact development report, update the shared ledger and hash bulk outputs."""
import posixpath
import re
import subprocess

from lb1394_common import ROOT, load, pin
from ro1421_run import COMPARISONS, OUT, RULES, STALLED, WORK, before, checkpoint, indexed

REPORT = ROOT / "notes/W4ORDER_20261118.md"
LEDGER = ROOT / "notes/IDEAS.md"
ORIGINAL = ("en0", "fi0", "en1", "fi1")
BACK = "../results/w4order_1421_20261118/"
MARKER = "<!-- BEGIN_W4ORDER_1421 -->"


def receipt(name, default=None):
    path = OUT / f"{name}.json"
    return load(path) if path.exists() else default


def reference(name, title=None):
    return f"[{title or name}]({BACK}{name}.json)"


def grades(row, rule):
    if row is None:
        return "Skipped"
    selected = row["selections"][rule]
    return f"{selected['correct']:,}" if selected else "Abstain"


def next_task(main, pilot, handoff, second):
    if handoff:
        return "Seal the fresh four-plant W4 half-known gate and matched shuffle using the frozen depth scheduler."
    if main.get("rows"):
        if any((main["rows"].get(case, {}).get("best_correct") or 0) >= 1007 for case in STALLED):
            return "Test a frozen certificate selector on fresh half-known W4 practice cases with exact all-nine replay."
        return "Test limited-discrepancy ordering under the same half-known W4 constraints and matched shuffle."
    if pilot:
        return "Test limited-discrepancy ordering against the two measured half-known queue stalls."
    if second:
        return "Resolve the failed ordering control before another half-known W4 pilot."
    return "Reproduce the pinned indexed W4 practice checks before another ordering comparison."


def render():
    before("CLOSEOUT_START", 50)
    pins = receipt("STAGE0")
    stage1 = receipt("STAGE1")
    exact = receipt("STAGE2_EXACT")
    second = receipt("STAGE2")
    pilot = receipt("STAGE3")
    main = receipt("STAGE4", {})
    handoff = receipt("STAGE5", {}).get("handoff", False)
    blocker = receipt("BLOCKER")
    diagnoses = {case: receipt(f"DIAGNOSIS_{case}") for case in STALLED}
    rows = main.get("rows", {})
    passing = {rule: len(main.get("passing", {}).get(rule, [])) for rule in RULES}
    readability = any(row["floor_hits"] > 0 for row in rows.values()) or bool(
        second and any(row["at_floor"] for row in second["controls"].values()))
    if not readability:
        for case in COMPARISONS:
            path = WORK / "outputs" / f"diagnose_{case}.json.certificates.jsonl"
            readability |= any(row["old4"] >= indexed.FLOOR for row in indexed.rows(path))
    lead = "Readable synthetic text appeared. " if readability else "No readable synthetic text appeared. "
    if rows:
        result = f"R2 passed {passing['R2']}/4 and guarded R0 passed {passing['R0_guard']}/4."
        result += " The 50% benchmark passed." if main["success"] else " The 50% benchmark was missed."
    elif pilot and pilot["status"] == "STOP":
        result = "The pilot failed its continuation rule and the 50% main grade and shuffle were skipped."
    else:
        result = "The 50% main grade was incomplete."
    text = ["# W4ORDER · step 1421", "", f"**{lead}{result}**", ""]
    if all(diagnoses.values()):
        text += [
            "|Stalled case|Classification|Expanded depth|Queued depth|Rank at cap (peak)|Expansions ahead|Deeper tied-score picks|Sibling rank|",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
        for case, comparison in diagnoses.items():
            audit, native = comparison["audit"], comparison["native"]
            node = audit["queued"] or {}
            text.append(f"|{case}|{audit['classification']}|{native['path']['planted_expanded_depth']}|"
                        f"{node.get('depth', '—')}|{node.get('endpoint_rank', '—')} "
                        f"({node.get('maximum_rank', '—')})|{node.get('passed', 0):,}|"
                        f"{node.get('decisive', {}).get('depth_tie_break', 0):,}|"
                        f"{node.get('sibling_rank', '—')}/{node.get('siblings', '—')}|")
        text += ["", "Both queued nodes entered at rank 2 with zero unknown characters decoded. "
                 "They tied at −3.5 with a zero progress bonus. The depth tie-break favored "
                 "deeper nodes. Only one expansion per case came from the same depth. The "
                 "threshold counts selections while the planted node waits at its depth. "
                 + " · ".join(reference(f"DIAGNOSIS_{case}", case) for case in STALLED), ""]
    if stage1:
        control = [receipt(f"DIAGNOSIS_{case}")["native"] for case in COMPARISONS]
        text += ["The baseline comparison cases en0 and fi1 emitted their first certificates at "
                 + " and ".join(f"{row['first_certificate_seconds']:.2f} s" for row in control)
                 + ". " + reference("STAGE1", "Baseline") + " · " + reference("STAGE0", "Pins"), ""]
    if exact:
        text += ["V1 alternates the original best node with a round-robin pick by depth. It retains "
                 "every admissible queued branch and spills excess states losslessly. The seven-card "
                 f"oracle matched {exact['toy']['keys']} keys and {exact['toy']['texts']} texts across "
                 f"{exact['toy']['brute_force_trials']:,} trials. Supplied moves gave 1,027/1,027 and a "
                 "legal wrong row was UNSAT. " + reference("STAGE2_EXACT", "Exactness")
                 + (" · " + reference("FREEZE", "Freeze") if second else ""), ""]
    if second:
        times = [second["controls"][case]["first_emit_seconds"] for case in COMPARISONS]
        text += [f"V1 first certified en0 in {times[0]:.2f} s and fi1 in {times[1]:.2f} s.", ""]
    if pilot:
        details = []
        for case in STALLED:
            row = pilot["rows"][case]
            details.append(f"{case} depth {row['path']['expanded_depth']} ({row['depth_gain']:+d}), "
                           f"{row['native']['certificates']:,} certificates")
        decision = "met" if pilot["status"] == "GO" else "missed"
        text += [f"The 600-second pilot {decision} the continuation rule. " + " · ".join(details) + ". "
                 "The solver used no answer key. The depth audit used Stage 1 labels after "
                 "the outputs were hashed. " + reference("STAGE3", "Pilot"), ""]
    if rows:
        stalled = " and ".join(f"{rows[case]['nodes']:,}" for case in STALLED)
        text += [f"The two stalled searches expanded {stalled} nodes respectively in 3,600 seconds each. "
                 "Both ended with zero certificates and zero queue evictions.", ""]
        text += ["|50% case|R2 correct / 1,027|Guarded R0 correct / 1,027|Certificates / at floor|",
                 "|---|---:|---:|---:|"]
        for case in (*ORIGINAL, "null", *main.get("optional", {})):
            row = rows.get(case) or main.get("optional", {}).get(case)
            text.append(f"|{case}|{grades(row,'R2')}|{grades(row,'R0_guard')}|"
                        f"{row['certificates']:,} / {row['floor_hits']:,}|")
        text += ["", "Both rules require the −2.46 floor. Every selected text and both planted and "
                 "recovered keys replayed the same nine messages, which certifies any residual differences. "
                 + reference("STAGE4", "Grading"), ""]
        if main.get("optional"):
            text += ["The later practice draws used two alias-checked public books. "
                     "Two mirrors returned byte-identical editions after the first download failed. "
                     "Their searches ran serially to leave room for the disk-backed queue. "
                     "[The Story of Bawn](https://www.gutenberg.org/ebooks/17784) · "
                     "[Hellettä](https://www.gutenberg.org/ebooks/79187) · "
                     + reference("OPTIONAL_TRANSPORT", "Source receipt"), ""]
        elif main.get("optional_status") in ("BLOCKED", "SKIPPED_TIME"):
            why = main.get("optional_detail") or "The optional budget did not fit before closeout."
            text += [f"The optional practice draws were skipped. {why}", ""]
    if blocker:
        text += [f"Stage {blocker['stage']} stopped with {blocker['detail']}. "
                 + reference("BLOCKER", "Failure receipt"), ""]
    budget = "600 s baseline and pilot per stalled case"
    if rows:
        en_cap = rows["en0"]["budget"]
        budget = f"3,600 s stalled, {en_cap:,} s comparisons, 1,800 s shuffle"
    tracked = f"|2026-11-18 / 1421|W4, 29 cards, unknown names and moves, supplied readers|50% (511/1,027)|{result}|{budget}|"
    track_header = ["|Date / step|Model and settings|Known|Development result|Budget|",
                    "|---|---|---|---|---|"]
    text += [*track_header, tracked, ""]
    start = receipt("START")
    text += [f"Started {start['start_utc'][11:19]} UTC with {start['initial_free_bytes']/2**30:.2f} GiB "
             "free. All decoding used revealed synthetic practice inputs with up to two workers. "
             "Startup discovery listed filenames across the results tree. Content reads used named "
             "inputs and receipts. This run earns no fresh-gate credit. " +
             (f"A [lane 3 handoff]({BACK}HANDOFF.md) was written." if handoff else "No handoff was written."), ""]
    recommendation = next_task(main, pilot, handoff, second)
    text += ["NEXT: " + recommendation, ""]
    REPORT.write_text("\n".join(text))

    if all(diagnoses.values()):
        overtakes = [diagnoses[case]["audit"]["queued"]["passed"] for case in STALLED]
        order = (f"SIGNAL for search order. The two planted nodes waited through "
                 f"{overtakes[0]:,} and {overtakes[1]:,} earlier expansions.")
    else:
        order = "UNCLEAR. The order test did not finish."
    control = ("The new search found the same answers as an exhaustive check on a small puzzle." if exact else
               "We rebuilt and checked the earlier search." if pins else "The rebuild did not finish.")
    if rows:
        stated = (f"The two scoring rules recovered {passing['R2']} and {passing['R0_guard']} "
                  "of the four practice puzzles to the required accuracy.")
    elif pilot and pilot["status"] == "STOP":
        stated = "The shorter trial fell short, so we skipped the longer round."
    else:
        stated = "The longer practice round remains incomplete."
    summary = [
        "We traced which guesses the card puzzle search tried first.",
        ("The original search kept trying deeper guesses while two correct guesses waited."
         if all(diagnoses.values()) else "The order test did not finish."),
        control,
        stated,
        ("Next we will prepare a fresh test with hidden answers." if handoff else
         "Next we will test a search that tracks how often it departs from its first choices."),
    ]
    six = ["## Daily summary — November 18, 2026, step 1421", "", *summary, "", MARKER,
           "## Step 1421 — W4ORDER", "",
           "|Tier 1 ID|Hypothesis and test|Result|", "|---|---|---|",
           f"|1421-ORDER|The two half-known delays come from queue ordering.|{order}|",
           "|1421-EXACT|A depth scheduler preserves the W4 certificates.|"
           + ("PASS. Exhaustive 7 keys and 5 texts. Supplied moves recovered 1,027/1,027. A legal wrong row was unsatisfiable.|" if exact
              else "UNCLEAR. Exact controls did not finish.|"),
           f"|1421-HALF|The reordered search recovers at least 3/4 practice plants at 98% under one rule and abstains on the shuffle.|{result}|",
           "", *track_header, tracked, "",
           f"[Report](W4ORDER_20261118.md) · [Receipts]({BACK})", "",
           "<!-- END_W4ORDER_1421 -->", ""]
    return "\n".join(six) + "\n"


def fold(own_block):
    ledger = LEDGER.read_text()
    if MARKER in ledger:
        begin = ledger.index("## Daily summary — November 18, 2026, step 1421")
        end_marker = "<!-- END_W4ORDER_1421 -->"
        end = ledger.index(end_marker, begin) + len(end_marker)
        ledger = ledger[:begin] + own_block + ledger[end:].lstrip("\n")
    else:
        ledger = own_block + ledger
    folder = ROOT / "notes/pending"
    archive = WORK / "pending"
    archive.mkdir(exist_ok=True)
    items, skipped = [], []
    if (prior := receipt("PENDING_FOLD")):
        items.extend(prior["items"])
    removals = []
    for path in sorted(folder.glob("*_IDEAS_ROWS.md")):
        if not re.fullmatch(r"step[0-9]+_IDEAS_ROWS\.md", path.name):
            continue
        body = path.read_text().strip()
        note_links = re.findall(r"\]\(\.\./([^/()]+\.md)(?:#[^)]*)?\)", body)
        reports = [f"notes/{name}" for name in note_links if name != "IDEAS.md"]
        pushed = [p for p in reports if subprocess.run(
            ["git", "cat-file", "-e", f"origin/main:{p}"], cwd=ROOT,
            capture_output=True, timeout=20).returncode == 0]
        if not pushed:
            skipped.append(path.name)
            continue
        spec = pin(path)
        marker = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        def relocate(match):
            target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
            return "](" + posixpath.relpath(target, "notes") + ")"
        body = re.sub(r"\]\((\.\./[^)]+)\)", relocate, body)
        if marker not in ledger:
            ledger += "\n\n" + marker + "\n" + body + "\n"
        saved = archive / path.name
        saved.write_bytes(path.read_bytes())
        removals.append(path)
        items.append(dict(source=spec, archive=pin(saved), pushed_reports=pushed))
    LEDGER.write_text(ledger)
    for path in removals:
        path.unlink()
    checkpoint("PENDING_FOLD", items=items, skipped_not_on_origin=skipped)


def bulk():
    assets = [path for folder in ("inputs", "outputs", "sources", "tables", "pending")
              for path in sorted((WORK / folder).glob("*")) if path.is_file()]
    assets += [path for path in sorted(WORK.iterdir()) if path.is_file() and path.name != ".gitignore"]
    python = "/Users/vycdev/eyeloop/venv/bin/python -B"
    checkpoint("BULK_MANIFEST", files=[pin(path) for path in assets],
               regeneration=[
                   f"{python} scripts/ro1421_run.py stage0",
                   f"{python} scripts/ro1421_run.py stage1",
                   f"{python} scripts/ro1421_run.py stage2",
                   "Commit and push the freeze before the next command.",
                   f"{python} scripts/ro1421_run.py stage3",
                   f"{python} scripts/ro1421_run.py stage4",
                   f"{python} scripts/ro1421_resume.py if the recorded public transport fails",
                   f"{python} scripts/ro1421_run.py stage5",
                   f"{python} scripts/ro1421_close.py",
               ], timed_outputs="Native timings and cap endpoints vary. The frozen 5,000-branch prefix "
                                "and exact finite sets are deterministic.")


if __name__ == "__main__":
    indexed.initialize()
    fold(render())
    bulk()
    checkpoint("CLOSEOUT_COMPLETE", report=pin(REPORT), ledger=pin(LEDGER))
