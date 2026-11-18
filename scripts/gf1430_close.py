"""Publish the completed screen and fold eligible shared ledger rows."""
import json
import posixpath
import re
import shutil

import bl1427_run as watchdog
from gf1430_inputs import CASES, OUT, ROOT, WORK
from lb1394_common import load, pin

DATE = "2026-11-18"
REPORT = "GAPFILL_20261118.md"
NEXT = ("On four fresh 29-card L1249 practice sets, distribute the same 385 known letters "
        "as anchors and repeat the frozen two-sided ranking screen.")
SUMMARY = ("All four three-eighths-known practice sets had nine hidden tails and zero gaps between "
           "known letters. The frozen screen stopped before the pilot.")
TRACKED = ("|2026-11-18 / 1430|L1249 gap-fill, 29 cards, names and moves unknown, supplied readers|"
           "3/8 (385/1,027)|0/4 eligible for continuation. Recovery panel unrun.|"
           "565 s cap per practice control|")
HEADER = ("|Date / step|Solver and settings|Known|Development result|Budget|\n"
          "|---|---|---|---|---|")
TAG = "GAPFILL_1430"

watchdog.WORK = WORK
watchdog.OUT = OUT


def child_receipt():
    archive = WORK / "receipts"
    archive.mkdir(exist_ok=True)
    for kind in ("CHILD", "LAUNCH"):
        for path in OUT.glob(f"{kind}_*.json"):
            path.replace(archive / path.name)

    def collect(kind):
        return {path.stem.removeprefix(kind + "_"): load(path)
                for path in sorted(archive.glob(f"{kind}_*.json"))}

    launches, children = collect("LAUNCH"), collect("CHILD")
    assert launches.keys() == children.keys()
    assert all(children[tag]["launch_free_bytes"] == entry["free_bytes"]
               for tag, entry in launches.items())
    assert all(entry["returncode"] == 0 and entry["watchdog"] is None for entry in children.values())
    return watchdog.checkpoint("CHILDREN", launches=launches, reaps=children,
                               minimum_launch_free_bytes=min(r["free_bytes"] for r in launches.values()),
                               max_sampled_rss_bytes=max(r["peak_rss_bytes"] for r in children.values()))


def finish_report(screen, stage0, children):
    values = []
    for tag in CASES:
        row = screen["cases"][tag]
        control = row["left_control"]
        assert row["bounded_runs"] == 0 and len(row["unbounded_runs"]) == 9
        values.append(f"|{tag}|0 / 9|— / —|—|{control['cost_bits']:.2f}|"
                      f"{control['decisions']} / {control['forced']}|")
    start = load(OUT / "START.json")
    toy = stage0["toy"]
    ref = "../results/gapfill_1430_20261118"
    section = f"""# GAPFILL · step 1430

**Readable synthetic text appeared in all four supplied-key controls.** The recovery question
remains unanswered. {SUMMARY} The supplied-key controls recovered all 1,027
characters each and independently re-encrypted all nine messages.

We reused the step-1428 indexed propagator with the complete L1249 row catalogue
(identity, 3-cycles and two disjoint swaps, with the no-repeat rule). On seven cards,
brute force and the restricted engine agreed on {toy['solution_count']} solution among
{toy['compared_keys_after_first_emissions']:,} candidate keys after the first emissions.
A different legal row was UNSAT with the other key entries fixed. The first
5,000 records of the step-1428 English value-first walk matched exactly. On the
toy's {toy['gap_check']['bounded_runs']} two-sided gaps, the order of all
{toy['gap_check']['scored_fillings']} fillings matched independent scoring and every
planted filling survived propagation. [Exactness checks]({ref}/STAGE0.json)

|Practice set|Bounded gaps / tails|Planted raw / surviving gap ranks|Gap cost, bits|Left-only tail cost, bits|Letter decisions / forced|
|---|---:|---:|---:|---:|---:|
{chr(10).join(values)}

Each input supplies the first 385 characters across nine messages and leaves
642 characters in terminal runs of 61–85 characters. The step-1413 base packets
and answers were regenerated from public prose and the original seeds and
matched their historical hashes byte for byte. The frozen R2 order-4 tables
score only gaps with supplied letters on both sides. The top 1, 10 and 100
shares, matched-position rank cost and cost improvement are undefined on all
four sets. The left-only costs are sums of log₂ surviving ranks over each entire
tail, using the step-1428 order-5 rule and following the planted letters. The
forced letters contribute zero bits. The continuation rule required at least
95% top-2,000 coverage and a 7-bit improvement in at least three sets. Zero
qualified. [Input pins]({ref}/INPUTS.json) · [Frozen rule]({ref}/SCREEN_FREEZE.json) · [Rank summaries]({ref}/STAGE1.json)

|Panel|C1|R2|Guarded R0|
|---|---|---|---|
|EN_a, EN_c, en1, fi0|Unrun|Unrun|Unrun|
|Step-1400 shuffle|Unrun|Unrun|Unrun|

The best-first build, the EN_a and fi0 pilots, and the full panel remained
behind the screen rule. No fresh gate, handoff or Eye-input run occurred.

{HEADER}
{TRACKED}

Started at 17:48:18 UTC with {start['initial_free_bytes'] / (1 << 30):.1f} GiB free.
All {len(children['reaps'])} children were timed and reaped, with at most two
concurrent workers, a 4 GiB memory watchdog and a 6 GiB disk floor.
[Child receipts]({ref}/CHILDREN.json)

NEXT: {NEXT}
"""
    (ROOT / "notes" / REPORT).write_text(section)


