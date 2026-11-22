"""Record, retain and report the synthetic W4 practice experiment."""
import re
import shutil
import subprocess

from cf1583_pins import pin
from fm1577_common import GIB, ROOT, awake, read, write
from sf1593_pins import OLD, OUT, PLANTS, PREVIOUS, WORK, checkpoint, deadline, prior_location, start, verify

CLOSED_NOTE = ROOT / "notes/STEERFOUR29_20261122.md"
LEDGER = ROOT / "notes/IDEAS.md"
SOURCE_URL = "../results/steerfour29_1593_20261122/"


def receipt(name):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else {}


def from_pin(spec):
    return read(ROOT / spec["path"]) if spec else {}


def retain():
    relocations = []
    removed = []
    archived_answer_seals = ("SEAL_dev-en-899-steer-en", "SEAL_1577-en-899-steer-en")
    if OLD.exists() and all((OUT / f"{name}.json").is_file() for name in archived_answer_seals):
        for spec in read(PREVIOUS / "RETENTION.json")["files"]:
            source = ROOT / spec["path"]
            rel = source.relative_to(OLD)
            if source.name.endswith(".answer.json"):
                target = WORK / "archive1590" / rel
            else:
                target = prior_location(rel)
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                verify(source, spec)
                shutil.copyfile(source, target)
            relocations.append(dict(archived=spec, retained=verify(target, spec)))
        assert not subprocess.check_output(["git", "ls-files", "--", str(OLD.relative_to(ROOT))]).strip()
        # All step 1590 manifest entries have exact copies in this lane.
        shutil.rmtree(OLD)
        removed.append(str(OLD.relative_to(ROOT)))

    for name in ("original-toys", "alloc-toys", "restart-toys", "alloc-screen", "restart-screen", "restart-retry-screen"):
        path = WORK / "outputs" / f"{name}.json"
        if path.exists():
            removed.append(str(path.relative_to(ROOT)))
            path.unlink()
    for path in sorted((WORK / "outputs").glob("*.json")):
        if path.name.endswith(("-c1-pool.json", "-pick.json", "-coupling.json")):
            continue
        data = read(path)
        if data.get("frontier") and data.get("state"):
            continue
        removed.append(str(path.relative_to(ROOT)))
        path.unlink()
    for folder in ("cache", "tmp"):
        path = WORK / folder
        if path.exists():
            shutil.rmtree(path)
            removed.append(str(path.relative_to(ROOT)))
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file() and path.name != ".gitignore"]
    return checkpoint("RETENTION", status="PINNED", files=files, removed=removed,
                      original_archive=relocations, retained_bytes=sum(row["bytes"] for row in files),
                      old_cache_removed=str(OLD.relative_to(ROOT)) in removed)


def fold_pending():
    handoffs = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "notes/pending/*_IDEAS_ROWS.md"], text=True).split("\0")
    entries, folded = [], []
    for rel in filter(None, handoffs):
        path = ROOT / rel
        if not path.exists():
            continue
        spec = pin(path)
        folded.append(spec)
        markdown = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", path.read_text().strip())
        entries.append(f"<!-- Folded {path.name} sha256 {spec['sha256']} -->\n\n{markdown}")
        path.unlink()
    if entries:
        with LEDGER.open("a") as stream:
            stream.write("\n\n" + "\n\n".join(entries) + "\n")
    return folded


def link(name, receipt_name):
    return f"[{name}]({SOURCE_URL}{receipt_name}.json)"


def next_task(status, rungs, pilot):
    if status == "STAGE0-FAIL":
        return "Resolve the named archived input mismatch and rerun the synthetic input replay before screening either memory remedy."
    if status == "STEER-MEMORY":
        return "Test whether smaller exact restart batches keep the same 899-letter search below 4 GiB through 300 seconds."
    if status == "SOUNDNESS_ALARM":
        return "Independently replay the shuffle witness against the frozen W4 packet and locate the source of the legal completion."
    if not rungs:
        return "Complete the pinned synthetic W4 panel from the last saved stage."
    best = max(row["qualifying"] for row in rungs.values())
    if best >= 3:
        return "Freeze a fresh four-plant practice test at the best rung, with forced letters and score guides derived from each packet."
    row = rungs["899"]["rows"].get("1577-fi", {})
    if row.get("prefix_status") in ("MEMORY_CAP", "TIME_CAP"):
        return "Test a compact exact prefix encoding on fresh Finnish practice plants at 899 known letters."
    if pilot == "STEER-OUTSCORED":
        return "Compare language scores on the certified development alternatives and freeze a new scoring rule before fresh practice."
    return "Test tighter exact five-gram bounds on the saved W4 frontiers, then check the search against exhaustive toys."


