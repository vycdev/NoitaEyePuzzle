"""Publish the compact W4 practice result and fold completed lane handoffs."""
import json
import re
import sys

from w4x1414_common import HARD, OUT, ROOT, WORK, before, checkpoint, load, pin

NOTE = ROOT / "notes/W4EXACT_20261118.md"
MODEL = "W4, 29 cards, unknown names and move rows, supplied readers"
MARKER = "<!-- BEGIN_W4EXACT_1414 -->"
MAP = ROOT / "data/research-map.json"
IDEAS = ROOT / "notes/IDEAS.md"
README = ROOT / "README.md"
RULES = ("R2", "R0_guard")
NAMES = {"R2": "R2", "R0_guard": "R0 + guard"}


def cells(value):
    return "—" if value is None or value == -1 else str(value)


def score(result):
    return cells(result["correct"] if result else None)


def row_line(row):
    plant = row["path"]
    first = row["first_certificate_seconds"]
    return (f"|{row['case']}|{row['known_percent']}% / {row['budget']} s|{row['certificates']}|"
            f"{cells(row['best_correct'])}|{score(row['selections']['R2'])}/{score(row['selections']['R0_guard'])}|"
            f"{f'{first:.2f}' if first is not None else '—'}|"
            f"{cells(plant['planted_expanded_depth'])}/{cells(plant['planted_expanded_emissions'])}|"
            f"{cells(plant['queue_rank'])}|{cells(plant['evicted_depth'])}|{row['nodes_per_second']:.1f}|")


def handoff(rule):
    name = NAMES[rule]
    (OUT / "HANDOFF.md").write_text(f"""# Fresh W4 50% practice gate for lane 3

The revealed development panel cleared the 3-of-4 requirement under {name}. Queue a separate fresh sealed test with the pinned step 1414 decoder and selector. See [build](STAGE1.json), [settings and grading](PLANT_FREEZE.json), [exactness controls](STAGE1_TOY.json) and [development results](STAGE3.json).

- Use the 29-card W4 law with identity for letter 0, at most four moved positions per other move, the existing reader constraint and readers floor(29x/27). Reset the deck between messages. Use the nine existing message lengths, with floor(length/2) characters supplied per prefix, 511 of 1,027 in total. Start with unknown initial names and unknown nonstructural moves. Turn off planted-path tracking.
- Freeze generator rules, new source and seed commitments, input framing, decoder and data hashes, the 20,000-state/256 MiB beam, the frequent-letter branch order, and {name} before generating cases. Use the four verified 1394 score tables and −2.46 floor. If using guarded R0, retain the 1404 language-specific worst-message thresholds. Allow 3,600 awake seconds per case including the matched null, and at most two workers.
- Draw two English and two Finnish practice plants from four new works after checking provider and title aliases against prior work, including the step 1404 and 1412 reservation registers. Use the 1321 W4 generator, with an independent matched shuffled-text control in the same key and framing law. Independently verify all planted keys before releasing solver packets.
- Separate answers from the worker inputs. Hash and seal all four outputs and the null endpoint before revealing answers. Require at least three plants with at least 1,007 correct characters, exact re-encryption of all nine messages under the selected legal key, and ciphertext equivalence for every differing character. Require the null to produce no readable text.

Step 1414 supplied the development result and this specification. Lane 3 owns any future generation, sealing and submission.
""")


def outcomes():
    pilot = load(OUT / "STAGE2.json")
    main = load(OUT / "STAGE3.json")
    rows = pilot["rows"] + main["rows"]
    decisions = main.get("rungs", {})
    winners = [rule for rule in RULES if decisions.get("50", {}).get(rule, {}).get("success")]
    success = winners[0] if winners else None
    readable = any(row["case"] != "null" and (row["best_correct"] or 0) >= 1007 for row in rows)
    null = next((row for row in main["rows"] if row["case"] == "null"), None)
    return pilot, main, rows, decisions, success, readable, null


def summarize(pilot, main, decisions, success, null):
    if main["status"] != "COMPLETE":
        return (f"The two 75% pilots produced {sum(row['certificates'] for row in pilot['rows'])} certified texts. "
                "The required pilot condition stopped the main 75% and 50% tests and the new null run.")
    summaries = []
    for pct in (75, 50):
        r2, r0 = (len(decisions[str(pct)][rule]["passing"]) for rule in RULES)
        summaries.append(f"At {pct}%, R2 passed {r2}/4 and guarded R0 passed {r0}/4.")
    null_state = ("The 50% shuffle stayed unreadable." if null["null_unreadable"] else
                  "The 50% shuffle reached the readability floor.")
    title = "W4 reached the 50% development benchmark." if success else "W4 fell short of the 50% development benchmark."
    return " ".join((title, *summaries, null_state))