def fold():
    ledger_path, readme_path, map_path = (ROOT / path for path in
                                         ("notes/IDEAS.md", "README.md", "data/research-map.json"))
    ledger, readme, mapping = ledger_path.read_text(), readme_path.read_text(), load(map_path)
    node = next(n for n in mapping["nodes"] if n["id"] == "tc-k0-unpowered-1234")
    marker = f"<!-- BEGIN_{TAG} -->"
    if marker not in ledger:
        ledger = f"""## Daily summary — November 18, 2026, step 1430

We checked whether clues on both sides of a blank would help us fill in missing letters.
All four practice sets supplied letters only at the beginning of each message.
We replayed every practice message when given the correct card setup and moves.
The planned search stopped because there were no blanks with clues on both sides.
Next we will try new practice sets with the same number of clues spread across each message.

{marker}
## Step 1430 · GAPFILL

|Tier 1 ID|Hypothesis and test|Result|
|---|---|---|
|1430-EXACT|Restrict the indexed propagator to L1249, then compare known keys, a wrong row and a seven-card brute-force oracle.|PASS. Four 1,027-character replays, one wrong legal row UNSAT, one toy solution matched and 5,000 earlier walk records reproduced.|
|1430-RANK|Two-sided scoring and propagation should put the planted run in the top 2,000 at least 95% of the time and lower cost by 7 bits.|UNCLEAR. All four masks contain zero bounded gaps, so the frozen rule stopped the search. The left-only tail controls ran on all four sets.|
|1430-PANEL|Recover at least 98% with a legal certificate on three of four plants under C1 and keep the null clean.|UNRUN under the screen rule. No gate credit.|

{HEADER}
{TRACKED}

[Report]({REPORT}) · [Receipts](../results/gapfill_1430_20261118/)
<!-- END_{TAG} -->

""" + ledger
    if marker not in readme:
        readme = readme.replace("# Noita Eye Messages\n\n", f"""# Noita Eye Messages

{marker}
**Three-eighths-known gap-fill, step 1430.** {SUMMARY} [Report](notes/{REPORT})
<!-- END_{TAG} -->

""", 1)
        heading = ("|Date / step|Solver / version|Known|Development result|Budget per plant|\n"
                   "|---|---|---|---|---|\n")
        assert readme.count(heading) == 1
        readme = readme.replace(heading, heading + TRACKED + "\n", 1)
    evidence = dict(label="Step 1430 L1249 gap-fill framing and rank screen", path=f"notes/{REPORT}")
    if evidence not in node["evidence"]:
        node["evidence"].append(evidence)
        node["observed"] += " Step 1430 GAPFILL. " + SUMMARY
        mapping["history"].insert(0, dict(date=DATE, summary=f"Step 1430 GAPFILL. {SUMMARY}"))

    archive = WORK / "pending"
    archive.mkdir(exist_ok=True)
    folded, skipped = [], []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        match = re.fullmatch(r"step(\d+)_IDEAS_ROWS\.md", path.name)
        step = match[1] if match else path.stem
        if step in ("1426", "1429"):
            skipped.append(path.name)
            continue
        spec = pin(path)
        stamp = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"

        def relative(match):
            target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
            return "](" + posixpath.relpath(target, "notes") + ")"

        body = re.sub(r"\]\((\.\./[^)]+)\)", relative, path.read_text().strip())
        if stamp not in ledger:
            ledger += f"\n\n{stamp}\n{body}\n"
        lead = next((line for line in body.splitlines() if line and not line.startswith(("#", "|", "<", "["))),
                    f"Step {step} results are in the shared ledger.")
        lead = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", lead).strip("*")
        reports = re.findall(r"\]\(([^/:()]+\.md)(?:#[^)]*)?\)", body)
        report = next((name for name in reports if name != "IDEAS.md" and (ROOT / "notes" / name).is_file()),
                      "IDEAS.md")
        link = f"notes/{report}"
        readme_marker = f"<!-- FOLDED_{TAG}_{path.stem} -->"
        if readme_marker not in readme:
            close = f"<!-- END_{TAG} -->"
            readme = readme.replace(close, f"- {lead} [Step {step}]({link}) {readme_marker}\n{close}", 1)
        evidence = dict(label=f"Step {step} folded ledger row", path=link)
        if evidence not in node["evidence"]:
            node["evidence"].append(evidence)
            mapping["history"].insert(1, dict(date=DATE, summary=f"Shared pending step {step} folded. {lead}"))
        dest = archive / path.name
        shutil.copyfile(path, dest)
        folded.append(dict(source=spec, archived=pin(dest)))
    ledger_path.write_text(ledger)
    readme_path.write_text(readme)
    map_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n")
    for entry in folded:
        (ROOT / entry["source"]["path"]).unlink()
    watchdog.checkpoint("PENDING_FOLD", folded=folded, skipped_by_request=skipped,
                        excluded_steps=["1426", "1429"])