def report():
    stage0, stage1, stage2, stage3 = (receipt(f"STAGE{i}") for i in range(4))
    status = (stage3 or stage2 or stage1 or stage0).get("status", "INCOMPLETE")
    pilot = stage2.get("status")
    rungs = stage3.get("rungs", {})
    primary = from_pin(stage2.get("grade"))
    null = from_pin(stage2.get("null_grade"))
    intermediate = [read(p) for p in sorted(OUT.glob("RUN_*.json"))]
    runs = [row for row in intermediate if not row.get("aggregate")]
    cpu = sum(row["cpu_seconds"] for row in runs)
    elapsed = sum(row["elapsed_awake_seconds"] for row in runs)
    peak = max((row["peak_rss_bytes"] for row in runs), default=0)
    assert all(row["reaped"] for row in runs)
    retained = retain()
    folded = fold_pending()
    next_item = next_task(status, rungs, pilot)
    stage_number = max((i for i in range(4) if receipt(f"STAGE{i}")), default=None)
    tracked = []
    if "899" in rungs:
        row = rungs["899"]
        tracked.append(f"| W4 | Floor | 29 | Nine-message Eye geometry | Untied | 899 | {row['qualifying']}/4 ({row['tested']} tested) | 1,800 s English pilot, 900 s other phase B, 1,800 s for the missing prefix |")
    if "960" in rungs:
        row = rungs["960"]
        tracked.append(f"| W4 | Floor | 29 | Nine-message Eye geometry | Untied | 960 | {row['qualifying']}/4 ({row['tested']} rerun, {row['added_qualifying']} added) | 900 s phase A and 900 s phase B per rerun |")
    if not tracked:
        tracked.append("| W4 | Floor | 29 | Nine-message Eye geometry | Untied | 899 | Unmeasured | Stage stopped before the panel |")

    plan = start()
    text = ["# STEERFOUR29 · November 22, 2026", "", f"**{status}.**" + (f" Pilot verdict **{pilot}**." if pilot else ""),
            "", "| Law | Readers | Cards | Geometry | Resets | Known letters | Plants qualifying of 4 | Awake budget |",
            "| --- | --- | ---: | --- | --- | ---: | --- | --- |", *tracked, ""]
    inputs = receipt("STAGE0_PRECHECK")
    if stage0.get("status") == "PASS":
        keys = inputs["prefix_replay"]
        existing = "Development English, development Finnish and 1577 English"
        text.append(f"{existing} had 899-letter prefix keys. In total, {len(keys)} retained keys replayed all nine prefix messages each, {inputs['pool_replayed_messages']} archived pool messages replayed, and all 84 original toys matched brute force. "
                    + link("Input replays", "STAGE0_PRECHECK"))
    elif stage0:
        text.append(f"Stage 0 stopped on {stage0.get('error', 'the input precheck')}. " + link("Stage 0", "STAGE0"))
    text.append("")

    comparison = {}
    for remedy in ("alloc", "restart"):
        screen = receipt(f"SCREEN_{remedy}")
        if screen:
            comparison[f"R-{remedy}"] = screen
    if comparison:
        for remedy, screen in comparison.items():
            text.append(f"- {remedy} peaked at {screen['peak_rss_bytes']/GIB:.2f} GiB after {screen['elapsed_awake_seconds']:.1f} awake seconds. It closed {screen['nodes_closed']} frontier nodes and found {screen['texts_found']} texts at {screen['texts_per_cpu_second']:.4f} texts per CPU second. "
                        + link("RSS screen", f"SCREEN_{remedy.removeprefix('R-')}"))
        text.append("")
        initial = receipt("SCREEN_restart_INITIAL")
        if initial:
            text += [f"The first restart screen stopped at {initial['elapsed_awake_seconds']:.1f} seconds when a batch hit its time watchdog. "
                     "The controller was corrected to continue from the last certified checkpoint and the full screen was rerun. "
                     + link("First screen", "SCREEN_restart_INITIAL"), ""]
        if stage1.get("remedy"):
            text += [f"Both remedies matched exhaustive top texts and scores on all 84 toys, including 34 impossible cases. "
                     f"The panel used {stage1['remedy']} for hidden letters and the allocator setting for prefix searches. "
                     + link("Frozen choice and pins", "STAGE1"), ""]

    if primary:
        best = primary["best_steered"]
        planted = primary["planted_score"]
        interval = [stage2["search"][k] for k in ("lower", "upper")]
        fmt = lambda x: f"{x:.6f}" if x is not None else "no incumbent"
        pick = primary["pick"]
        pick_desc = f"selected {pick['correct']}/1,027, with exact replay on nine messages" if pick else "abstained"
        best_desc = f"{best['steering_score']:.6f} ({best['correct']}/1,027)" if best else "no steered witness"
        text += [f"Development English at 899 scored {planted:.6f} on the planted text and {best_desc} on the best steered text. "
                 f"The final interval was [{fmt(interval[0])}, {fmt(interval[1])}]. C1 {pick_desc}. "
                 + link("Pilot grades", "GRADE_dev-en-899-steer-en"), ""]
    if null:
        text += [f"The 899 Finnish suffix shuffle returned {null.get('witnesses', null['count'])} legal texts in the 600-second trial. "
                 + link("Matched shuffle", "GRADE_dev-fi-shuffle-899-steer-fi"), ""]

    if rungs:
        labels = {"dev-en": "Development English", "dev-fi": "Development Finnish",
                  "1577-en": "1577 English", "1577-fi": "1577 Finnish"}
        text += ["| Known | Practice plant | Prefix | Hidden-letter search | C1 result |",
                 "| ---: | --- | --- | --- | --- |"]
        for rung, row in rungs.items():
            for name in PLANTS:
                if name not in row["rows"]:
                    continue
                case = row["rows"][name]
                graded = from_pin(case["grade"])
                pick = graded.get("pick")
                value = f"{pick['correct']}/1,027" if pick else "Abstained"
                value += " qualified" if case["qualifies"] else ""
                text.append(f"| {rung} | {labels[name]} | {case['prefix_status']} | {case['phase_b_status']} | {value} |")
        text.append("")
        text.append((("The 960 row carries successful 899 picks forward and reruns only earlier failures. " if "960" in rungs else "")
                     + "The separate step 1583 Finnish exact read bypassed C1. ") + link("Panel receipts", "STAGE3"))
        text.append("")
        matched = stage3.get("matched_control") or {}
        if "tag" in matched:
            g = from_pin(matched["grade"])
            text += [f"The full 960 matched suffix shuffle on {matched['tag']} returned {g.get('witnesses', g['count'])} legal texts. "
                     + link("Matched trial", "STAGE3"), ""]
        for drop in stage3.get("dropped", []):
            text.append(f"- {drop['tag']} was skipped after the remaining awake budget fell below the required {drop['required_awake_seconds']} seconds with the reserved time.")
        if stage3.get("dropped"):
            text.append("")
    text += [f"Started at {plan['start_utc']}, with {plan['free_bytes']/GIB:.1f} GiB of free disk. The {len(runs)} reaped children used {cpu:,.1f} CPU seconds over {elapsed:,.1f} summed child awake seconds. Peak RSS across all trials was {peak/GIB:.2f} GiB. "
             f"The retained inputs, keys, pools, picks, coupling maps and manifests support replay and another synthetic trial. "
             f"This panel earns zero owner-gate credit. {link('Retention', 'RETENTION')}",
             "", f"NEXT: {next_item}", ""]
    assert not CLOSED_NOTE.exists(), CLOSED_NOTE
    CLOSED_NOTE.write_text("\n".join(text))

    tested_count = rungs.get("899", {}).get("tested", 0)
    best_count = max((r["qualifying"] for r in rungs.values()), default=0)
    readable_sentence = (f"The original chooser recovered qualifying text on {best_count} of the four practice puzzles at the best tested setting."
                         if tested_count else "The run ended before the four practice puzzles could be graded.")
    null_sentence = ("The matched shuffle yielded a legal text and triggered a soundness check."
                     if status == "SOUNDNESS_ALARM" else "The matching shuffled practice input yielded no legal text."
                     if null else "The shuffled practice test was pending when the run stopped.")
    next_plain = ("The next test should try the method on newly generated practice messages."
                  if best_count >= 3 else "The next test should address where the solver ran out of room or time.")
    summary = ["## Daily summary — November 22, 2026, step 1593", "",
               "We tested two ways to keep a puzzle solver within its memory allowance.",
               "We checked recovered practice messages against the original texts letter by letter.",
               readable_sentence, null_sentence, next_plain, "",
               "## Step 1593 · STEERFOUR29", "",
               "| Tier 1 ID | Hypothesis | Expected observation | Test | Result |",
               "| --- | --- | --- | --- | --- |",
               f"| 1593-W4-MEMORY | Exact search can use less memory. | Same toy results and lower peak memory. | Compare a fresh-process frontier with the allocator setting. | {stage1.get('status', 'Unmeasured')}. {stage1.get('remedy', '')} chosen when a screen passed. [Report](STEERFOUR29_20261122.md) |",
               f"| 1593-W4-PANEL | One frozen language chooser can read withheld letters across four plants. | A qualifying replay on each plant and an empty matched shuffle. | Score the top 20 exact texts, seal the chooser output, then check the hidden letters. | {status}. {best_count}/4 at the best tested rung. UNCLEAR for the Eye puzzle. [Report](STEERFOUR29_20261122.md) |",
               "", "<!-- End step 1593 ledger rows -->", "", ""]
    LEDGER.write_text("\n".join(summary) + LEDGER.read_text())
    assert awake() < deadline()
    return checkpoint("RESULT", status=status, pilot=pilot, last_stage=stage_number,
                      chosen_remedy=stage1.get("remedy"), rungs=rungs, screens=comparison,
                      cpu_seconds=cpu, child_awake_seconds=elapsed, children=len(runs), peak_rss_bytes=peak,
                      null_899=null, primary=primary, retention=pin(OUT / "RETENTION.json"),
                      retained_bytes=retained["retained_bytes"], old_cache_removed=retained["old_cache_removed"],
                      folded=folded, next=next_item, owner_gate_credits=0)


if __name__ == "__main__":
    report()
