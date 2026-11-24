"""Write the hidden-letter practice report, fold Tier 1 notes and publish."""

import json
from pathlib import Path
import subprocess
import sys

from ft1578_runtime import ROOT, environment, pin, read
from hl1720_read import PHASES
from hl1720_run import LANGUAGES, OUT, WORK, checkpoint, git, publish, remaining

NOTE = ROOT / "notes/HIDDEN83_20261124.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
HTML = ROOT / "research-map.html"
ONE_GIB = 1 << 30


def resources(stage2, stage3):
    groups = {}
    for path in sorted(OUT.glob("*_TIMINGS.json")):
        groups[path.stem] = list(read(path).values())
    workers = [row for group in groups.values() for row in group]
    assert all(row["reaped"] for row in workers)
    return checkpoint("RESOURCES", status="REAPED", workers=len(workers),
                      worker_cpu_seconds=sum(row["cpu_seconds"] for row in workers),
                      per_group={group: dict(children=len(rows),
                           cpu_seconds=sum(row["cpu_seconds"] for row in rows),
                           peak_rss_bytes=max(row["peak_rss_bytes"] for row in rows))
                           for group, rows in groups.items() if rows},
                      rank_audit_cpu_seconds=stage2["oracle_cpu_seconds"] +
                          stage3["controller_cpu_seconds"],
                      peak_rss_bytes=max(row["peak_rss_bytes"] for row in workers),
                      peak_sampled_threads=max(row["peak_sampled_threads"] for row in workers))


def retain():
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    before = sum(path.stat().st_size for path in files)
    remaining_bytes = before
    removed = []
    if before > ONE_GIB:
        disposable = [p for p in files if p.name.endswith(".npz") and ".selected." not in p.name]
        disposable += [p for p in files if WORK / "tmp" in p.parents or p.suffix == ".native"]
        for path in sorted(disposable, key=lambda p: -p.stat().st_size):
            if remaining_bytes <= ONE_GIB:
                break
            spec = pin(path)
            path.unlink()
            remaining_bytes -= spec["bytes"]
            removed.append(spec)
    kept = [pin(path) for path in files if path.exists()]
    return checkpoint("RETENTION", status="RECORDED", before_bytes=before, kept_bytes=remaining_bytes,
                      removed=removed, files=kept,
                      downstream="Keep both hl1720_hidden-*.selected.json/.npz pairs and STAGE2 per-start scores for a later sealed 83-card run.",
                      regeneration=read(OUT / "FREEZE.json")["commands"],
                      dependencies="Use the step 1716 retained opened packets and roots, step 1705 schedule and step 1710/1715 native assets pinned in STAGE0 and FREEZE. Pilot controls use recorded sources and seeds. Runtime fields may vary.")