def close_note():
    before("STAGE4_START")
    pilot, main, rows, decisions, success, readable, null = outcomes()
    prefix = load(OUT / "STAGE1_PREFIX.json")
    if success:
        handoff(success)
        next_task = "Run the fresh sealed W4 50% gate with the frozen decoder and the selector specified in the lane 3 handoff."
    else:
        next_task = ("Index the compressed W4 rows by moved position and destination, then compare equal branch prefixes "
                     "and planted-path progress on the two half-known practice cases.")
    statement = summarize(pilot, main, decisions, success, null)
    lead = ("Readable synthetic text appeared in the blank-start search." if readable else
            "The supplied-row control recovered readable synthetic text.")
    known50 = "511/1,027"
    known75 = "766/1,027"
    quant = "600 s pilots, 1,200 s at 75%, 3,600 s at 50%, 1,800 s null"
    if main["status"] != "COMPLETE":
        quant = "600 s/case at the 75% pilot; main stopped"
    row = f"|2026-11-18 / 1414|{MODEL}|75% ({known75}) and 50% ({known50})|{statement}|{quant}|"
    main_table = "\n".join(row_line(record) for record in rows)
    rate = prefix["nodes_per_second"]
    timings = []
    for record in pilot["rows"]:
        path = record["path"]
        elapsed = record["seconds"]
        timings.append(f"{record['case']} spent {path['propagation_seconds']/elapsed:.1%} on constraints "
                       f"and {path['partial_seconds']/elapsed:.1%} tracing and scoring partial text.")
    null_text = (
        f"The 50% null produced {null['certificates']} certified texts and {null['old4_floor_hits']} "
        f"at the −2.46 floor. Its 1,027/1,027 measures agreement with the shuffled answer. Both rules {'abstained' if all(null['selections'][r] is None for r in RULES) else 'were evaluated'}."
        if null else "The new null was unrun under the pilot stop rule."
    )
    skipped = f" Dropped for time {main['dropped']}." if main.get("dropped") else ""
    diagn = ""
    fi1_audit = OUT / "FI1_R2_AUDIT.json"
    if fi1_audit.is_file():
        fi1 = load(fi1_audit)
        diagn = (
            " At 50%, fi0 and en1 spent 98.4% and 95.8% of their time on constraints and kept the planted paths queued. "
            f"Finnish case 1 was exact under guarded R0. The R2 consensus candidate scored {fi1['old4']:.3f} "
            f"on four-grams and differed from another top candidate in {fi1['max_hamming']} characters. "
            "[Finnish score audit](../results/w4exact_1414_20261118/FI1_R2_AUDIT.json)"
        )
    disk = load(OUT / "START.json")["initial_free_bytes"] / 2**30
    close = (
        "# W4EXACT · step 1414\n\n"
        f"**{lead} {statement}**\n\n"
        "The 221,474 moves match step 1321 in order and content. With W4 disabled, the first 5,000 L1249 branches "
        f"match the frozen build byte for byte at {rate['copy']:.1f} versus {rate['frozen']:.1f} nodes/s. "
        "The seven-card oracle matches all seven legal keys and five texts after 544,320 brute-force trials. "
        "With the true move rows and 50% known, English recovered 1,027/1,027 in 0.34 s and the wrong prefix was UNSAT. "
        "The four practice plants and shuffle were frozen before decoding, and their planted keys independently "
        "reproduced all nine messages. English and Finnish case 1 also regenerated from their original sources and seeds. "
        "[Pins](../results/w4exact_1414_20261118/STAGE0.json) · [Checks](../results/w4exact_1414_20261118/STAGE1.json) · "
        "[Freeze](../results/w4exact_1414_20261118/PLANT_FREEZE.json)\n\n"
        "|Case|Known / cap|Texts|Best /1027|R2 / R0+guard|First cert s|Planted depth / emissions|Queue rank|Evicted depth|Nodes/s|\n"
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        f"{main_table}\n\n"
        "Depth counts binary choices and emissions count physically traced known characters along expanded planted branches. "
        "Queue rank is from the last selection boundary. Step 1379 reached nine emissions on each 75% call. "
        + " ".join(timings) + f" {null_text}{skipped}{diagn}\n\n"
        "A certificate supplies a legal key and full exact re-encryption. Each selected text and each best-accuracy "
        "certificate was independently replayed. Any reported residual is ciphertext-equivalent because the planted "
        "and alternate legal key/text pairs produce the same nine ciphertexts. Best certificate accuracy uses the "
        "revealed answer. The practice results give no fresh-gate credit. "
        "[Pilot](../results/w4exact_1414_20261118/STAGE2.json) · [Main](../results/w4exact_1414_20261118/STAGE3.json)"
        + (" · [Handoff](../results/w4exact_1414_20261118/HANDOFF.md)" if success else "") + "\n\n"
        f"Started 2026-11-18 10:08:23 UTC with {disk:.2f} GiB free and a four-hour measured awake limit. "
        "An initial tracked-filename listing was broader than the later exact-path allowlist. "
        "The run accessed revealed synthetic practice data and compact pins. "
        "The grader adapter restored a missing frozen guard default and reused the native endpoint files.\n\n"
        f"NEXT: {next_task}\n"
    )
    NOTE.write_text(close)
    five = [
        "We widened the practice puzzle so that each move could touch any four cards.",
        "The wider program found the same keys and text as an exhaustive check of a seven-card puzzle.",
        lead,
        ("The shuffled practice message stayed unreadable." if null and null["null_unreadable"] else
         "The pilot stop rule left the final searches and shuffle unfinished." if null is None else
         "The shuffled practice message reached the language score cutoff."),
        ("Next we will test the method on new practice messages with the answers sealed." if success else
         "Next we will make the move checks faster so the search can reach more guesses."),
    ]
    audit = load(OUT / "STAGE1_TOY.json")
    ideas = (
        "## Daily summary — November 18, 2026, step 1414\n\n"
        + "\n".join(five) + "\n\n" + MARKER + "\n## Step 1414 — W4EXACT\n\n"
        "|Tier 1 ID|Hypothesis and test|Result|\n|---|---|---|\n"
        f"|1414-EXACT|Catalogue widening preserves exact search and certification.|PASS. "
        f"221,474 moves, 5,000 matched L1249 records, {audit['keys']} toy keys, {audit['texts']} texts, "
        "and an exact supplied-row result with a rejected wrong prefix.|\n"
        f"|1414-PILOT|The fast full W4 catalogue improves 75% practice search.|{pilot['status']}. "
        "Scores and planted paths are in the stage receipt.|\n"
        f"|1414-MAIN|Blank W4 move rows and unknown names are recoverable at 75% and 50%.|{statement}|\n\n"
        "|Date / step|Model and settings|Known|Development result|Budget|\n|---|---|---|---|---|\n"
        + row + "\n\n[Report](W4EXACT_20261118.md) · [Receipts](../results/w4exact_1414_20261118/)\n\n"
        "<!-- END_W4EXACT_1414 -->\n\n"
    )
    checkpoint("RESULT_SUMMARY", statement=statement, tracked_number=row,
               next_task=next_task, readable_blank_start=readable, fresh_handoff=success,
               daily_summary=five, ledger_block=ideas)


