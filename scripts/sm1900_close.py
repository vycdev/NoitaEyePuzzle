"""Summarize the opened W4 comparison and retain its seven rule C inputs."""

import json
from pathlib import Path
from shutil import rmtree
import subprocess
import sys

from ft1578_runtime import ROOT, environment, free_disk, pin, read, verify
from se1731_panel import git
from sm1900_inputs import WORK, OUT, checkpoint, fold_pending, receipt, remaining
from wr1784_runtime import push

REPORT = ROOT / "notes/SHORTMSG_20261127.md"
MAP = ROOT / "data/research-map.json"
LEDGER = ROOT / "notes/IDEAS.md"
TITLE = "Shortest-message-first supply · Step 1900"
SPREAD = {"FA-600": "Read 1,024/1,027", "FB-600": "Read 1,021/1,027",
          "FA-480": "CPU cap", "FB-480": "Read 1,021/1,027",
          "FA-360": "Gated", "FB-360": "Gated", "EN1-600": "No read"}
ORDER = tuple(SPREAD)
SOLVER = "1791 W4 plus reader 5abe84da8, sites supplied, copy ties, rule C"
BUDGET = "1,100 proposal and 1,500 reader CPU s per case, 12,000 CPU s total"


def link(label, title):
    return f"[{title}](../results/{OUT.name}/{receipt(label).name})"


def describe_case(key, trial):
    grade = trial["cases"].get(key)
    if grade:
        certificate = grade["certificate"]
        if certificate:
            correct = f"{certificate['correct']:,}"
            return f"Read {correct}/1,027" if grade["status"] == "READ" else f"Key, {correct}/1,027"
        return {"CPU_CAP": "CPU cap", "PROVED_KEYLESS": "Proved keyless",
                "SESSION_LIMIT": "Awake cap", "MEMORY_CAP": "Memory cap"}.get(
                    grade["reader_status"], grade["reader_status"].lower().replace("_", " "))
    reason = trial["skipped"].get(key, "")
    if "allowance" in reason:
        return "Budget gated"
    if key == "FB-600" and not reason:
        return "Pilot rule skipped"
    return "Gated"


def control_text(trial, inputs):
    if not trial["shuffle_controls"]:
        if any(key.endswith("-shuffle") for key in trial["skipped"]):
            return "The earned 480-letter controls could not fit their full remaining budget."
        return "The 480-letter shuffles stayed gated because no 480-letter case read."
    rows = []
    for key, row in trial["shuffle_controls"].items():
        deck = key.split("-")[0]
        changed = inputs[key.removesuffix("-shuffle")]["shuffle"]["audit"]["changed"]
        result = {"CAPPED_UNRESOLVED": "returned no key before its cap and remains unresolved",
                  "PROVED_KEYLESS": "proved keyless", "KEY_FOUND": "returned a legal key",
                  "UNRESOLVED": "finished without a resolved key decision"}[row["status"]]
        rows.append(f"The {deck} shuffle changed {changed} glyphs and {result} "
                    f"in {row['reader_cpu_seconds']:,.2f} reader CPU seconds.")
    for key, why in trial["skipped"].items():
        if key.endswith("-shuffle"):
            rows.append(f"The {key.split('-')[0]} shuffle was budget gated. {why}.")
    return " ".join(rows)


def frontier(deck, trial):
    counts = [int(key.split("-")[1]) for key, grade in trial["cases"].items()
              if key.startswith(deck + "-") and grade["status"] == "READ"]
    return f"{min(counts)} letters" if counts else "No observed read"


def outcome(trial):
    cases = trial["cases"]
    reads = {key for key, grade in cases.items() if grade["status"] == "READ"}
    if "FA-480" in reads:
        sentence = "Readable synthetic Finnish appeared. Shortest-message-first supply recovered FA at 480, where the spread run capped."
        next_task = "Run a sealed Finnish panel with paired shortest-message-first and spread 480-letter packets and their matched shuffles."
    elif "FB-480" in reads:
        sentence = "Readable synthetic Finnish appeared. Shortest-message-first supply reached 480 on FB, matching the spread reader's lowest observed rung there."
        next_task = "Test alternative sets of whole short messages at 480 letters with the frozen reader, prioritizing coverage of rarely exposed moves."
    elif reads:
        sentence = ("Readable synthetic Finnish appeared on FA at 600. Shortest-message-first supply lost "
                    "FB's spread read at 480 and FA still capped at 480."
                    if trial["cases"].get("FB-480", {}).get("status") == "MISS" else
                    "Readable synthetic Finnish appeared on FA at 600. No completed 480-letter case qualified.")
        next_task = "Test alternative sets of whole short messages at 480 letters with the frozen reader, prioritizing coverage of rarely exposed moves."
    else:
        sentence = ("Shortest-message-first supply produced no readable text at 600 on either Finnish practice deck. "
                    "Spread supply read both decks at that count.")
        next_task = "Compare whole-message cribs chosen for rare move coverage with shortest-message-first cribs at the same 600-letter count."
    return reads, sentence, next_task