def write_report(frozen, pilot, stage2, stage3, resource, retention):
    rank_only = stage3["status"] == "RANK_AUDIT"
    reads = stage3["qualifying_reads"]
    if reads:
        solved = [name for tag, name in zip(LANGUAGES, ("English", "Finnish"), strict=True)
                  if stage3["cases"].get(tag, {}).get("qualifies")]
        answer = (f"Readable {' and '.join(solved)} practice text passed. "
                  "Each verified key reproduced all nine messages.")
    else:
        answer = "No readable text was recovered from the two 83-card practice puzzles with 67 hidden letters."
    case_rows, pilot_rows, diagnostic, missing = [], [], [], {}
    descriptions = {}
    names = dict(zip(LANGUAGES, ("English", "Finnish"), strict=True))
    for tag in LANGUAGES:
        row = stage2["cases"][tag]
        choice = row["selected"]
        descriptors = descriptions[tag] = dict(language=names[tag], finished=row["finished"],
                    start=row["chosen"], hits=choice["supplied_replay"], wrong=choice["wrong_used_rows"],
                    used=choice["used_rows"], names=choice["wrong_names"], stored=choice["stored_used_rows"])
        missing[tag] = sorted(r["full_rank"] for r in choice["candidate_ranks"].values()
                              if r["used_supplied"] and r["stored_rank"] is None)
        case_rows.append("| {language} | {finished}/16 | {start} | {hits}/960 | {wrong}/{used} | {names}/83 | {stored}/{used} |".format(**descriptors))
        if rank_only:
            v2 = stage3["cases"][tag]
            diagnostic.append(f"| {names[tag]} | {v2['top_rows']['128']}/{choice['used_rows']} "
                              f"| {v2['top_rows']['1024']}/{choice['used_rows']} "
                              f"| {v2['name_first_unique']}/83 | {v2['name_first_with_ties']}/83 "
                              f"| {v2['name_top5_guaranteed']}–{v2['name_top5_possible']}/83 |")
        elif tag in stage3["cases"]:
            outcome = stage3["cases"][tag]
            score = outcome.get("score")
            result = f"{score['correct']:,}/1,027 letters, nine exact replays" if score else "no legal key"
            if score and score["residuals"]:
                result += f" and {len(score['residuals'])} certified equivalent letter difference"
            phases = ", ".join(f"{phase.replace('_', ' ')} {outcome['trials'][phase]['status']} "
                               f"({outcome['trials'][phase]['timing']['awake_seconds']:.1f} s)"
                               for phase in PHASES if phase in outcome["trials"])
            gain = ""
            if (outcome["trials"].get("v2") or {}).get("status") == "IMPROVED":
                rerank = read(ROOT / outcome["trials"]["v2"]["raw"]["path"])
                gain = f" V2 raised supplied replay from {rerank['before']} to {rerank['after']}."
            diagnostic.append(f"- {names[tag]} had {result}. {phases}.{gain}")
    for label, row in sorted(pilot["cases"].items()):
        timing, oracle = row["timing"], row.get("oracle")
        progress = " → ".join(str(item["supplied_replay"]) for item in row["progress"]
                              if item.get("phase") != "published")
        counts = "—"
        if oracle:
            covered = sum(v["used_supplied"] and v["stored_rank"] is not None
                          for v in oracle["candidate_ranks"].values())
            counts = f"{oracle['wrong_used_rows']}/{oracle['used_rows']} rows, {oracle['wrong_names']}/83 names, {covered}/{oracle['used_rows']} stored"
        pilot_rows.append(f"| {label[-2:]} | {timing['cpu_seconds']:.2f} | {timing['awake_seconds']:.2f} | {progress} | {counts} |")
    cap = frozen["cpu_cap_seconds"]
    forecast = frozen["forecast_awake_seconds"]["hidden-fi"]
    start = read(OUT / "START.json")["start_utc"]
    elapsed = 14400 - remaining()
    memory = resource["peak_rss_bytes"] / ONE_GIB
    overshoot = (" The sampled watchdog stopped ranked searches after their recorded peaks "
                 "crossed the 5 GiB limit." if memory > 5 else "")
    bytes_mib = retention["kept_bytes"] / (1 << 20)
    revision = read(OUT / "FREEZE_PUSH.json")["revision"][:9]
    if rank_only:
        v2 = stage3["cases"]
        top_pair = tuple(v2[tag]["top_rows"]["1024"] for tag in LANGUAGES)
        next_task = ("Test answer-free reset-name reassignment followed by v2 row ranking on fresh 83-card "
                     "practice puzzles with 960 supplied letters.")
        next_sentence = "The next experiment will try rebuilding the starting card names from the clues before ranking move rules."
        stage3_body = (
            "Both selected proposals exceeded 12 wrong used rows, so the run measured candidate ranks. "
            "The diagnostic used one frozen v2 score pass on each selected guess. Each row was ranked "
            "against its full legal menu. The reset-name ranking used the first sighting of each glyph "
            "per message and the root domains, with ties reported as ranges.\n\n"
            "| Language | Planted used rows in v2 top 128 | v2 top 1,024 | Planted reset names ranked first alone | First including ties | Top five with ties |\n"
            "| --- | ---: | ---: | ---: | ---: | ---: |\n" + "\n".join(diagnostic)
            + "\n\nAmong reset names the selected proposals had wrong, the planted name ranked first alone for "
            + f"{v2['hidden-en']['wrong_name_first_unique']} English and "
            + f"{v2['hidden-fi']['wrong_name_first_unique']} Finnish slots.")
        read_summary = (f"The wider list captured {top_pair[0]} planted English rows and "
                        f"{top_pair[1]} planted Finnish rows at a cutoff of 1,024.")
        stage3_ledger = (
            f"Report-only. The v2 top 128 contains {v2['hidden-en']['top_rows']['128']} English and "
            f"{v2['hidden-fi']['top_rows']['128']} Finnish planted rows. {read_summary}")
    else:
        next_task = ("Run a fresh sealed 83-card panel at 960 supplied letters with matched shuffles, "
                     "using the 420-CPU-second proposals and exact repair before ranked search." if reads else
                     "Measure where the bounded 83-card whole-message search first loses the planted path.")
        next_sentence = ("The next experiment will check the method on fresh practice puzzles and shuffled copies."
                         if reads else "The next experiment will locate where the search loses the correct reading.")
        stage3_body = "\n".join(diagnostic)
        read_summary = f"The reading stage yielded {reads} qualifying practice texts."
        stage3_ledger = read_summary
    finished_summary = ". ".join(
        f"{row['language']} {row['finished']}/16, replay {row['hits']}/960, "
        f"{row['wrong']}/{row['used']} wrong rows, {row['names']}/83 wrong names, "
        f"{row['stored']}/{row['used']} planted rows stored" for row in descriptions.values()) + "."
    en, fi = (descriptions[tag] for tag in LANGUAGES)
    if en["finished"] == fi["finished"] == 16:
        completed_guesses = "All sixteen starting guesses finished for each practice puzzle."
    else:
        completed_guesses = (f"We finished {en['finished']} English and {fi['finished']} Finnish "
                             "starting guesses out of sixteen per puzzle.")
    best_guesses = (f"The best English guess matched {en['hits']} of 960 supplied letters, "
                    f"and the best Finnish guess matched {fi['hits']}.")
    daily_reads = []
    for tag in LANGUAGES:
        trial = stage3["cases"].get(tag, {})
        score = trial.get("score")
        if trial.get("qualifies") and score:
            right = score["correct"]
            detail = ("all 1,027 letters" if right == 1027 else
                      f"{right:,} of 1,027 letters and reproduced all nine messages under a legal key")
            daily_reads.append(f"The {names[tag]} reading recovered {detail}.")
        else:
            daily_reads.append(f"The {names[tag]} search yielded no verified reading.")
    missing_ranks = []
    for tag in LANGUAGES:
        ranks = [f"{rank:,}" for rank in missing[tag]]
        missing_ranks.append(f"{' and '.join(ranks) or 'none'} for {names[tag]}")
    absent = ", and ".join(missing_ranks)
    report = f"""# Hidden letters with 83 cards · Step 1720

**{answer}** {finished_summary} [Per-start scores](../results/hidden83_1720_20261124/STAGE2.json)

The precheck replayed one sealed 1716 witness, one archived 1713 witness and a fresh known-key plant with 960 supplied letters. Each reproduced all nine messages in both directions. Both opened packets and all four archived proposals matched their recorded hashes. [Precheck](../results/hidden83_1720_20261124/STAGE0.json)

| English pilot start | CPU seconds | Awake seconds | Supplied matches at iterations 1, 40, 80, 120 and 160 | Final ground-truth audit |
| --- | ---: | ---: | --- | --- |
{chr(10).join(pilot_rows)}

The two pilot starts had previously capped at 210 awake seconds. Progress sampling is included in the worker CPU times. The pilot set a {cap}-CPU-second ceiling, pushed at `{revision}` before the remaining proposals ran. English ran first. Finnish admission used the {forecast:,}-awake-second forecast and the 75-minute reserve. Selection used supplied replay, then lower smoothing loss, then earlier start index. [Pilot telemetry](../results/hidden83_1720_20261124/STAGE1.json) · [Budget freeze](../results/hidden83_1720_20261124/FREEZE.json) · [Finnish admission](../results/hidden83_1720_20261124/FINNISH_ADMISSION.json)

| Language | Starts finished | Selected start | Supplied replay | Wrong used rows | Wrong reset names | Planted used rows stored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(case_rows)}

A used row acts before a later supplied letter. The planted rows missing from the stored top 128 ranked {absent} in their full menus.

{stage3_body} [Read-stage receipt](../results/hidden83_1720_20261124/STAGE3.json)

The run started at {start}. By closeout, {elapsed / 60:.1f} awake minutes had elapsed. New workers used {resource['worker_cpu_seconds']:,.2f} CPU seconds and peaked at {memory:.2f} GiB per child.{overshoot} Selection and grading audits recorded another {resource['rank_audit_cpu_seconds']:.2f} CPU seconds. The local {bytes_mib:.1f} MiB includes the selected proposals, their weights and all new completed starts below the cleanup limit. The per-start scores are committed for a later sealed panel. This opened practice run leaves the sealed record at 83 cards with all 1,027 letters supplied and the hidden-letter record at its prior level. [Resources](../results/hidden83_1720_20261124/RESOURCES.json) · [Retained files](../results/hidden83_1720_20261124/RETENTION.json) · [Sealed 83-card grades](../results/sealed83_1716_20261124/STAGE2.json)

NEXT: {next_task}
"""
    NOTE.write_text(report)
    ledger = f"""## Daily summary — November 24, 2026 UTC, step 1720

{completed_guesses}
{best_guesses}
{daily_reads[0]}
{daily_reads[1]}
{next_sentence}

## Step 1720 · HIDDEN83

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1720-CPU | Give two previously capped English starts up to 1,200 CPU seconds and use their times to fix the remaining budget. | The frozen budget was {cap} CPU seconds per new start. |
| 1720-PROPOSAL | Select the English and Finnish starts by supplied-letter replay and compare the selected keys to the planted keys. | {finished_summary} |
| 1720-HIDDEN | Try the frozen reading pipeline on eligible guesses or measure v2's planted-key ranks when both guesses are far. | {stage3_ledger} |

[Report](HIDDEN83_20261124.md)

"""
    return ledger, f"Step 1720 HIDDEN83. {answer} {finished_summary} {read_summary}"


