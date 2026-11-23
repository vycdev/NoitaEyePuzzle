"""Summarize step 1665, retain the local frontier, and fold pending ledger rows."""

from datetime import datetime
import json
import posixpath
import re

from sp1665_run import OUT, ROOT, TAGS, WORK, awake, checkpoint, pin, read, setup, write

DATE = "2026-11-23"
NOTE = ROOT / "notes/SPLIT43_20261123.md"
LINKS = "../results/split43_1665_20261123/"


def run_rows():
    rows = {}
    for tag in TAGS:
        result = read(OUT / f"RUN_{tag}.json")
        rows[tag] = result or dict(status="SKIPPED", input=tag)
    return rows


def retention():
    # Remove only local compiler/cache residue. Packets, formula roots, sealed
    # outputs, and the exact cube frontier stay in the ignored work directory.
    temp = WORK / "tmp"
    for path in temp.rglob("*"):
        if path.is_file() and path.stat().st_size > 2**30:
            path.unlink()
    files = [pin(path) for path in sorted(WORK.iterdir()) if path.is_file()]
    return dict(directory=str(WORK.relative_to(ROOT)), files=files,
                bytes=sum(file["bytes"] for file in files),
                state="Frozen sources and inputs, plus JSON snapshots with open pieces and any replay key. "
                      "CaDiCaL learned clauses were kept live within a search and were not saved to disk.")


def projection(pilot):
    result = pilot.get("projected_total_s")
    rates = pilot.get("initial_and_late_closed_per_minute", [])
    detail = (f" Whole pieces closed at {rates[0]:.3f} per minute after partitioning "
              f"and {rates[1]:.3f} per minute in the second half." if len(rates) == 2 else "")
    if result is None:
        return ("The measured closure rate gave no finite completion estimate." + detail if pilot.get("end") else
                "No 43-card closure-time projection was measured.")
    return f"The pilot projected {result:,.1f} awake seconds to the recorded outcome." + detail


def proposal(rows, pilot, qualified):
    path = OUT / "LONG_JOB_PROPOSAL.md"
    if qualified:
        return "Freeze and run a sealed 43-card hidden-letter practice panel with matched shuffles."
    if rows[TAGS[1]]["status"] == "SKIPPED":
        target, cap = TAGS[0], 4 * 3600
        next_task = "Continue the saved 37-card anchor pieces under a separately frozen one-worker budget."
    else:
        target, cap = TAGS[1], 6 * 3600
        next_task = "Continue the saved 43-card Finnish pieces under a separately frozen one-worker budget."
    if rows[TAGS[1]]["status"] == "READ":
        target, cap = TAGS[2], 4 * 3600
        next_task = "Investigate the 960-letter matched shuffle under a separately frozen one-worker budget."
    row = rows[target]
    if not row.get("leaf_open") and target == TAGS[0]:
        target, cap, row = TAGS[1], 6 * 3600, rows[TAGS[1]]
        next_task = "Test the frozen 43-card Finnish split in a separately authorized one-worker run."
    content = [
        "# Unsubmitted one-worker proposal · step 1665", "",
        f"Use the pinned {target} practice packet and unchanged L1249 formula on one worker for at most "
        f"{cap:,} measured awake seconds, subject to separate lane 3 direction.",
        f"The proposed bound is a job ceiling. {projection(pilot)}", "",
        f"The recorded {row['input']} search ended with {row.get('root_closed', 0)} whole pieces closed "
        f"and {row.get('leaf_open', 0)} terminal pieces open. "
        "Use the sealed snapshot to identify surviving assumptions. A fresh solver must rebuild the "
        "stock formula and recompute its learned clauses. Use terminal assumptions only for the same "
        "packet and never carry blocks for failed endings into the shuffle.", "",
        "Check the exact partition on tiny puzzles before a resumed launch. Seal the first legal all-nine "
        "replay and grade it against 1,026 of 1,027. A qualifying 43-card result requires the frozen "
        "matched shuffle to stay silent in its own run.", "",
        "This proposal was recorded locally and was not submitted.", "",
    ]
    path.write_text("\n".join(content))
    return next_task