def main():
    watchdog.initialize()
    screen = load(OUT / "STAGE1.json")
    assert screen["status"] == "STOP_SCREEN_RULE"
    for stage in (2, 3, 4):
        watchdog.before(f"STAGE{stage}_START")
        watchdog.checkpoint(f"STAGE{stage}", status="WITHHELD_BY_SCREEN_RULE", solver_calls=0)
    watchdog.before("STAGE5_START")
    children = child_receipt()
    finish_report(screen, load(OUT / "STAGE0.json"), children)
    fold()
    files = [WORK / "gapfill", WORK / "gapfill.cpp"]
    for name in ("inputs", "outputs", "sources", "receipts", "pending", "tmp"):
        files.extend(path for path in sorted((WORK / name).iterdir()) if path.is_file())
    watchdog.checkpoint("BULK_MANIFEST", files=[pin(path) for path in files],
                        python="/Users/vycdev/eyeloop/venv/bin/python",
                        regenerate=["scripts/gf1430_run.py stage0", "scripts/gf1430_run.py freeze",
                                    "scripts/gf1430_run.py screen", "scripts/gf1430_close.py"],
                        requirements="Prior 1428 replay and lane-2 1400 practice inputs and models "
                                     "pinned in STAGE0 and INPUTS. COPYRUNG uses pinned public "
                                     "book bodies and its original seeds. Replays need a new "
                                     "local START clock and a pushed screen freeze.")
    watchdog.checkpoint("STAGE5", status="CLOSED", tracked_row=TRACKED, next=NEXT,
                        fresh_gate_handoff=False, report=pin(ROOT / "notes" / REPORT))


if __name__ == "__main__":
    main()
