"""Write the step 2103 disposition, retention manifest and lane-one ledger."""
from argparse import ArgumentParser
import json
import re
import shutil

from ft1578_runtime import GIB, ROOT, pin, read, write
from tg2103_run import EYE, OUT, START, WORK, checkpoint, initialize, time_left

REPORT = ROOT / "notes/TWOTIERGATE_20261130.md"
IDEAS = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
FOLD = OUT / "LEDGER_FOLD.json"
HERE = OUT.relative_to(ROOT)
MARKER = "<!-- Step 2103 daily entry -->"
END = "<!-- End step 2103 daily entry -->"
BANKS = ROOT / "results/cribdrag_2089_20261129/BANKS.json"
PLAN_TEXT = (
    "Step 2089's 8,240 patterns are a fixed menu of writing forms. Step 980 supplies 4,000 "
    "hand-authored English and Finnish variants of eight forms such as safety notices, lock "
    "instructions, auction lots and stage directions, plus 400 shuffled or reversed word decoys. "
    "Step 1132 supplies 3,840 original fixed-width English, Finnish and Latin-style form headers, "
    "expanded from 60 templates for records, letters, cargo, botanical specimens and music with "
    "finite lists of names, locations and letter codes. The bank uses the long recorded versions, "
    "keeps nine 30-cell openings that match all published forks, and deduplicates their letter "
    "equality patterns with space fixed. It includes some names and non-prose headers through "
    "those fixed fields. Its coverage cannot extend to an unlisted name, language, prose or "
    "header whose pattern is absent, literal numerals or punctuation outside the alphabet, "
    "or openings that end before supplying 30 cells per body or fork at different positions. "
    "A successful search would cover only the saved patterns."
)


def linked(label, filename):
    return f"[{label}](../{HERE}/{filename})"


def present(name):
    return read(OUT / f"{name}.json")


def stage3():
    assert time_left() > 0
    checkpoint("STAGE3_START", status="RUNNING")
    assert sum(row["counts"]["qualifying"] for row in read(BANKS)["banks"]) == 8240
    checkpoint("STAGE3", status="COMPLETE", eye_runs=0, eye_plan=pin(EYE), sources=[
        pin(BANKS), pin(ROOT / "notes/MARATHON68_FORM_CRIBS_20261103.md"),
        pin(ROOT / "notes/CRIBFORM_20261106.md")], patterns=8240, coverage=PLAN_TEXT,
        frozen_eye_screen_ready=False)


def retained():
    # Historical inputs and other lanes are outside this task-owned cleanup scope.
    removed = []
    transient = WORK / "tmp"
    if transient.is_dir():
        scratch = [path for path in transient.rglob("*") if path.is_file() and not path.is_symlink()]
        if sum(path.stat().st_size for path in scratch) > GIB:
            removed = [pin(path) for path in scratch]
            write(OUT / "SCRATCH_CLEANUP.json", dict(removed_files=removed))
            shutil.rmtree(transient)
    files = [pin(path) for path in sorted(WORK.rglob("*"))
             if path.is_file() and not path.is_symlink() and not path.is_relative_to(transient)]
    total = sum(item["bytes"] for item in files)
    write(OUT / "RETAINED.json", dict(files=files, total_bytes=total,
                                      removed_bytes=sum(item["bytes"] for item in removed),
                                      purpose="Frozen build, synthetic inputs, outputs, journals and replay evidence."))
    return total, sum(item["bytes"] for item in removed)


def size_list(values):
    return ", ".join(map(str, values)) if values else "None"


def pilot_table(pilot):
    lines = [
        "| Opened control | Range proofs | Left for portfolio | Sizes alive after both | Result | CPU s |",
        "| --- | --- | ---: | --- | --- | ---: |",
    ]
    for name, row in pilot["controls"].items():
        lines.append(f"| {name} | {size_list(row['range_refuted_sizes'])} | {len(row['range_survivors'])} | "
                     f"{size_list(row['surviving_sizes'])} | {row['status'].lower()} | "
                     f"{row['range']['cpu_s']:.2f} + {row['cpu_s'] - row['range']['cpu_s']:.2f} |")
    return "\n".join(lines)


