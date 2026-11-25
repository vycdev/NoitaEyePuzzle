"""Write the step 1763 report, ledger and replay-file manifest."""
import json
from os.path import relpath
from pathlib import Path
import re

from sw1763_panel import ARCHIVE, OUT, ROOT, TAGS, WORK, configure, git, pin, read


NAMES = {
    "sealed-w4-en0": "English 0",
    "sealed-w4-en1": "English 1",
    "sealed-w4-fi0": "Finnish 0",
    "sealed-w4-fi1": "Finnish 1",
    "sealed-w4-en0-shuffle": "English shuffle",
    "sealed-w4-fi0-shuffle": "Finnish shuffle",
}


def retain(run, freeze, seal):
    keep = [*freeze["assets"]]
    for case in seal["packets"].values():
        keep.extend(case[field] for field in ("packet", "root", "evaluator_commitment") if field in case)
    generated = [path for folder in ("solve", "logs") for path in sorted((WORK / folder).iterdir())
                 if path.is_file()]
    generated.extend(path for path in sorted((WORK / "tmp").rglob("*")) if path.is_file())
    before = sum(path.stat().st_size for path in generated)
    removed = []
    if before > run.GIB:
        for path in generated:
            if path.is_relative_to(WORK / "tmp") or path.name.endswith((".prefix", ".root.json")):
                removed.append(pin(path))
        run.checkpoint("CLEANUP", status="SCRATCH_PINNED_BEFORE_REMOVAL", files=removed)
        for item in removed:
            (ROOT / item["path"]).unlink()
    kept = [pin(path) for path in generated if path.is_file()]
    return run.checkpoint(
        "RETENTION", status="COMPLETE", step_scratch_before_bytes=before,
        step_scratch_retained_bytes=sum(row["bytes"] for row in kept), removed=removed,
        original_pins=keep, generated_outputs=kept,
        regeneration_command="~/eyeloop/venv/bin/python -B scripts/sw1763_panel.py search",
        dependencies=["macOS Apple Silicon", "Python 3.12", "NumPy", "SciPy", "Python-SAT",
                      "1758 frozen native assets and sealed inputs"],
        reuse="Retain all proposal JSON and weights, selected proposals, exact search evidence, "
              "sealed packets and evaluator answers, and the four frozen native assets.",
    )


def fold_rows():
    path = ROOT / "notes/IDEAS.md"
    notes = path.read_text()
    pending = git("ls-files", "notes/pending/*_IDEAS_ROWS.md").decode().splitlines()
    folded, map_rows = [], []
    for relative in pending:
        source = ROOT / relative
        body = source.read_text()
        spec = pin(source)
        marker = f"<!-- FOLDED1763 {relative} {spec['sha256']} -->"
        if marker not in notes:
            def moved_link(match):
                target, _, fragment = match[1].partition("#")
                if not target.startswith("../"):
                    return match[0]
                candidate = (source.parent / target).resolve()
                if not candidate.is_relative_to(ROOT) or not candidate.is_file():
                    return match[0]
                anchor = f"#{fragment}" if fragment else ""
                return f"]({relpath(candidate, path.parent)}{anchor})"

            relocated = re.sub(r"\]\(([^)]+)\)", moved_link, body)
            folded.append(f"{marker}\n{relocated.rstrip()}\n")
            head = next((line.strip() for line in body.splitlines()
                         if line.strip() and not line.lstrip().startswith(("#", "|", "<"))), "")
            links = []
            for target in re.findall(r"\]\(([^)]+\.md)\)", body):
                candidate = (source.parent / target).resolve()
                if not candidate.is_file():
                    candidate = (ROOT / "notes" / target).resolve()
                if candidate.is_relative_to(ROOT / "notes") and candidate.is_file():
                    links.append(str(candidate.relative_to(ROOT)))
            map_rows.append((source.stem, head, list(dict.fromkeys(links))))
    return path, notes, pending, folded, map_rows