def text_report(trial, stage0, cases, closure):
    _, lead, next_task = outcome(trial)
    shuffles = control_text(trial, cases)
    cutoff = (
        "Lower rungs and the English diagnostic stayed gated after the two pilot misses."
        if trial["status"] == "PILOT_STOP" else
        "The pilot advanced on its first qualifying read. The 360-letter rung required both 480-letter reads and full remaining budgets."
    )
    rows = []
    for key in ORDER:
        grade = trial["cases"].get(key)
        cpu = (f"{grade['proposal_cpu_seconds']:,.2f} / {grade['reader_cpu_seconds']:,.2f}"
               if grade else "—")
        rows.append(f"| {key} | {SPREAD[key]} | {describe_case(key, trial)} | {cpu} |")
    lines = []
    for key in ORDER:
        c, s = (cases[key][shape] for shape in ("concentrated", "spread"))
        cs, ss = c["effective"], s["effective"]
        lines.append(f"| {key} | {cs['supplied']} / {ss['supplied']} | {c['contiguous']} / {s['contiguous']} | "
                     f"{cs['adjacent_pairs']} / {ss['adjacent_pairs']} | {cs['distinct_pairs']} / {ss['distinct_pairs']} | "
                     f"{len(cs['zero_supplied_rows'])} / {len(ss['zero_supplied_rows'])} |")
    lengths = ", ".join(map(str, stage0["decks"]["FA"]["lengths"]))
    cuts = " / ".join(str(cases[f"FA-{k}"]["concentrated"]["whole_original"]) for k in (600, 480, 360))
    diag = ""
    tracked = " · ".join(f"{key} {describe_case(key, trial).lower()}" for key in ORDER)
    if trial["cases"].get("FA-600", {}).get("status") == "READ":
        fa_time = trial["cases"]["FA-600"]["reader_cpu_seconds"]
        diag += (f" The FA 600 reader took {fa_time:,.2f} CPU seconds, versus 745.48 on the archived spread run.")
    fa = trial["cases"].get("FA-480", {})
    if fa.get("selected_rows") is not None:
        hits = fa["selected_hits"]
        wrong = fa["selected_rows"]["truly_wrong"]
        diag += (f" At FA 480, the proposal matched {hits}/480 anchored emissions and had {wrong} "
                 "replay-wrong move rows. Spread matched 478/480 with four such rows.")
    fb = trial["cases"].get("FB-480", {})
    if fb.get("selected_hits") is not None:
        diag += (f" At FB 480, the proposal matched {fb['selected_hits']}/480 anchored emissions "
                 f"with {fb['selected_rows']['truly_wrong']} replay-wrong rows. The spread proposal matched 509/509.")
    start = read(receipt("START"))["utc"]
    measured = trial["measured_cpu_seconds"]
    conservative = trial["conservative_cpu_seconds"]
    kept_bytes = closure["kept_bytes"]
    removed = closure["removed_bytes"]
    elapsed = closure["awake_seconds"]
    frontier_line = (
        f"Rule C frontiers from the cases run were {frontier('FA', trial).lower()} on FA and "
        f"{frontier('FB', trial).lower()} on FB. Spread reached 600 on FA and 480 on FB."
    )
    result_lines = "\n".join(rows)
    exposure_lines = "\n".join(lines)
    return f"""# {TITLE}

{lead} {frontier_line}

## Outcomes

| Deck and letters | Spread | Rule C | Proposal / reader CPU s |
| --- | --- | --- | ---: |
{result_lines}

{cutoff} {shuffles} The archived spread shuffle at 480 capped and remains unresolved. All trials here are opened synthetic calibration, with zero owner-gate credit. {link('STAGE3', 'Reader and control receipts')}

{diag}

## Equal guessed-letter counts

All three decks have lengths {lengths}. The Finnish spread rule gives each message a reset anchor and distributes the rest over prefixes. It climbs from 12 seeded starts by exchanging prefix lengths to maximize distinct reachable copies, with lexicographic ties. EN1 uses the archived seeded spread draw. Rule C at 600, 480 and 360 starts with {cuts} complete short messages, respectively, then takes a prefix of the next. All seven spread packets and masks matched their archived hashes. Planted keys replayed all 27 messages, and the archived FA and FB reads replayed all nine messages each with 1,024 and 1,021 correct letters. {link('STAGE0', 'Intake and replay')}

| Deck and letters | Effective letters C / spread | Reset-anchored letters | Adjacent pairs | Distinct pairs | Rows with zero supplied uses |
| --- | ---: | ---: | ---: | ---: | ---: |
{exposure_lines}

The last three columns count effective evidence after copy ties and count each pair against the move of its first letter. Compared with spread, rule C gives up 20–63 copied letters on the Finnish decks and gains four on EN1. The Finnish packets gain three to five adjacent pairs before ties. After ties they have fewer distinct pairs. At FA 480, rule C leaves seven move rows with zero supplied uses versus eight for spread. It gives FA row 3 one adjacent pair, where spread gave it zero. At FB 480 it leaves nine rows with zero uses versus eight for spread. Copy count and placement changed together. Per-row counts before and after ties are in the receipt. {link('STAGE1', 'Exposure counts')}

The freeze at `{trial['freeze'][:9]}` pins all 19 starts and the legal replay verdict. The proposal adapter drops zero-length prefix observations. This supplies the frozen smoother with its required nonempty inputs. Root propagation and the exact reader receive every message and all tied letters. {link('FREEZE', 'Pushed protocol')}

## Tracked number

| UTC date | Step | Solver and supply | Known letters and result | Budget |
| --- | ---: | --- | --- | --- |
| 2026-11-27 | 1900 | {SOLVER} | {tracked} | {BUDGET} |

Started at {start} and reached this checkpoint at {elapsed:,.2f} awake seconds. The experiment measured {measured:,.2f} CPU seconds and charged up to {conservative:,.2f} including the intake retry allowance. Kept seven C packets and their seven masks under `generated/shortmsg_1900/inputs/` ({kept_bytes:,} bytes). Removed {removed:,} bytes of owned scratch. Rebuild using `python -B scripts/sm1900_run.py intake` and then `python -B scripts/sm1900_run.py build` in a replay checkout with the pinned assets and a fresh local start clock. {link('CLOSEOUT', 'Retention manifest')} · {link('TRACKED', 'Tracked row')}

NEXT: {next_task}
"""