def counts(stage):
    cases = stage.get("cases", [])
    return (len(cases), *(sum(row[field] for row in cases) for field in
                           ("literal_candidates", "prefix_keys", "replayable_keys", "distinct_texts")))


def reading(row):
    grade = row.get("grade")
    if not grade or "correct" not in grade:
        return "—"
    return f"{grade['correct']:,}/1,027 ({grade['hidden_correct']}/{grade['hidden']} hidden)"


def pieces(row, prefix):
    if prefix + "_closed" not in row:
        return "—"
    return " / ".join(str(row[prefix + "_" + state]) for state in ("closed", "open", "solved"))


def timing_fields(row):
    timing = row.get("timing")
    if timing is None:
        return "—", "—"
    return (f"{timing['awake_seconds']:,.2f} / {timing['cpu_seconds']:,.2f}",
            f"{timing['peak_rss_bytes']/2**30:.3f}")


def report(rows, start, preflight, tiny, pilot, retained):
    _, plant, _, optional, _ = (rows[tag] for tag in TAGS)
    reads = [row["input"] for row in (plant, optional) if row["status"] == "READ"]
    if reads:
        opening = "The frozen split read the opened 43-card Finnish practice text at " + (
            "960 and 899 supplied letters." if len(reads) > 1 else "960 supplied letters.")
    elif plant["status"] == "SKIPPED":
        opening = "The 43-card question remained untested because the 37-card anchor did not qualify."
    else:
        opening = "The frozen split produced no qualifying 43-card Finnish practice read."
    n, candidates, keys, replayable, texts = counts(tiny)
    forced = sum(row["forced_resplit"]["resplits"] for row in tiny.get("cases", []))
    small = (f"Across {n} tiny cases, literal enumeration checked {candidates:,} assignments and found "
             f"{keys:,} legal prefix keys, of which {replayable:,} replayed a full text. There were "
             f"{texts:,} distinct texts summed across the cases. Eager SAT and "
             f"both split schedules agreed, including {forced} forced re-splits and empty pieces.")
    if not n:
        small = "The tiny exactness suite did not produce a passing receipt."
    lines = [
        "# Splitting the L1249 Finnish prefix · step 1665 · November 23, 2026", "",
        f"**{opening}** This was an opened synthetic feasibility check with zero recovery-gate credit. "
        f"[Tracked row]({LINKS}TRACKED_ROW.json)", "",
        "The archive pins matched step 1607. The planted key satisfied the stock prefix formula and "
        "replayed nine messages in both directions. A legal one-row change affected the replay and "
        f"the prefix solver refuted it. {small} [Preflight]({LINKS}STAGE0.json) · [Exactness]({LINKS}STAGE1.json)", "",
        "| Input or check | Outcome | Letters correct | Awake / CPU seconds | Peak GiB | Root pieces closed / open / solved | Terminal pieces closed / open / solved |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for label, row in [("43-card supplied-key control", preflight), ("Tiny exactness", tiny), *rows.items()]:
        measured, peak = timing_fields(row)
        source = {"43-card supplied-key control": "STAGE0", "Tiny exactness": "STAGE1"}.get(label, "RUN_" + label)
        if (OUT / f"{source}.json").exists():
            label = f"[{label}]({LINKS}{source}.json)"
        lines.append(f"| {label} | {row.get('status', 'SKIPPED')} | {reading(row)} | {measured} | "
                     f"{peak} | {pieces(row, 'root')} | {pieces(row, 'leaf')} |")
    overrun = (pilot.get("end") or {}).get("elapsed", 0) - 900
    pilot_details = []
    if "prefix_models" in plant:
        pilot_details.append(f"The 43-card pilot checked {plant['sat']['conflicts']:,} conflicts "
                             f"and found {plant['prefix_models']:,} prefix keys.")
    if overrun > 0 and pilot.get("status") == "STOP":
        pilot_details.append(f"The pilot decision was recorded {overrun:.2f} seconds after the "
                             "900-second deadline when the bounded solver call returned.")
    lines += [
        "",
        "The stock formula fixes the advance at +1. The split used move-type selectors and moved-site "
        "flags on frequently supplied letters. It ranked pieces by propagation, re-split stalled "
        "pieces once, and shared learned clauses within each input. Survivor totals include only "
        "unresolved pieces. Root counts roll up negative descendants. Terminal counts include all "
        f"leaves, including propagation closures. {projection(pilot)} [Freeze]({LINKS}FREEZE.json) · "
        f"[Pilot decision]({LINKS}STAGE2B.json)", "",
        *([" ".join(pilot_details), ""] if pilot_details else []),
        "The first preflight invocation stopped before building the formula because the crop arguments "
        "were reversed. The first anchor invocation stopped at an input assertion because the archive "
        "explicitly supplies the compulsory identity row. Both harness fixes preceded timed prefix "
        "search, and the corrected freeze was committed before dispatch.", "",
        f"Started at {datetime.fromisoformat(start['start_utc']):%H:%M:%S} UTC with a four-hour awake cap "
        f"and one worker per run. Retained {retained['bytes']/2**20:.2f} MiB of pinned inputs, "
        "protocol, snapshots and any keys under `generated/split43_1665/` for continuation and replay. "
        f"[Start]({LINKS}START.json) · [Retention]({LINKS}RETENTION.json)", "",
    ]
    if (OUT / "LONG_JOB_PROPOSAL.md").exists():
        lines += [f"The one-worker continuation proposal stayed local. [Proposal]({LINKS}LONG_JOB_PROPOSAL.md)", ""]
    NOTE.write_text("\n".join(lines))
    return opening


def fold():
    ideas = ROOT / "notes/IDEAS.md"
    text = ideas.read_text()
    folded = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        snippet = path.read_text().strip()
        marker = f"<!-- Folded {path.name} sha256:{spec['sha256']} -->"
        if marker not in text:
            def relocate(match):
                target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
                return "](" + posixpath.relpath(target, "notes") + ")"
            material = re.sub(r"\]\((\.\.?/[^)]+)\)", relocate, snippet)
            text = text.rstrip() + f"\n\n{marker}\n{material}\n"
        first = next((line.strip() for line in snippet.splitlines()
                      if line and line[0].isalpha()), "")
        folded.append(dict(spec=spec, summary=first, step=path.name.split("_")[0].removeprefix("step")))
    return ideas, text, folded


def ledger(rows, tiny, opening, next_task):
    ideas, text, folded = fold()
    anchor, plant, shuffle, _, _ = (rows[tag] for tag in TAGS)
    n, _, keys, _, _ = counts(tiny)
    anchor_sentence = ("The 37-card practice run recovered the ending and reproduced all nine messages."
                       if anchor["status"] == "READ" else
                       "The 37-card practice run did not recover a qualifying ending within its allowance.")
    shuffle_sentence = {
        "SKIPPED": "The matched shuffled messages stayed outside the search under the pilot rule.",
        "PREFIX_EXHAUSTED": "The search ruled out every key for the shuffled messages.",
        "TIME_CAP": "The shuffled messages reached their time limit without producing a reading.",
        "SHUFFLE_REPLAY": "The shuffled messages produced a legal reading and the comparison failed.",
    }.get(shuffle["status"], "The shuffled-message check did not finish normally.")
    summary = [
        f"The split matched an exhaustive check of {keys:,} legal keys across {n} small practice puzzles.",
        anchor_sentence, opening, shuffle_sentence,
        "The next task is to " + next_task[0].lower() + next_task[1:],
    ]
    def display(row):
        timing = row.get("timing")
        return row["status"] + (f" in {timing['awake_seconds']:,.2f} s" if timing else "")

    section = [
        f"## Daily summary — November 23, 2026 UTC, step 1665", "", *summary, "",
        "## Step 1665 · SPLIT43", "",
        "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
        f"| 1665-SPLIT43-EXACT | Compare the stock, split and literal practice key sets. | "
        f"{tiny.get('status', 'SKIPPED')}. {n} tiny cases and {keys:,} legal prefix keys. |",
        f"| 1665-SPLIT43-ANCHOR | Recover the hidden ending of the 37-card Finnish anchor. | {display(anchor)}. |",
        f"| 1665-SPLIT43-PILOT | Read beyond 37 cards or project closure within 5,400 seconds. | "
        f"{display(plant)}. |",
        f"| 1665-SPLIT43-SHUFFLE | Check the matched shuffle after a passing pilot. | "
        f"{display(shuffle)}. Zero recovery-gate credit. |", "",
        f"[Report]({NOTE.name}) · [Tracked row]({LINKS}TRACKED_ROW.json)", "", "",
    ]
    mark = "## Step 1665 · SPLIT43"
    if mark not in text:
        text = "\n".join(section) + text
    ideas.write_text(text)

    path = ROOT / "data/research-map.json"
    source = path.read_text()
    data = json.loads(source)
    history = data["history"]
    entries = [dict(date=DATE, summary=f"Step 1665 SPLIT43. {opening} {anchor_sentence} {shuffle_sentence}")]
    entries.extend(dict(date=DATE, summary=f"Step {item['step']}. {item['summary']}")
                   for item in reversed(folded) if item["summary"])
    def step_number(entry):
        match = re.match(r"Step (\d+)\b", entry["summary"])
        return match[1] if match else None

    known = {step_number(entry) for entry in history}
    new = [entry for entry in entries if step_number(entry) not in known]
    if new:
        block = "".join("\n".join("    " + line for line in json.dumps(item, indent=2).splitlines()) + ",\n"
                        for item in new)
        where = '  "history": [\n'
        assert source.count(where) == 1
        source = source.replace(where, where + block, 1)
    old_note = '          "path": "notes/HIDDEN43FI_20261122.md"\n        }'
    new_note = '          "path": "notes/SPLIT43_20261123.md"'
    if new_note not in source:
        assert source.count(old_note) == 1
        source = source.replace(old_note, old_note + ',\n        {\n'
                                '          "label": "Step 1665 L1249 Finnish prefix split",\n' + new_note +
                                '\n        }', 1)
    json.loads(source)
    path.write_text(source)
    for item in folded:
        (ROOT / item["spec"]["path"]).unlink()
    return [item["spec"] for item in folded]


def main():
    setup(WORK / "tmp")
    rows = run_rows()
    start, preflight, tiny, pilot, stage3 = (read(OUT / f"{tag}.json") or {} for tag in
                                            ("START", "STAGE0", "STAGE1", "STAGE2B", "STAGE3"))
    assert awake() - start["start_awake"] < start["hard_awake_seconds"]
    checkpoint("STAGE4_START", status="RUNNING")
    retained = retention()
    write(OUT / "RETENTION.json", retained)
    qualified = stage3.get("status") == "PASS"
    next_task = proposal(rows, pilot, qualified)
    plant, shuffle = rows[TAGS[1]], rows[TAGS[2]]
    tracked = dict(date=DATE, step=1665, solver="Stock E+P with answer-blind move type and moved-site splits",
                   version="L1249", readers="floor", cards=43, letters_supplied=960,
                   result=plant["status"], anchor=rows[TAGS[0]]["status"], shuffle=shuffle["status"],
                   qualified=qualified, correctness=plant.get("grade"), main_awake_budget_s=5400,
                   pilot_awake_budget_s=900, shuffle_awake_budget_s=1800, measured=plant.get("timing"),
                   pieces={k: plant.get(k) for k in ("root_closed", "root_open", "leaf_closed", "leaf_open")},
                   pilot_decision=pilot.get("reason"), projected_total_s=pilot.get("projected_total_s"),
                   equivalence_required=True, opened_practice=True, recovery_gate_credit=0)
    write(OUT / "TRACKED_ROW.json", tracked)
    opening = report(rows, start, preflight, tiny, pilot, retained)
    folded = ledger(rows, tiny, opening, next_task)
    previous = (read(OUT / "CLOSEOUT.json") or {}).get("folded", [])
    merged = {spec["path"]: spec for spec in [*previous, *folded]}
    checkpoint("CLOSEOUT", status="RECORDED", folded=list(merged.values()),
               results={tag: rows[tag]["status"] for tag in TAGS},
               tracked=pin(OUT / "TRACKED_ROW.json"), retention=pin(OUT / "RETENTION.json"), next=next_task)
    print("NEXT:", next_task)


if __name__ == "__main__":
    main()
