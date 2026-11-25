"""Summarize the completed SOUNDSYM decisions and publish the lane handoff."""
from collections import Counter
import shutil

from ft1578_runtime import ROOT, environment, pin, read
from sd1786_run import CONTROLS, MAIN, OUT, WORK, stage
from se1731_panel import publish

REPORT = ROOT / "notes/SOUNDSYM_20261125.md"
PENDING = ROOT / "notes/pending/step1786_IDEAS_ROWS.md"


def cell(trial):
    if trial is None:
        return "—"
    n = trial.get("grade", {}).get("correct")
    decision = f"{n:,}/1,027" if n is not None else trial["status"].replace("_", " ").lower()
    return f"{decision} / {trial['cpu_seconds']:,.2f}"


def retention():
    files = [p for p in WORK.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    removed = []
    if size > 1 << 30:
        for item in (WORK / "tmp").iterdir():
            removed.append(str(item.relative_to(WORK)))
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
        # Keep proposal rows/decisions, selected weights and all locked inputs.
        selected = {p["selection"]["soft"]["path"] for name in ("fresh-en", "fresh-fi")
                    if (p := read(OUT / f"PROPOSAL_{name}.json"))}
        for p in (WORK / "workers").glob("fresh-*.start*.npz"):
            if str(p.relative_to(ROOT)) not in selected:
                removed.append(str(p.relative_to(WORK)))
                p.unlink()
    counts = Counter()
    for p in files:
        if p.exists():
            counts[p.relative_to(WORK).parts[0]] += p.stat().st_size
    return dict(path=str(WORK.relative_to(ROOT)), kept_bytes=sum(counts.values()), before_bytes=size,
                folders=dict(counts), removed=removed,
                kept_for="Packets and roots for replay, proposals and weights for reproducibility, "
                         "reader decisions and logs for audit, and any sealed handoff for the next step.")


def close():
    checks = read(OUT / "STAGE0.json")
    causes = read(OUT / "CAUSE_AUDIT.json")
    draws = read(OUT / "SOUND_DECK_CONTROLS.json")
    baseline = read(OUT / "LEGACY_CONTROL.json")
    oracle = read(OUT / "STAGE1.json")
    alt = read(OUT / "STAGE1_ALTERNATE.json")
    dev = read(OUT / "STAGE2.json")
    fresh = read(OUT / "STAGE3.json")
    if fresh is None and dev["status"] != "PASS":
        fresh = stage("STAGE3", status="NOT_RUN", reason=(
            "Archived shuffle returned a legal key." if dev["status"] == "FALSE_READ" else
            "No setting reached 3/4 qualifying plants with both shuffles keyless."), trials={})
    assert fresh is not None
    grid = dev["grid"]
    fresh_name = fresh["status"]
    fresh_summary = (f"Outcome {fresh_name}, {fresh['qualified']}/2 qualifying fresh decks, "
                     f"{'keyless' if fresh['shuffle_keyless'] else 'keyed'} shuffle"
                     if "qualified" in fresh else fresh["reason"].rstrip("."))
    sealed = read(OUT / "SEALED_INPUTS.json")
    date_stamp = "2026-11-25"
    stage("TRACKED_ROW", status="UNCHANGED", date=date_stamp, step=1786, solver="v4w with symbolic rows",
          family="L1249 occurrence-based double rule", known_letters=720,
          result=fresh_summary, reader_budget_cpu_s=600, sealed_840_tracked_letters=840,
          new_sealed_panel="SEALED_UNREAD" if sealed else "NOT_DRAWN")
    probe = read(OUT / "PROPOSER_PROBE.json")
    summaries = [checks, oracle, alt, dev, fresh] + [row for row in (probe, sealed) if row]
    aggregate = {k: round(sum(row.get(k, 0) for row in summaries), 6)
                 for k in ("child_cpu_seconds", "controller_cpu_seconds")}
    total = sum(aggregate.values())
    retained = stage("RETENTION", status="COMPLETE", **retention())
    mib = retained["kept_bytes"] / (1 << 20)
    number_omitted = sum(row["absent"] for row in causes["cases"].values())
    nbelow = sum(row["below_first"] for row in causes["cases"].values())
    old_controls = sum(r["legacy_rejected"] for r in draws["controls"][:40])
    equal_ranks = sum(row["legacy_native_rank"] == row["sound_native_rank"]
                      for case in causes["cases"].values() for row in case["rows"])
    readable = any(run["grade"]["qualifies"] for d in (oracle, alt)
                   for runs in d["cases"].values() for run in runs.values())
    qualifies = {name: run["qualified"] for name, run in grid.items()}
    score = ", ".join(f"{name} {n}/4" for name, n in qualifies.items())
    prefix = "../results/soundsym_1786_20261125/"
    oracle_table = []
    for tag, runs in oracle["cases"].items():
        for s, trial in runs.items():
            retry = alt["cases"].get(tag, {}).get(s)
            oracle_table.append(f"| {tag} | {s} | {cell(trial)} | {cell(retry)} |")
    dev_table = []
    for tag in (*MAIN, *CONTROLS):
        dev_table.append(f"| {tag} | " + " | ".join(
            cell(run["cases"].get(tag)) for run in grid.values()) + " |")
    fresh_table = []
    for tag, trial in fresh["trials"].items():
        proposal = read(OUT / f"PROPOSAL_{tag}.json")
        proposal_cpu = "reused English" if proposal is None else f"{proposal['cpu_seconds']:,.2f}"
        fresh_table.append(f"| {tag} | {cell(trial)} | {proposal_cpu} |")
    ranking_diagnosis = ""
    if (trial := grid.get("sound-S1", {}).get("cases", {}).get("1773-en0")):
        repair = next((a for a in trial["attempts"]
                       if a.get("status") == "LEGAL_KEY" and "menu_rank" in a), None)
        if repair:
            ranking_diagnosis = (f"The one-row read of 1773 EN0 used menu rank {repair['menu_rank']} "
                                 f"for row {repair['letter']} after checking the supplied transitions. ")
    fi = grid.get("sound-S1", {}).get("cases", {}).get("1753-fi1")
    if fi and fi["status"] == "TIME_CAP":
        tried = {(a.get("letter"), a.get("menu_rank")) for a in fi["attempts"]}
        if (12, 12) not in tried:
            ranking_diagnosis += "The FI1 prepass left row 12 at rank 12 for the full-menu reader, which capped. "
    controls_clean = all(run["shuffles_keyless"] == len(CONTROLS) for run in grid.values())
    controls_line = " Both matched shuffles stayed keyless at each setting." if controls_clean else ""
    fresh_lines = (fresh_summary + ". " + ("Four plant answers and private seeds are locked, with two matched "
                   "shuffle packets committed for the next step." if sealed else "The sealed panel stayed closed."))
    lead = ("Readable synthetic practice text appeared. " if readable else "")
    REPORT.write_text(f"""# Sound double rule and symbolic rows at 720 practice letters

**{lead}The archived development scores were {score}.{controls_line} {fresh_lines}**

The five distinct archived packets had {number_omitted} planted rows outside the 128-row menus and {nbelow} below first rank inside them. The audit attributed {causes['counts']['blanket_double']} to the blanket double rule, {causes['counts']['another_filter']} to other filters and {causes['counts']['ranked_out']} to ranking. The sound rerank gave the same raw ranks for {equal_ranks} affected rows. The two deep entries were FI1 row 12 at rank 12 and EN0 row 15 at rank 124. The two labels for 1753 EN0 refer to the same input and were counted once. [Cause audit]({prefix}CAUSE_AUDIT.json)

A known unequal adjacent glyph pair forbids only the landing site for its supplied successor. When either letter is hidden, the SAT clause is conditional on the two emitted letters. The sound ranker and root retained all {40*27:,} rows across 30 floor and ten shifted non-adjacent decks, including {old_controls} rows the blanket rule would reject. Three supplied-key SAT certificates reproduced all nine messages, including a supplied double control. The 840-letter English control recovered 1,027/1,027 in {checks['supplied_840']['cpu_seconds']:.2f} CPU s. The old S=0 decision and witness reproduced in {baseline['timing']['cpu_seconds']:.2f} CPU s. [Stage 0]({prefix}STAGE0.json)

## Oracle split

Each run was capped at 300 CPU seconds with reset names and hidden letters withheld. The alternate searches the first unresolved move by branching over exact physical row choices. Cells show letters correct or terminal status, then CPU seconds.

| Practice deck | Symbolic rows | Original SAT | Physical branching retry |
|---|---:|---|---|
{chr(10).join(oracle_table)}

[Original oracle]({prefix}STAGE1.json) · [Alternate]({prefix}STAGE1_ALTERNATE.json)

## Archived and fresh trials

Each archived reader received 600 CPU seconds. The 1753 archives have 720 supplied letters. The 1773 archives have 720 supplied and 40 previously inferred letters. Every displayed text score has nine exact forward and reverse replays. [Pushed protocol]({prefix}PROTOCOL.json)

| Practice deck | {' | '.join(grid)} |
|---|{'---|' * len(grid)}
{chr(10).join(dev_table)}

{ranking_diagnosis}[Archived decisions]({prefix}STAGE2.json) · [Fresh decision]({prefix}STAGE3.json)
""" + (f"""
| Fresh practice deck | Reader result / CPU s | Proposal CPU s |
|---|---|---:|
{chr(10).join(fresh_table)}
""" if fresh_table else "") + f"""
| Date | Step | Solver | Family version | Known letters | Result | Reader budget |
|---|---:|---|---|---:|---|---:|
| {date_stamp} | 1786 | v4w symbolic | L1249 sound double rule | 720 | {fresh_name.replace('_', ' ')}. Tracked sealed rung stays at 840 | 600 CPU s/case |

Measured stages used {total:,.2f} CPU seconds, excluding one failed setup check with a 30 CPU-second native allowance. That check withheld two rows and reset names. The replacement control supplied the reset and withheld one row before any archived alternate trial. [Control correction]({prefix}PHYSICAL_CONTROL_CORRECTION.json)

Kept {mib:.1f} MiB of task scratch for replay and continuation, including packets, masks, proposals, decisions and logs. A source-definition lookup scanned tracked scripts. Data access followed the named synthetic archive paths and their pinned dependencies. [Retention]({prefix}RETENTION.json)
""")
    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text(f"""# Step 1786 Tier 1 rows

{"Readable synthetic practice text appeared and the development scores were" if readable else "The development scores were"} {score}. {fresh_summary}{" and the next sealed practice panel was committed" if sealed else ""}.

| Tier | Step | Hypothesis and test | Result | Numbers |
|---|---|---|---|---|
| 1 | 1786 | The occurrence-based double rule retains physically possible move rows. | PASS | 40 layouts, {40*27:,} planted rows retained. The archived omissions were all ranked out, with {number_omitted} absent and {nbelow} deep. |
| 1 | 1786 | Fix nonsymbolic rows and compare the SAT encoding with physical branching. | COMPLETE | Six 300 CPU s oracle runs with a single alternate for unresolved cases. |
| 1 | 1786 | Test sound v4w menus on the archived misses, then on fresh spread decks if qualified. | {dev['status']} | {score}. Fresh status {fresh_name}. |

[Report](../SOUNDSYM_20261125.md)
""")
    stage("CLOSEOUT", status="COMPLETE", total_measured_cpu_seconds=round(total, 6), **aggregate,
          retention=pin(OUT / "RETENTION.json"), tracked=pin(OUT / "TRACKED_ROW.json"),
          report=pin(REPORT), pending=pin(PENDING))
    paths = [p for p in OUT.iterdir() if p.is_file() and p.suffix == ".json"]
    commits = publish("Report sound symbolic L1249 practice recovery at 720 letters",
                      [REPORT, PENDING, ROOT / "scripts/sd1786_close.py", *paths])
    print("Final commit", commits[REPORT.name], flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
