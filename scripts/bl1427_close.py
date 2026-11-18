"""Close the W4 walk screen, fold the lane ledger, or replay in ignored storage."""
import json
import math
import re
import shutil
import sys

import bl1427_run as walk
from lb1394_common import ROOT, awake, load, pin, utc, verify_pin, write

DATE = "2026-11-18"
REPORT = "W4BLIND_20261118.md"
LEDGER = ROOT / "notes/IDEAS.md"
README = ROOT / "README.md"
MAP = ROOT / "data/research-map.json"
SUMMARY = ("All three W4 decision orders increased blind branching on both stalled cases. "
           "The frozen rule stopped the trial before the pilot and the main panel.")
NEXT = "Trace the first hidden symbol directly from the exact card domains at the end of the known prefix."
HEADER = "|Date / step|Solver and settings|Known|Development result|Budget|"
DIVIDER = "|---|---|---|---|---|"
TRACKED = ("|2026-11-18 / 1427|Indexed exact W4 best-first, 29 cards, unknown names and moves, supplied readers|"
           "50% (511/1,027)|0/3 orders cleared the walk screen. Pilot and panel unrun.|"
           "180 s cap per diagnostic walk|")


def replay(directory):
    target = walk.WORK / directory
    if target.exists() or target.parent != walk.WORK or not directory.startswith("replay_"):
        raise ValueError("Use an unused replay_ name inside generated/bl1427")
    rule = walk.local_and_remote(walk.OUT / "WALK_RULE.json")
    for spec in rule["code"]:
        verify_pin(spec)
    expected = load(walk.OUT / "STAGE1.json")
    walk.WORK, walk.OUT = target, target / "receipts"
    walk.OUT.mkdir(parents=True)
    write(walk.OUT / "START.json", dict(start_utc=utc(), start_awake=awake(),
                                       initial_free_bytes=shutil.disk_usage(ROOT).free))
    walk.initialize()
    walk.stage0()
    walk.stage1_baseline()
    assert load(walk.OUT / "STAGE1_BASELINE.json")["baseline"] == expected["baseline"]
    for order in rule["candidates"]:
        assert walk.walk_order(int(order)) == expected["measurements"][order]
    walk.checkpoint("REPLAY", status="PASS")


def audit():
    stage = load(walk.OUT / "STAGE1.json")
    assert stage["status"] == "STOP_SELECTION_RULE" and not stage["chosen"]
    verify_pin(stage["rule"])
    verify_pin(load(walk.OUT / "STAGE0.json")["baseline_source"])
    verify_pin(load(walk.OUT / "STAGE0.json")["v1_source"])
    for order, results in {"0": stage["baseline"], **stage["measurements"]}.items():
        for case, summary in results.items():
            row = load(walk.OUT / f"WALK_D{order}_{case}.json")
            for spec in row["files"]:
                verify_pin(spec)
            nodes = row["depths"]
            depth = next(node["depth"] for node in nodes if node["hidden"] > 0)
            assert all(node["language"] == -3.5 and node["hidden"] == 0 for node in nodes[:depth])
            assert [node["depth"] for node in nodes] == list(range(len(nodes)))
            assert [node["children"] for node in nodes[:-1]] == [node["siblings"] for node in nodes[1:]]
            assert all(1 <= node["rank"] <= node["siblings"] <= 2 for node in nodes)
            assert nodes[-1]["hidden"] == 516 and nodes[-1]["children"] == 0
            assert (depth, math.prod(node["children"] for node in nodes[:depth])) == (
                summary["blind_length"], summary["blind_branching"])
            assert summary["blind_branching"] == 2**summary["blind_binary_splits"]
            assert summary["certificate_depth"] == nodes[-1]["depth"]
    statuses = {"STAGE2": "No order passed the Stage 1 selection rule. Exactness/search controls and pilot freeze were withheld.",
                "STAGE3": "No eligible order. The 600-second pilot and planted depths were unmeasured.",
                "STAGE4": "No eligible pilot. All C1/R2/guarded R0 panel and null cells were unmeasured."}
    for stage_name, reason in statuses.items():
        walk.checkpoint(stage_name, status="SKIPPED_SELECTION_RULE", reason=reason)
    metadata = {}
    archive = walk.WORK / "receipts"
    archive.mkdir(exist_ok=True)
    for path in sorted(walk.OUT.glob("CHILD_*.json")):
        tag = path.stem.removeprefix("CHILD_")
        launch_path = walk.OUT / f"LAUNCH_{tag}.json"
        launch, child = load(launch_path), load(path)
        assert child["peak_rss_bytes"] < 4*walk.GIB and child["watchdog"] is None
        assert child["returncode"] == 0 and child["seconds"] <= child["awake_limit"]
        assert child["launch_free_bytes"] == launch["free_bytes"] >= 6*walk.GIB
        metadata[tag] = dict(launch=launch, reaped=child)
    assert len([tag for tag in metadata if tag.startswith(("walk_", "pin_"))]) == 17
    walk.checkpoint("CHILDREN", records=metadata)
    for tag in metadata:
        for prefix in ("CHILD", "LAUNCH"):
            name = f"{prefix}_{tag}.json"
            (walk.OUT / name).replace(archive / name)

    stages = [pin(path) for path in sorted(walk.OUT.glob("WALK_D*_*.json"))]
    walk.checkpoint("BULK_MANIFEST", walk_receipts=stages, replay=load(walk.OUT / "STAGE0.json")["replay"],
                    dependencies=load(walk.OUT / "WALK_RULE.json")["code"],
                    replay_command="/Users/vycdev/eyeloop/venv/bin/python -B scripts/bl1427_close.py replay replay_check",
                    note="Requires the named 1421 local runtime inputs and tables, clang++ and macOS libcompression. "
                         "Exact branch records and walk counts replay. Binary/debug signatures and runtime logs "
                         "can vary with paths, host and elapsed time.")