def relative_notes_links(body):
    def normalize(match):
        path = match.group(1)
        if path.startswith("notes/"):
            return "](" + path.removeprefix("notes/") + ")"
        if (ROOT / "notes" / path.split("#", 1)[0]).is_file():
            return "](" + path + ")"
        return match.group()
    return re.sub(r"\]\(\.\./([^)]*)\)", normalize, body)


def fold_and_map():
    result = load(OUT / "RESULT_SUMMARY.json")
    ledger = IDEAS.read_text()
    readme = README.read_text()
    data = load(MAP)
    fold_path = OUT / "PENDING_FOLD.json"
    previous = load(fold_path)["items"] if fold_path.exists() else []
    archive = WORK / "pending"
    archive.mkdir(exist_ok=True)
    node = next(n for n in data["nodes"] if n["id"] == "tc-k0-unpowered-1234")
    linked = {"1405": "notes/MOVE83B_20261118.md", "1406": "notes/BANKBUILD2_20261118.md",
              "1415": "notes/BANKEXACT_20261118.md"}
    if MARKER not in ledger:
        ledger = result["ledger_block"] + ledger
    if MARKER not in readme:
        title = f"{MARKER}\n**W4 practice search, step 1414.** {result['statement']} [Report](notes/W4EXACT_20261118.md)\n<!-- END_W4EXACT_1414 -->\n\n"
        readme = readme.replace("# Noita Eye Messages\n\n", "# Noita Eye Messages\n\n" + title, 1)
        delimiter = "|---|---|---|---|---|\n"
        readme = readme.replace(delimiter, delimiter + result["tracked_number"] + "\n", 1)
    summary = "Step 1414 W4EXACT. " + result["statement"]
    if not any("Step 1414 W4EXACT." in item["summary"] for item in data["history"]):
        data["history"].insert(0, dict(date="2026-11-18", summary=summary))
    if not any(item["path"] == note_path() for item in node["evidence"]):
        node["observed"] += " " + summary
        node["evidence"].append(dict(path=note_path(), label="W4EXACT 1414 practice recovery"))
    folded = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        match = re.match(r"step(\d+)_IDEAS_ROWS\.md$", path.name)
        step = match[1] if match else path.stem
        if step in {"1410", "1413"}:
            continue
        spec = pin(path)
        saved = archive / (path.stem + "_" + spec["sha256"][:12] + ".md")
        saved.write_bytes(path.read_bytes())
        body = path.read_text().strip()
        marker = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        if marker not in ledger:
            ledger += "\n\n" + marker + "\n" + relative_notes_links(body) + "\n"
        first = next((paragraph for paragraph in body.split("\n\n")
                      if paragraph and not paragraph.startswith(("#", "|", "["))), "")
        paragraph = " ".join(first.split()) if first else f"Step {step} has a completed research ledger entry."
        paragraph = paragraph.replace("; ", ". ")
        link = linked.get(step, "notes/IDEAS.md")
        marker = f"<!-- FOLDED_W4EXACT_{path.stem} -->"
        if marker not in readme:
            readme = readme.replace("<!-- END_W4EXACT_1414 -->",
                                    f"- {paragraph} [Report]({link}) {marker}\n<!-- END_W4EXACT_1414 -->", 1)
        summary = f"Shared pending step {step} folded. {paragraph}"
        if not any(item["summary"].startswith(f"Shared pending step {step} folded.") for item in data["history"]):
            data["history"].insert(0, dict(date="2026-11-18", summary=summary))
        if link != "notes/IDEAS.md" and not any(item["path"] == link for item in node["evidence"]):
            node["evidence"].append(dict(path=link, label=f"Step {step} folded handoff"))
        folded.append((path, dict(spec=spec, archive=pin(saved), report=link)))
    IDEAS.write_text(ledger)
    README.write_text(readme)
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    for path, _ in folded:
        path.unlink()
    checkpoint("PENDING_FOLD", items=previous + [spec for _, spec in folded],
               untouched_running_steps=[1410, 1413])