def report():
    checkpoint("CLOSEOUT_START", status="RUNNING")
    intake, pilot, oracle, ranges = (present(name) for name in
                                     ("STAGE0", "STAGE1", "STAGE1_ORACLE", "STAGE1_RANGE"))
    assert pilot["status"] == "FAIL" and pilot["controls_unresolved"]
    checkpoint("STAGE2", status="NOT_OPENED", reason="Opened control power rule failed",
               unresolved_controls=pilot["controls_unresolved"], control_keys=pilot["false_alarms"],
               plants_drawn=0, controls_drawn=0, runs=0)
    stage3()
    retention, removed = retained()
    total_cpu = intake["archived_replay"]["cpu_s"] + pilot["cpu_s"]
    if pilot["false_alarms"]:
        verdict = "**P35 stayed closed.** An opened control returned a legal key."
    else:
        verdict = "**P35 stayed closed.** The range check cleared no controls, and the portfolio left sizes unresolved."
    arc = intake["archived_replay"]
    known = intake["known"]
    results = []
    for name, row in pilot["capped_plant_reports"].items():
        outcome = f"read {row['correct']}/1,027" if row["read"] else row["status"].lower()
        results.append(f"{name} {outcome} in {row['cpu_s']:.2f} CPU seconds")
    next_task = ("Test whether keeping the same solver state across time slices proves the surviving "
                 "control sizes keyless within 2,400 CPU seconds.")
    correction = present("STAGE1_ORACLE_FORMAT")
    report_text = [
        "# Two-tier Separator crib gate · Step 2103", verdict,
        f"The rebuilt files matched their recorded hashes. Archived EN2 recovered "
        f"{arc['correct']}/1,027 at move size {arc['recovered_size']} in {arc['cpu_s']:.2f} CPU seconds "
        f"with the same witness hash. The separate known-key sheet re-encrypted all {known['bodies']} "
        f"bodies and had {known['doubles']} adjacent doubles. {linked('Replay and build', 'STAGE0.json')}",
        "## Opened pilot",
        f"The range model refuted **{len(pilot['true_refuted'])}/{pilot['true_cribs']} true cribs**. "
        f"All {len(oracle['rows'])} toys matched brute force across {oracle['fixed_comparisons']} "
        f"fixed-size comparisons and {oracle['legal_keys']:,} legal keys. The toy audit used "
        f"{oracle['cpu_s']:.2f} CPU seconds, and the 12 range calls used {ranges['cpu_s']:.2f}. "
        f"{linked('Opened pilot', 'STAGE1.json')}",
        pilot_table(pilot),
        "Each sheet had 2,400 CPU seconds shared across both tiers. The 30-second range call can "
        "prove all nine sizes keyless together. The portfolio can prove individual sizes. "
        "A cap leaves the remaining sizes unresolved. "
        + linked("Frozen composition and hash", "TG2103_V1_SHA256.json"),
        "The previously capped practice reads were report-only. " + ". ".join(results)
        + f". The opened pilot used {pilot['cpu_s']:,.2f} CPU seconds.",
        "## Sealed P35",
        "The failed control prerequisite stopped the gate before any fresh plant or control was drawn. "
        "There are zero fresh read scores, zero fresh control verdicts and zero Eye calls. "
        + linked("Gate disposition", "STAGE2.json"),
        "## What the Eye plan covers", PLAN_TEXT + " " + linked("Coverage sources", "STAGE3.json"),
        f"Started {read(START)['utc']} on the measured awake clock. The replay, search and toy audit used "
        f"**{total_cpu:,.2f} CPU seconds**. The first toy comparison separately spent "
        f"{correction['original_attempt_awake_s']:.2f} awake seconds before a JSON representation mismatch. "
        f"I corrected the comparison before full-size calls and kept the reader hash fixed. "
        f"{linked('Comparison correction', 'STAGE1_ORACLE_FORMAT.json')}",
        f"Kept {retention / 1e6:.2f} MB of builds, inputs, outputs and journals for replay. "
        f"Removed {removed:,} bytes in over-limit scratch. "
        f"{linked('Retained hashes', 'RETAINED.json')} · {linked('Reproduction', 'REPRODUCE.md')}",
        f"NEXT: {next_task}",
    ]
    REPORT.write_text("\n\n".join(report_text) + "\n")
    checkpoint("CLOSEOUT", status="RECORDED", verdict=verdict, total_cpu_s=round(total_cpu, 6),
               retention=pin(OUT / "RETAINED.json"), next=next_task, report=pin(REPORT))


def fold(origin_revision, on_origin):
    previous = read(FOLD) or {"folded": []}
    items = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    ledger = IDEAS.read_text()
    known = {item["sha256"] for item in previous["folded"]}
    for path in items:
        spec = pin(path)
        body = path.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if spec["sha256"] not in ledger:
            ledger += f"\n\n<!-- Folded in step 2103 · {spec['path']} · {spec['sha256']} -->\n\n{body}\n"
        if spec["sha256"] not in known:
            previous["folded"].append(spec)
            known.add(spec["sha256"])
    if items:
        IDEAS.write_text(ledger)
        for path in items:
            path.unlink()
    requested = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2099, 2102)]
    write(FOLD, dict(previous, origin_revision=origin_revision, pending_on_origin=on_origin,
                     requested_absent=[path for path in requested if path not in on_origin]))