def fold(ledger_prefix, map_summary):
    base = LEDGER.read_text()
    remote = git("ls-tree", "-r", "--name-only", "origin/main", "notes/pending", capture=True).stdout
    pending = {ROOT / path for path in remote.splitlines()
               if Path(path).name.endswith("_IDEAS_ROWS.md")}
    directory = ROOT / "notes/pending"
    pending.update(directory.glob("*_IDEAS_ROWS.md"))
    additions = []
    for path in sorted(pending):
        if not path.is_file():
            continue
        spec = pin(path)
        marker = f"<!-- FOLDED1720 {spec['path']} {spec['sha256']} -->"
        if spec["sha256"] not in base:
            additions.append(f"{marker}\n{path.read_text().rstrip()}\n\n")
        path.unlink()
    if ledger_prefix:
        assert "## Step 1720 · HIDDEN83" not in base
        ledger_prefix = ledger_prefix.rstrip() + "\n\n"
    if ledger_prefix or additions:
        if ledger_prefix:
            base = ledger_prefix + "".join(additions) + base
        else:
            split = base.find("\n## Daily summary", 1)
            base = base[:split] + "\n" + "".join(additions) + base[split:] if split >= 0 else base + "\n" + "".join(additions)
        LEDGER.write_text(base)
    if map_summary:
        data = read(MAP)
        node, = [node for node in data["nodes"] if any(e.get("path") == "notes/SEALED83_20261124.md"
                                                       for e in node.get("evidence", ())) ]
        evidence = [
            dict(label="Step 1716 independent grades for the sealed 83-card whole-text panel",
                 path="results/sealed83_1716_20261124/STAGE2.json"),
            dict(label="Step 1720 opened 83-card hidden-letter practice", path=str(NOTE.relative_to(ROOT))),
        ]
        known = {e["path"] for e in node["evidence"]}
        node["evidence"].extend(e for e in evidence if e["path"] not in known)
        node["observed"] += " " + map_summary
        MAP.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    for command in ((sys.executable, "-B", "scripts/build_research_map.py"),
                    ("node", "tests/test_research_map.cjs")):
        subprocess.run(command, cwd=ROOT, check=True, timeout=60)
    return pending


def close():
    assert remaining() > 0
    git("pull", "--rebase", "origin", "main")
    checkpoint("CLOSEOUT_START", status="RUNNING")
    freeze, pilot, stage2, stage3 = (read(OUT / f"{name}.json")
                                     for name in ("FREEZE", "STAGE1", "STAGE2", "STAGE3"))
    resource = resources(stage2, stage3)
    retention = retain()
    ledger, map_summary = write_report(freeze, pilot, stage2, stage3, resource, retention)
    pending = fold(ledger, map_summary)
    checkpoint("CLOSEOUT", status="VERIFIED", folded_pending=sorted(str(p.relative_to(ROOT)) for p in pending),
               readable=stage3["qualifying_reads"],
               whole_text_map_receipt="results/sealed83_1716_20261124/STAGE2.json")
    paths = [OUT, NOTE, LEDGER, MAP, HTML, ROOT / "scripts/hl1720_close.py", *sorted(pending)]
    revision = publish("Report the 83-card hidden-letter proposal and glyph ranks", paths)
    print(revision, flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