def note_path():
    return str(NOTE.relative_to(ROOT))


def close():
    close_note()
    fold_and_map()
    entries = [pin(path) for path in sorted((WORK / "outputs").iterdir()) if path.is_file()]
    checkpoint("BULK_MANIFEST", files=entries,
               reproduction_scope="Use a disposable checkout with the allowlisted upstream assets and no step 1414 output.",
               reproduction=[
        "~/eyeloop/venv/bin/python -B -c 'import sys; sys.path.insert(0, \"scripts\"); from w4x1414_common import *; start = OUT / \"START.json\"; assert not start.exists(); write(start, dict(start_utc=utc(), start_awake=awake(), initial_free_bytes=free_disk(), hard_awake_seconds=HARD, max_workers=2, python=sys.executable))'",
        "~/eyeloop/venv/bin/python -B scripts/w4x1414_setup.py stage0",
        "~/eyeloop/venv/bin/python -B scripts/w4x1414_setup.py stage1",
        "~/eyeloop/venv/bin/python -B scripts/w4x1414_run.py freeze",
        "Commit the decoder and practice freeze before decoding.",
        "~/eyeloop/venv/bin/python -B -c 'import sys; sys.path.insert(0, \"scripts\"); from w4x1414_grading import runner; runner.pilot()'",
        "~/eyeloop/venv/bin/python -B scripts/w4x1414_grading.py main if the pilot passes",
    ], dependencies=["macOS Apple Silicon clang++", "Python 3.12", "NumPy",
                     "step 1393 binary and source", "pinned 1394 tables",
                     "open 1321/1377 practice inputs and public source files"])
    checkpoint("STAGE4", status="PASS", report=pin(NOTE), ledger=pin(IDEAS), hard_awake_seconds=HARD)


if __name__ == "__main__":
    {"close": close, "fold": fold_and_map}[sys.argv[1]]()