def summary(trial, next_task):
    first = "We tested whether knowing whole short messages helps the card puzzle reader more than the same number of letters spread across all nine messages."
    if trial["status"] == "PILOT_STOP":
        second = "The reader found no readable Finnish on either practice puzzle at six hundred letters, although the spread clues had read both."
        fourth = "The shorter trials and the shuffled comparisons stayed closed after those two misses."
    else:
        readable = any(grade["status"] == "READ" for grade in trial["cases"].values())
        if all(trial["cases"].get(key, {}).get("status") == "MISS" for key in ("FA-480", "FB-480")):
            second = ("The new arrangement yielded readable Finnish at six hundred letters, while both "
                      "shorter searches ran out of time and one had read with spread clues.")
        else:
            second = ("The new arrangement yielded readable Finnish on at least one practice puzzle."
                      if readable else "The new arrangement yielded no qualifying practice text.")
        fourth = "We checked every returned key against the original practice messages and recorded which searches ran out of time."
    third = "The whole-message clues gained fewer letters from copied passages on both Finnish puzzles."
    return "\n".join((first, second, third, fourth, f"The next experiment can {next_task[0].lower() + next_task[1:]}"))


def update_records(trial, inputs):
    reads, lead, next_task = outcome(trial)
    lower = "SIGNAL (opened synthetic)." if "FA-480" in reads else "UNCLEAR for a lower frontier."
    ledger = LEDGER.read_text()
    tag = "<!-- BEGIN_SHORTMSG_1900 -->"
    assert tag not in ledger
    grades = " · ".join(f"{key} {describe_case(key, trial).lower()}" for key in ORDER)
    LEDGER.write_text(f"""{tag}
## Daily summary — November 27, 2026 UTC, step 1900

{summary(trial, next_task)}

| Step / tier | Hypothesis and test | Result |
| --- | --- | --- |
| 1900-COVERAGE / 1 | Whole short messages provide more useful adjacent observations at equal guessed counts. | NOTHING for increased effective pair coverage. Before ties, Finnish rule C exposed 3–5 more adjacent pairs. Copy ties left it with 20–63 fewer effective letters and 4–9 fewer distinct pairs. {link('STAGE1', 'Exposure')} |
| 1900-READ / 1 | Apply the frozen spread reader with shortest-message-first clues. | {lower} {grades}. {control_text(trial, inputs)} [Report](SHORTMSG_20261127.md) |
| 1900-TRACKED / 1 | Compare the lowest observed rule C read with spread on each Finnish deck. | Rule C FA {frontier('FA', trial).lower()}, FB {frontier('FB', trial).lower()}. Spread FA 600, FB 480. {trial['measured_cpu_seconds']:,.2f} measured CPU s. {link('TRACKED', 'Tracked number')} |

<!-- END_SHORTMSG_1900 -->

""" + ledger)
    data = read(MAP)
    data["nodes"].append(dict(
        id="shortest-message-first-w4-1900", parent="tc-k0-unpowered-1234", kind="test", status="calibration",
        title="Shortest-message-first clues with the frozen W4 reader",
        entryCondition="Opened 83-card practice decks with known reading sites and archived spread outcomes.",
        rule="Fill the shortest messages first at the same guessed-letter count, carry copy ties forward, and compare legal nine-message reads.",
        observed=f"{lead} {grades}. {control_text(trial, inputs)}",
        description="Reallocates the original guessed letters while keeping the step 1887 W4 solver, limits and copy rule.",
        limits="Three opened decks. Copy ties give different effective counts. Budget caps leave key existence unresolved. Zero Eye runs or owner-gate credit.",
        next=next_task,
        related=[dict(id="fg1412-sealed-seven-sixteenths", label="Earlier supplied-prefix calibration")],
        evidence=[dict(label="Step 1900 report", path=str(REPORT.relative_to(ROOT))),
                  dict(label="Per-row exposure", path=str(receipt("STAGE1").relative_to(ROOT))),
                  dict(label="Tracked rule C frontier", path=str(receipt("TRACKED").relative_to(ROOT)))]
    ))
    data["updated"] = max("2026-11-27", data["updated"])
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def close():
    if remaining() <= 0:
        raise TimeoutError("Awake limit reached before closeout")
    checkpoint("CLOSEOUT_START", status="RUNNING", free_bytes=free_disk())
    trial = read(receipt("STAGE3"))
    cases = read(receipt("STAGE1"))["cases"]
    stage0 = read(receipt("STAGE0"))
    git("pull", "--rebase", "origin", "main")
    folded = fold_pending()
    reads, _, next_task = outcome(trial)
    kept = [verify(arm[field]) for arm in cases.values() for field in ("packet", "mask")]
    kept_paths = {ROOT / spec["path"] for spec in kept}
    retained = sum(spec["bytes"] for spec in kept)
    removed = sum(path.stat().st_size for path in WORK.rglob("*")
                  if path.is_file() and path not in kept_paths and path.name != ".gitignore")
    for folder in ("assets", "logs", "solve", "sources", "tmp"):
        if (WORK / folder).exists():
            rmtree(WORK / folder)
    for path in (WORK / "inputs").iterdir():
        if path not in kept_paths:
            path.unlink()
    assert all(verify(spec) == spec for spec in kept)
    closure = checkpoint("CLOSEOUT", status="COMPLETE", kept=kept, kept_bytes=retained, removed_bytes=removed,
                         newly_folded=folded, owner_gate_credit=0, eye_runs=0, next_task=next_task)
    checkpoint("TRACKED", date="2026-11-27", step=1900, solver=SOLVER, budget=BUDGET,
               rule_c_cases={key: describe_case(key, trial) for key in ORDER}, spread=SPREAD,
               rule_c_frontiers={deck: frontier(deck, trial) for deck in ("FA", "FB", "EN1")},
               spread_frontiers=dict(FA=600, FB=480, EN1=None), qualified_reads=sorted(reads),
               shuffle_controls={key: row["status"] for key, row in trial["shuffle_controls"].items()},
               measured_cpu_seconds=trial["measured_cpu_seconds"])
    REPORT.write_text(text_report(trial, stage0, cases, closure))
    update_records(trial, cases)
    # Recreate the repository-local temp directory after pruning archived scratch.
    environment(WORK / "tmp")
    page = ROOT / "research-map.html"
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], check=True)
    subprocess.run(["node", "tests/test_research_map.cjs"], check=True)
    checkpoint("CHECKS", status="PASS", research_map=pin(page))
    paths = [REPORT, LEDGER, MAP, page, Path(__file__), OUT, *(ROOT / x["path"] for x in folded)]
    revision = push("Measure shortest-message-first W4 practice supply", paths)
    print("Results pushed", revision, flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