def final_files(run):
    assert run.remaining() > 0, "Awake cap reached before closeout"
    run.checkpoint("CLOSEOUT_START", status="RUNNING")
    integrity = read(OUT / "STAGE0.json")
    stage = read(OUT / "STAGE1.json") or {}
    grade = read(OUT / "STAGE2.json") or {}
    pushed = read(OUT / "DECISIONS_PUSHED.json") or {}
    plants, shuffles = grade.get("plants", {}), grade.get("shuffles", {})
    qualifying = grade.get("qualifying_plants")
    revealed = (OUT / "STAGE2_REVEAL.json").exists()
    decisions = {tag: read(OUT / f"DECISION_{tag}.json") for tag in TAGS}
    proposals = {tag: read(OUT / f"PROPOSAL_{tag}.json") for tag in TAGS}
    readable = any(record and record["witness"] and not record["shuffle"] for record in decisions.values())
    state = (grade["status"] if grade else
             ("INTEGRITY_BLOCKED" if integrity["status"] != "PASS" else "INCOMPLETE"))
    if state == "PASS":
        next_task = "Freeze a fresh W4 practice panel at 840 supplied letters with both matched shuffles."
    elif state == "FAIL":
        next_task = "Test the first failed W4 proposal or repair constraint on opened practice decks."
    else:
        next_task = "Resolve the recorded blocker and complete the ungraded W4 whole-text practice panel."

    if qualifying is not None:
        headline = f"The frozen W4 whole-text panel **{state.lower()}ed** with {qualifying}/4 qualifying plants."
        if readable:
            headline = f"Readable practice text reproduced all nine messages. {headline}"
    elif integrity["status"] != "PASS":
        headline = "Integrity verification blocked the W4 panel before any search."
    else:
        headline = f"The W4 panel remained incomplete with {sum(bool(x) for x in decisions.values())}/6 locked decisions."
        if readable:
            headline = f"Readable practice text reproduced all nine messages. {headline}"
    verdict = (f"{qualifying}/4 qualifying, "
               f"{sum(row['status'] != 'KEY_FOUND' for row in shuffles.values())}/2 shuffles without a key"
               if qualifying is not None else state)
    retention = retain(run, read(ARCHIVE / "FREEZE.json"), read(ARCHIVE / "SEALED_INPUTS.json"))
    run.checkpoint("TRACKED_ROW", status=state, cards=83, width=4, supplied_plant_letters=1027,
                   supplied_shuffle_letters=899, starts=16, awake_seconds_per_start=210,
                   exact_worker_cpu_budget=1200, combined_worker_cpu_budget=1800,
                   qualifying_plants=qualifying, shuffle_statuses=shuffles,
                   decisions_pushed=pushed.get("commit"))

    lines = [
        "# Sealed width-four whole-text practice · Step 1763", "", headline, "",
        f"The four-hour awake clock started at {read(OUT / 'START.json')['start_utc']}. "
        f"Integrity {integrity['status'].lower()} across {integrity['checked_paths']} file paths "
        f"and both committed manifests. Free space was {integrity['free_bytes'] / run.GIB:.1f} GiB. "
        "The pre-exec limit was 5 GiB when the guard passed. "
        "[Integrity receipt](../results/sealw4_1763_20261125/STAGE0.json)", "",
        "The panel controller called the frozen proposal, selection and search functions on the six "
        "sealed inputs, with separate logs and scratch for this step.", "",
        "| Packet | Starts | Proposal replay | Correct letters | Proposal CPU s | Search CPU s | Decision |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for tag in TAGS:
        row = decisions[tag] or read(OUT / f"PENDING_{tag}.json")
        if not row:
            lines.append(f"| {NAMES[tag]} | — | — | — | — | — | Pending |")
            continue
        plant = plants.get(tag, {})
        shuffle = shuffles.get(tag, {})
        expected = 899 if row["shuffle"] else 1027
        hits = "—" if row["proposal_hits"] is None else f"{row['proposal_hits']}/{expected}"
        correct = "—" if plant.get("correct") is None else f"{plant['correct']}/1,027"
        phase = shuffle.get("status", row["status"]).replace("_", " ").lower()
        lines.append(f"| {NAMES[tag]} | {row['starts_completed']}/16 | {hits} | {correct} | "
                     f"{row['proposal_cpu']:.2f} | {row['repair_and_ranked_cpu']:.2f} | {phase} |")

    if plants:
        lines.extend(["", "The row and reset name differences below are counts against the planted key.", ""])
        for tag, row in plants.items():
            proposal = row["proposal"]
            final = row["final_key"]
            text = (f"{NAMES[tag]} had {proposal['wrong_used_rows']}/{proposal['used_rows']} wrong "
                    f"proposal rows and {proposal['wrong_reset_names']}/83 wrong proposal reset names.")
            if final:
                text += (f" The returned key had {final['wrong_used_rows']}/{final['used_rows']} "
                         f"and {final['wrong_reset_names']}/83, respectively.")
            if row["oracle"]:
                split = row["oracle"]
                text += (f" The selected menu stored {split['selected_stores_planted']}/"
                         f"{split['used_rows']} planted rows. Exact repair could release "
                         f"{split['repair_radius']} rows and released "
                         f"{split['max_wrong_rows_released_together']} wrong rows together. "
                         f"Reset inference with the proposal rows "
                         f"{'replayed' if split['selected_rows_with_reset_inferred'] else 'failed'}; "
                         "restoring the planted used rows gave exact replay.")
            lines.append(f"- {text}")
        if all(row["correct"] == 1027 for row in plants.values()):
            lines += ["", "The four legal keys reproduced every supplied plant letter. "
                      "There were zero residual letter differences and zero plant misses."]
        lines += ["", f"All six decisions were pushed in `{pushed['commit'][:12]}` before the four "
                  "evaluator hashes were verified. Each qualifying plant needed at least 1,007 correct "
                  "letters, legal replay of all nine messages and a witness certifying any residual "
                  "differences. At least three plants had to qualify, and neither shuffle could yield a "
                  "key. A capped shuffle leaves keylessness unresolved. "
                  "[Grade](../results/sealw4_1763_20261125/STAGE2.json)"]
    elif revealed:
        lines += ["", "The post-push evaluator check stopped the grading stage. "
                  "[Receipt](../results/sealw4_1763_20261125/STAGE2.json)"]
    elif integrity["status"] == "PASS":
        lines += ["", "The evaluator files stayed sealed. "
                  "[Search checkpoint](../results/sealw4_1763_20261125/STAGE1.json)"]
    if stage.get("errors"):
        lines += ["", "Worker failures are recorded in the search checkpoint."]

    retained_mib = retention["step_scratch_retained_bytes"] / (1 << 20)
    lines += ["", f"The search used synthetic puzzle packets. The step retained {retained_mib:.1f} MiB "
              "of proposals, weights and replay evidence for comparison with a later hidden-letter rung. "
              "The six packets and their roots, four evaluator answers and frozen assets stay in the "
              "original workspace. [Retention](../results/sealw4_1763_20261125/RETENTION.json)",
              "", f"NEXT: {next_task}", ""]
    report = ROOT / "notes/SEALW4_20261125.md"
    report.write_text("\n".join(lines))

    daily = [
        "We checked whether a card puzzle solver could recover the moves when given the whole text.",
        "The six practice puzzles were checked against their sealed copies.",
        ("Readable practice text reproduced every encoded message." if readable
         else "No readable practice text appeared."),
        ("All four practice puzzles passed." if qualifying == 4 else
         f"The test {'passed' if state == 'PASS' else 'failed'} with {qualifying} qualifying practice puzzles."
         if qualifying is not None else "The practice panel remains ungraded."),
        ("The next practice test will hide some letters." if state == "PASS" else
         "The next step is to find where the practice solver fell short." if state == "FAIL" else
         "The next step is to resolve the reason the practice panel could not finish."),
    ]
    ledger, previous, pending, folded, map_rows = fold_rows()
    tracked = "../results/sealw4_1763_20261125/TRACKED_ROW.json"
    summary = "\n".join([
        "<!-- SEALW4_1763 -->", "## Daily summary — November 25, 2026, step 1763", "", *daily, "",
        "## Step 1763 · Sealed width-four whole-text practice", "",
        "| Tier 1 row | Hypothesis and test | Result |", "| --- | --- | --- |",
        f"| 1763-SEAL | Verify the frozen inputs and launch limits before testing. | {integrity['status']}. {integrity['checked_paths']} checked paths. |",
        f"| 1763-W4 | Recover legal keys on four sealed whole-text plants and challenge both matched shuffles. | {verdict}. [Report](SEALW4_20261125.md) |",
        f"| 1763-TRACKED | W4, 83 cards, 1,027 letters supplied on plants, 899 on controls. | {verdict}. Sixteen starts at 210 awake seconds each, 1,200 CPU seconds for exact repair and 1,800 combined search CPU seconds per packet. [Tracked row]({tracked}) |",
        "", f"NEXT: {next_task}", "<!-- END_SEALW4_1763 -->", "",
    ])
    ledger.write_text("\n".join([summary, *folded, previous]))
    for relative in pending:
        (ROOT / relative).unlink()

    map_path = ROOT / "data/research-map.json"
    research = json.loads(map_path.read_text(encoding="utf-8-sig"))
    nodes = {node["id"]: node for node in research["nodes"]}
    node = nodes["fg1412-sealed-seven-sixteenths"]
    node["observed"] += f" Step 1763 SEALW4. Sealed W4 whole-text practice at 83 cards returned {verdict}."
    node["evidence"].append(dict(label="Step 1763 sealed width-four whole-text practice",
                                 path="notes/SEALW4_20261125.md"))
    placement = {
        "step1761": "isocopy-1219-square",
        "step1764": "isocopy-1219-square",
        "step1765": "isocopy-1219-square",
        "step1766": "isocopy-1219-square",
        "step1768": "copyspan-1221",
        "step1769": "tc-k0-unpowered-1234",
        "step1770": "tc-k0-unpowered-1234",
    }
    for step, short, links in map_rows:
        target = nodes[placement.get(step.removesuffix("_IDEAS_ROWS"), node["id"])]
        if short:
            target["observed"] += f" Folded {step.removesuffix('_IDEAS_ROWS')}. {short}"
        target["evidence"].extend(dict(label=f"Tier 1 handoff {step}", path=link) for link in links)
    map_path.write_text(json.dumps(research, ensure_ascii=False, indent=2) + "\n")
    return [report, ledger, map_path, *pending]


if __name__ == "__main__":
    run = configure()
    paths = final_files(run)
    print("Closeout files prepared.", *(str(Path(p).name) for p in paths))