def fold():
    ledger, readme = LEDGER.read_text(), README.read_text()
    research = load(MAP)
    node = next(node for node in research["nodes"] if node["id"] == "tc-k0-unpowered-1234")
    evidence = node["evidence"]

    if "<!-- BEGIN_W4BLIND_1427 -->" not in ledger:
        block = f"""## Daily summary — November 18, 2026, step 1427

We followed the correct guesses in four practice puzzles to see when new letters first appeared.
Two puzzles each passed forty-three guesses with two possible answers before revealing a hidden letter.
Changing which guess came first made both of those puzzles branch more.
The correct text came back when we followed the answer key, and no order qualified for the timed trial.
Next we will test whether the known part of each message can reveal where to look for the first hidden letter.

<!-- BEGIN_W4BLIND_1427 -->
## Step 1427 — W4BLIND

|Tier 1 ID|Hypothesis and test|Result|
|---|---|---|
|1427-BLIND|Walk the four planted paths to measure how much branching occurs before language can rank a guess.|SIGNAL for the search bottleneck. fi0 and en1 both have 43 binary splits before any hidden letter is decided. The four full baseline walks recover their planted text.|
|1427-ORDER|Choose decisions that expose hidden text or that propagation forces and require 100-fold cuts on both stalled cases without hurting either comparison.|NOTHING under the frozen rule. All 3 orders increased blind branching on both stalled cases.|
|1427-HALF|Require 3 of 4 under C1 at 98% plus exact replay and null abstention.|UNRUN. No candidate passed the walk rule, so exactness search controls, the pilot, the panel and the null were withheld.|

{HEADER}
{DIVIDER}
{TRACKED}

[Report]({REPORT}) · [Receipts](../results/w4blind_1427_20261118/)

<!-- END_W4BLIND_1427 -->

"""
        ledger = block + ledger
    if "<!-- BEGIN_W4BLIND_1427 -->" not in readme:
        readme = readme.replace("# Noita Eye Messages\n\n",
                                "# Noita Eye Messages\n\n<!-- BEGIN_W4BLIND_1427 -->\n"
                                f"**W4 decision order, step 1427.** {SUMMARY} [Report](notes/{REPORT})\n"
                                "<!-- END_W4BLIND_1427 -->\n\n", 1)
        end = "|Date / step|Solver / version|Known|Development result|Budget per plant|\n|---|---|---|---|---|\n"
        assert readme.count(end) == 1
        readme = readme.replace(end, end + TRACKED + "\n", 1)
    own = dict(label="Step 1427 W4 forced walks and frozen selection stop", path=f"notes/{REPORT}")
    if own not in evidence:
        evidence.append(own)
        node["observed"] += f" Step 1427 W4BLIND. {SUMMARY}"
        research["history"].insert(0, dict(date=DATE, summary=f"Step 1427 W4BLIND. {SUMMARY}"))

    pending = walk.WORK / "pending"
    pending.mkdir(exist_ok=True)
    moved, running = [], []
    for path in sorted((ROOT / "notes/pending").glob("step*_IDEAS_ROWS.md")):
        match = re.fullmatch(r"step(\d+)_IDEAS_ROWS\.md", path.name)
        if not match:
            continue
        step = int(match.group(1))
        if step in (1425, 1426):
            running.append(path.name)
            continue
        spec = pin(path)
        marker = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        original = path.read_text().strip()
        body = re.sub(r"\]\((\.\./[^)]+)\)", lambda match: "](" + match[1][3:] + ")", original)
        if marker not in ledger:
            ledger += "\n\n" + marker + "\n" + body + "\n"
        lead = next((s for s in body.splitlines() if s and not s.startswith(("#", "|", "<", "["))),
                    f"Step {step} results are recorded in the shared ledger.")
        lead = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", lead).strip("*")
        reports = re.findall(r"\]\(([^/:()]+\.md)(?:#[^)]*)?\)", body)
        report = next((name for name in reports if name != "IDEAS.md" and (ROOT / "notes" / name).is_file()),
                      "IDEAS.md")
        link = f"notes/{report}"
        readme_marker = f"<!-- FOLDED_W4BLIND_{path.stem} -->"
        if readme_marker not in readme:
            readme = readme.replace("<!-- END_W4BLIND_1427 -->",
                                   f"- {lead} [Step {step}]({link}) {readme_marker}\n<!-- END_W4BLIND_1427 -->", 1)
        item = dict(label=f"Step {step} folded ledger row", path=link)
        if item not in evidence:
            evidence.append(item)
            research["history"].insert(1, dict(date=DATE, summary=f"Shared pending step {step} folded. {lead}"))
        saved = pending / path.name
        shutil.copyfile(path, saved)
        moved.append(dict(source=spec, archived=pin(saved)))
    LEDGER.write_text(ledger)
    README.write_text(readme)
    MAP.write_text(json.dumps(research, ensure_ascii=False, indent=2) + "\n")
    for item in moved:
        (ROOT / item["source"]["path"]).unlink()
    walk.checkpoint("PENDING_FOLD", items=moved, running_left_pending=running)


def close():
    walk.initialize()
    walk.before("STAGE5_START")
    audit()
    fold()
    walk.checkpoint("STAGE5", status="CLOSED", handoff=False, next=NEXT)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "replay":
        replay(sys.argv[2])
    else:
        close()