def ledger(origin_revision, paths):
    fold(origin_revision, paths)
    pilot, close = present("STAGE1"), present("CLOSEOUT")
    controls = pilot["controls"]
    keyless = sum(row["status"] == "KEYLESS" for row in controls.values())
    caps = sum(row["status"] == "CAPPED" for row in controls.values())
    keys = len(pilot["false_alarms"])
    observed = (f"The range refuted {len(pilot['true_refuted'])}/{pilot['true_cribs']} true cribs. "
                f"Of four opened controls, {keyless} proved keyless, {caps} capped and {keys} returned a key. "
                f"P35 stayed closed. Accounted CPU was {close['total_cpu_s']:,.2f} seconds.")
    daily = [
        "We tested whether a quick check helps the reader rule out misleading openings on practice sheets.",
        "The rebuilt reader recovered all 1,027 characters of an older practice sheet.",
        f"The quick check ruled out {len(pilot['true_refuted'])} of eight correct openings.",
        f"The two checks together proved that {keyless} of four comparison sheets had no legal key.",
        "The fresh test stayed closed, and the next test can reuse work across search attempts.",
    ]
    tracked = dict(step=2103, date="2026-11-30", reader="tg2103-v1, sp2097-v1 then js2005-v1",
                   setting="Unknown move support across sizes 8–16", cells_per_body=30,
                   result=observed, budget="2,400 CPU seconds per sheet across both tiers, two workers",
                   p35="NOT_OPENED", eye_calls=0)
    write(OUT / "TRACKED_ROW.json", tracked)
    ledger_text = IDEAS.read_text()
    if MARKER in ledger_text:
        before, after = ledger_text.split(MARKER, 1)
        ledger_text = before + after.split(END, 1)[1].lstrip("\n")
    new = f"""{MARKER}

## Daily summary on November 30, 2026 for step 2103

{chr(10).join(daily)}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2103 / 1 | A range check rules out misleading openings before the size-withheld Separator reader needs to search them. | Run the saved range and portfolio in order on opened controls. Seal P35 only if the controls clear. | **UNCLEAR.** {observed} [Report]({REPORT.name}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| {tracked['date']} | 2103 | {tracked['reader']} | {tracked['setting']} | 30 | {observed} | {tracked['budget']}. {linked('Tracked row', 'TRACKED_ROW.json')} |

{END}

"""
    IDEAS.write_text(new + ledger_text)
    current = MAP.read_text()
    nodes = json.loads(current)["nodes"]
    node_id = "twotiergate-2103-p35"
    node = dict(id=node_id, parent="cribgate-2100-p31", kind="gate", status="calibration",
                title="P35 two-tier Separator crib gate",
                entryCondition="Thirty-cell synthetic openings, with support size withheld across 8–16 cards.",
                rule="Run the frozen range model before the unchanged portfolio. Require four opened controls "
                     "to prove keyless before sealing. P35 requires three of four reads at 98% with exact "
                     "replay of every body and ciphertext-equivalent residuals, plus three keyless controls.",
                observed=observed, description="Tier 1 step 2103 tests the composition used in the frozen Eye plan.",
                limits="The range proof covers all nine sizes at once. Capped controls leave key existence "
                       "unresolved. The original puzzle was outside the trial.",
                next=close["next"], evidence=[dict(label="Step 2103 report", path=str(REPORT.relative_to(ROOT)))])
    for file, label in (("TG2103_V1_SHA256.json", "Frozen composition"), ("STAGE0.json", "Rebuilt replay"),
                        ("STAGE1.json", "Opened pilot"), ("STAGE2.json", "P35 disposition"),
                        ("STAGE3.json", "Eye bank coverage")):
        if (OUT / file).exists():
            node["evidence"].append(dict(label=label, path=f"{HERE}/{file}"))
    if old := next((candidate for candidate in nodes if candidate["id"] == node_id), None):
        assert old == node
    else:
        cut = current.index('\n  ],\n  "scope"')
        rendered = "\n".join("    " + line for line in json.dumps(node, ensure_ascii=False, indent=2).splitlines())
        MAP.write_text(current[:cut] + ",\n" + rendered + current[cut:])
    checkpoint("LEDGER", status="UPDATED", pending_fold=pin(FOLD))


def main():
    from cg2100_runtime import git

    parser = ArgumentParser()
    parser.add_argument("stage", choices=("report", "ledger"))
    stage = parser.parse_args().stage
    initialize()
    if stage == "report":
        report()
    else:
        origin = git("rev-parse", "origin/main").decode().strip()
        paths = git("ls-tree", "-r", "--name-only", "origin/main", "--", "notes/pending").decode().splitlines()
        ledger(origin, paths)


if __name__ == "__main__":
    main()
