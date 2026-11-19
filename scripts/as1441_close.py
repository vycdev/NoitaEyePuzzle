"""Write the compact scheduling report and fold lane 1's Tier 1 ledger."""
from hashlib import sha256
from itertools import permutations
import json
import re
import sys

from as1441_run import (BINARY, HARD_CASES, MODES, OUT, PLAN, ROOT, WORK, historical_plan,
                        result, run_path, setup, verified, watch)
from lb1394_common import load, pin, rows, write
from pt1436_gate import need

REPORT = ROOT / "notes/AGESCHED_20261119.md"
LEDGER = ROOT / "notes/IDEAS.md"
PENDING = ROOT / "notes/pending"
CASE_ORDER = ("panel_EN_c", "panel_en1", "panel_EN_a", "panel_fi0",
              "random_EN_c", "random_en1", "panel_gate_null")
STATUS = {"CAPPED": "Capped", "BEAM_EXHAUSTED": "Beam exhausted", "ALL": "Exhausted",
          "UNSAT": "Unsatisfiable", "CHILD_INCOMPLETE": "Child incomplete",
          "GRADE_INCOMPLETE": "Grade incomplete"}


def certificate_audit():
    """Use all seven cards so a fixed-move toy text determines its name map."""
    watch.checkpoint("CERTIFICATE_AUDIT_START")
    n, alphabet = 7, 3
    identity = list(range(n))
    readers = [n * x // alphabet for x in range(alphabet)]
    q = (2, 4, 1, 6, 3, 0, 5)
    first = 1
    ct = [q[(readers[first] + t) % n] for t in range(n)]
    expected = set()
    for candidate in permutations(identity):
        slots = [(candidate.index(y) - t) % n for t, y in enumerate(ct)]
        if slots[0] == readers[first] and all(slot in readers for slot in slots):
            expected.add((tuple(readers.index(slot) for slot in slots), candidate))
    need(len(expected) == 13, "Unexpected independent seven-card count")
    assets = historical_plan()["assets"]
    fields = [[n, alphabet, 4, 20, 0, 1441, 0], [-1]*n, *([identity]*alphabet),
              [1, 0, 1], [0, readers[first], ct[0]], [0], [1], [len(ct)], ct,
              [first, *([-1]*(n-1))], [verified(assets["lm_en.bin"])], [0], ["-"],
              [verified(assets["S_en.bin"])], [0], ["-", 0, "frequent"]]
    inp = WORK / "inputs/certificate_audit.txt"
    inp.write_text("\n".join(" ".join(map(str, line)) for line in fields) + "\n")
    checked = {}
    common = None
    # The fi0 repeat can still own one worker, so use one slot for this audit.
    for mode in MODES:
        tag = f"certificate_audit_{mode}"
        call = (tag, [BINARY, inp, run_path(tag), "--schedule", mode], 30)
        timing = watch.children([call])[tag]
        native = result(tag, timing)
        witnesses = [row["witness"] for row in rows(run_path(tag, ".texts.jsonl"))]
        actual = {(tuple(row["plaintext"][0]), tuple(row["q"])) for row in witnesses}
        need(actual == expected and all(row["T"] == [identity]*alphabet for row in witnesses)
             and native["status"] == "ALL" and native["beam_pruned"] == 0,
             f"{mode} key-and-text certificate audit failed")
        digests = sorted(sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
                         for row in witnesses)
        if common is None:
            common = digests
        need(digests == common, f"{mode} full witness set differs")
        checked[mode] = dict(expanded=native["expanded"], certificates=len(witnesses),
                             timing=timing, output=pin(run_path(tag, ".texts.jsonl")))
    watch.checkpoint("CERTIFICATE_AUDIT", decks=5040, witnesses=len(expected),
                     digests=common, input=pin(inp), results=checked)


def char_count(count):
    return "—" if count is None else f"{count:,}/1,027"


def c1(row):
    if row.get("C1"):
        return char_count(row["C1"]["correct"])
    if row.get("selection_evaluable"):
        return "Abstain"
    return "—"


def panel_table(panel):
    lines = ["|Case|Status|Certificates|Best correct|C1|Nodes/s|Failing link|",
             "|---|---|---:|---:|---:|---:|---|"]
    for tag in CASE_ORDER:
        row = panel["results"].get(tag)
        prefix, case = tag.split("_", 1)
        name = ("RANDOM " if prefix == "random" else "") + (case if case != "gate_null" else "1400 null")
        if row is None:
            lines.append(f"|{name}|Dropped|—|—|—|—|Time budget|")
            continue
        status = STATUS.get(row["status"], row["status"])
        ncert = row.get("certificates")
        certs = "—" if ncert is None else f"{ncert:,}"
        rate = row.get("nodes_per_second")
        speed = "—" if rate is None else f"{rate:,.1f}"
        finding = row.get("failing_link", "—")
        if finding == "pruning":
            finding = f"Pruned at depth {row['trace']['depth']}"
        if case == "gate_null":
            finding = "Clean" if row.get("null_clean") else "Null criteria failed"
        lines.append(f"|{name}|{status}|{certs}|{char_count(row.get('best_correct'))}|"
                     f"{c1(row)}|{speed}|{finding}|")
    return "\n".join(lines)


def pilot_line(pilot, mode):
    return " / ".join(f"{pilot['results'][f'pilot_{mode}_{case}']['depth']}"
                      f" ({pilot['results'][f'pilot_{mode}_{case}']['certificates']:,} cert.)"
                      for case in HARD_CASES)


def endpoint_line(panel):
    misses = []
    for tag in CASE_ORDER[:-1]:
        row = panel["results"].get(tag)
        if not row or row.get("success") or not row.get("schedule"):
            continue
        schedule = row["schedule"]
        case = ("RANDOM " if tag.startswith("random") else "") + row["case"]
        evictions = row.get("beam_pruned")
        pruning = "" if evictions is None else f", {evictions:,} evictions"
        misses.append(f"{case} reached depth {schedule['deepest_planted']} at node "
                      f"{schedule['last_planted_node']:,}{pruning}")
    if not misses:
        return ""
    return ". ".join(misses) + "."


def next_task(panel):
    if panel["ready"]:
        return "Run the sealed fresh 3/8 prefix gate with the frozen schedule after FRESHGATE38 finishes."
    misses = [row for tag, row in panel["results"].items()
              if tag.startswith("panel_") and row["case"] in HARD_CASES and not row.get("success")]
    if any(row.get("failing_link") == "pruning" for row in misses):
        return "Test a fixed shallow-branch reservation within the same 3,911-slot beam on fresh synthetic 3/8 practice puzzles."
    if any(row.get("failing_link") == "still diving" for row in misses):
        return "Test a depth-stratified queue that gives every shallow depth regular turns on fresh synthetic 3/8 practice puzzles."
    return "Measure the branching cost along the planted path on fresh synthetic 3/8 practice puzzles before choosing another search order."


def write_report(pilot, panel, preflight):
    control = preflight["results"]
    control_lines = []
    for mode in MODES:
        row = control[f"fi0_{mode}"]
        speed = row.get("elapsed_seconds")
        time = "—" if speed is None else f"{speed:,.1f} s"
        control_lines.append(f"|{mode}|{STATUS.get(row['status'], row['status'])}|{time}|{c1(row)}|")
    extensions_path = OUT / "FI0_EXTENSION.json"
    control_failures = ""
    if extensions_path.is_file():
        extensions = load(extensions_path)
        for row in extensions["results"].values():
            seconds = row.get("elapsed_seconds")
            time = "—" if seconds is None else f"{seconds:,.1f} s"
            control_lines.append(f"|{row['mode']} repeat|{STATUS.get(row['status'], row['status'])}|"
                                 f"{time}|{c1(row)}|")
        if extensions["results"]:
            control_failures = "The repeats used the same search order and remaining awake time."
        elif extensions.get("incomplete"):
            control_failures = "The remaining awake time could not support a longer control repeat."
    null = "The shuffled control abstained." if panel["clean_null"] else "The shuffled control failed its criterion."
    readable = any((row.get("best_correct") or 0) >= 1007
                   for row in panel["results"].values()) or any(row.get("success") for row in control.values())
    answer = ("Readable synthetic practice text appeared in the fi0 controls." if readable
              else "The search produced no readable synthetic practice text.")
    handoff = (" [Fresh-gate handoff](../results/agesched_1441_20261119/HANDOFF.md)"
               if panel["ready"] else "")
    pilot_decision = (f"{pilot['winner']} won the declared comparison."
                      if pilot["passed"] else "Neither order passed its old queued depth. AGE ran by fallback.")
    bound = "All requested panel calls used their declared budgets." if not panel["drops"] else (
        "The clock triggered these predefined cuts. " + ", ".join(panel["drops"]) + ".")
    audit = ("\n\nA second toy visited all seven cards and returned the same 13 full key-and-text "
             "certificates in each order. [Full-witness check](../results/agesched_1441_20261119/CERTIFICATE_AUDIT.json)"
             if (OUT / "CERTIFICATE_AUDIT.json").is_file() else "")
    report = f"""# AGESCHED · step 1441

**{answer} {panel['winner']} passed C1 on {panel['passes']}/4 three-eighths practice plants. {null}**
{handoff}

The 300 s frozen replay matched node 150 at depth 7. All four schedules exhausted the seven-card toy and returned the same 18 texts as a check of all 5,040 initial decks. Giving the observer the planted key left each toy expansion sequence unchanged. OFF reproduced the step 1436 fi0 selected witness byte for byte. [Replay](../results/agesched_1441_20261119/STAGE0.json) · [Toy](../results/agesched_1441_20261119/TOY.json) · [fi0 controls](../results/agesched_1441_20261119/FI0.json){audit}

|fi0 control|Status|Seconds|C1|
|---|---|---:|---:|
{chr(10).join(control_lines)}

The initial control pools all contained the exact text. AGE's exhausted pool led C1 to select a 1,014-character match. {control_failures}

At 600 s per case, AGE reached planted depths **{pilot_line(pilot, 'AGE')}** and LDS reached **{pilot_line(pilot, 'LDS')}** in EN_c / en1 order. {pilot_decision} The old queued depths were 8 and 6. LDS spent each pass on a single discrepancy count and left deferred states under the same 3,911-state width. [Published freeze](../results/agesched_1441_20261119/PROTOCOL.json) · [Pilot](../results/agesched_1441_20261119/PILOT.json)

{panel_table(panel)}

{endpoint_line(panel)}
{bound} Selected returns were independently re-encrypted through all nine messages. A return with up to 20 differences counts only when both legal keys produce exactly the same ciphertext. [Panel](../results/agesched_1441_20261119/PANEL.json)

The measured-awake start was 23:21:00 UTC on November 18, with 104.1 GiB free. A two-worker watchdog checked each launch against the 6 GiB disk floor and enforced a 4 GiB RSS limit. The trial used revealed synthetic practice. One filename-only lookup traversed the results directory while locating the 1393 build receipt. Research content reads used individually named paths. [Start](../results/agesched_1441_20261119/START.json) · [Bulk manifest](../results/agesched_1441_20261119/BULK_MANIFEST.json)

NEXT: {next_task(panel)}
"""
    REPORT.write_text(report.replace("\n\n\n", "\n\n"))


def ledger(pilot, panel):
    pending = sorted(PENDING.glob("*_IDEAS_ROWS.md"), key=lambda path: (
        int(re.search(r"step(\d+)", path.name).group(1)) if re.search(r"step(\d+)", path.name) else 0,
        path.name,
    ))
    text = LEDGER.read_text()
    if "BEGIN_AGESCHED_1441" in text:
        text = re.sub(r"^## Daily summary — November 19, 2026, step 1441\n.*?"
                      r"<!-- END_AGESCHED_1441 -->\n+", "", text, count=1, flags=re.S)
    folded = []
    for path in pending:
        content = path.read_text().strip()
        if content and content not in text:
            folded.append(content)
    mode = panel["winner"]
    verdict = f"C1 {panel['passes']}/4 met 98% with legal exact replay"
    null = "null clean" if panel["clean_null"] else "null failed its criterion"
    panel_label = "PRACTICE PASS" if panel["ready"] else "NOTHING for the practice threshold"
    plain_order = "giving the oldest waiting guess a regular turn" if mode == "AGE" else (
        "trying guesses in order of how often they depart from the first choice")
    block = f"""## Daily summary — November 19, 2026, step 1441

We tested two ways to give older guesses another turn on practice messages made for this experiment.
The small check returned the same answers in every search order.
The pilot settled on {plain_order} for the larger test.
The search reached 98 percent on {panel['passes']} of four practice sets, and the shuffled control {'yielded no readable text' if panel['clean_null'] else 'failed its check'}.
{next_task(panel).replace('Run the', 'The next step is to run the', 1) if panel['ready'] else 'The next step is to test whether reserving space for older guesses keeps the right answer in play.'}

<!-- BEGIN_AGESCHED_1441 -->
## Step 1441 · AGESCHED

|Tier 1 ID|Hypothesis and test|Result|
|---|---|---|
|1441-ORDER|Give old branches regular turns and compare with discrepancy passes and random turns.|Pilot picked {mode}. EN_c / en1 depths and certificates were {pilot_line(pilot, 'AGE')} for AGE and {pilot_line(pilot, 'LDS')} for LDS.|
|1441-PANEL|Pass C1 on three of four revealed 3/8 prefix plants with a clean shuffle.|{panel_label}. {verdict}, {null}.|

|Date / step|Solver and settings|Known|Development result|Budget and width|
|---|---|---|---|---|
|2026-11-19 / 1441|{mode}, L1249, 29 cards, names and moves unknown, supplied readers|3/8 (385/1,027)|{verdict}, {null}.|2,400 s for EN_c/en1, {panel['results']['panel_EN_a']['budget']:,} s for EN_a and {panel['results']['panel_fi0']['budget']:,} s for fi0, 1,200 s for the null. Effective width 3,911.|

[Report](AGESCHED_20261119.md) · [Receipts](../results/agesched_1441_20261119/)
<!-- END_AGESCHED_1441 -->

"""
    if folded:
        separation = "" if text.endswith("\n\n") else "\n" if text.endswith("\n") else "\n\n"
        text += separation + "\n\n".join(folded) + "\n"
    LEDGER.write_text(block + text)
    for path in pending:
        path.unlink()
    return [path.name for path in pending]


def main():
    setup()
    if sys.argv[1:] == ["certificate-audit"]:
        certificate_audit()
        return
    watch.checkpoint("CLOSEOUT_START")
    pilot = load(OUT / "PILOT.json")
    panel = load(OUT / "PANEL.json")
    preflight = load(OUT / "FI0.json")
    watch.checkpoint("VERDICT_START")
    write_report(pilot, panel, preflight)
    watch.checkpoint("VERDICT", passes=panel["passes"], clean_null=panel["clean_null"],
                     ready=panel["ready"], report=pin(REPORT))
    watch.checkpoint("LEDGER_START")
    ledger_receipt = OUT / "LEDGER.json"
    already_folded = load(ledger_receipt)["folded"] if ledger_receipt.is_file() else []
    folded = sorted(set(already_folded + ledger(pilot, panel)))
    watch.checkpoint("LEDGER", folded=folded, ledger=pin(LEDGER))
    source = [pin(path) for path in (WORK / "fast.cpp", WORK / "fast", PLAN)]
    files = {}
    reports = [*preflight["results"].values(), *panel["results"].values()]
    if (OUT / "FI0_EXTENSION.json").is_file():
        reports.extend(load(OUT / "FI0_EXTENSION.json")["results"].values())
    for row in reports:
        for spec in row.get("files", []):
            files[spec["path"]] = spec
    for path in sorted((WORK / "runs").iterdir()):
        key = str(path.relative_to(ROOT))
        if path.is_file() and key not in files:
            files[key] = pin(path)
    for path in sorted((WORK / "inputs").iterdir()):
        if path.is_file():
            spec = pin(path)
            files[spec["path"]] = spec
    for path in sorted(WORK.glob("*_jobs.json")):
        spec = pin(path)
        files[spec["path"]] = spec
    write(OUT / "BULK_MANIFEST.json", dict(source=source, outputs=list(files.values()),
                                          reproduce="results/agesched_1441_20261119/REPRODUCE.md"))
    watch.checkpoint("CLOSEOUT", folded=folded, report=pin(REPORT), ledger=pin(LEDGER))
    print(panel_table(panel))
    print(next_task(panel))


if __name__ == "__main__":
    sys.exit(main())
