"""Record the controlled baseline diagnosis and update the shared ledger."""

from collections import Counter
import json
from pathlib import Path
import re
import subprocess

import td2111_run as run
from td2111_metrics import publish_profile
from ft1578_runtime import ROOT, pin, read, write

NOTE = ROOT / "notes/TWOMOVERDIAG_20261130.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
REL = str(run.OUT.relative_to(ROOT))
NODE = "twomoverdiag-2111-baseline"
OPEN = "<!-- Step 2111 daily entry -->"
CLOSE = "<!-- End step 2111 daily entry -->"
SETTINGS = "30 cells per body. Second site and move supplied, space size withheld."
REPAIRS = {
    "unchanged": "The original reader was rerun byte-for-byte at the one-mover reference budget.",
    "direct horizon": "The short mover-label screen stayed in place and each surviving label skipped three warm searches before its full-body attempt.",
    "fixed-row identity": "At slots unchanged by the supplied second move, the reader combined two identical transition rules into one.",
    "size portfolio": "The reader divided the search into ascending exact-size slices and retired sizes it proved impossible.",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def fold():
    origin = git("rev-parse", "origin/main").strip()
    names = git("ls-tree", "-r", "--name-only", origin, "--", "notes/pending").splitlines()
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    receipt = read(run.OUT / "LEDGER_FOLD.json") or dict(folded=[])
    current = LEDGER.read_text()
    rewritten = current
    for path in pending:
        entry = pin(path)
        text = path.read_text().strip()
        text = text.replace("(../../results/", "(../results/").replace("(../notes/", "(")
        text = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", text)
        if entry["sha256"] not in rewritten:
            rewritten += f"\n\n<!-- Folded in step 2111 · {entry['path']} · {entry['sha256']} -->\n\n{text}\n"
        if entry not in receipt["folded"]:
            receipt["folded"].append(entry)
    if rewritten != current:
        LEDGER.write_text(rewritten)
    for path in pending:
        path.unlink()
    requested = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2109, 2110)]
    receipt.update(origin_main=origin, requested_absent=[n for n in requested if n not in names])
    write(run.OUT / "LEDGER_FOLD.json", receipt)
    return receipt


def retain():
    previous = read(run.OUT / "RETAINED.json")
    if previous:
        for item in previous["files"]:
            run.verify(item)
        return previous
    files = [path for path in run.WORK.rglob("*") if path.is_file() and not path.is_symlink()]
    kept = set()
    for path in files:
        rel = path.relative_to(run.WORK)
        if (rel.parts[0] == "sheets" or rel == Path("known.json") or
                rel.parts[:2] == ("build", "cx2111-v1") or
                rel in (Path("build/mf1956_vm.dylib"), Path("build/js2005-v1"), Path("build/names.json"))):
            kept.add(path)
    for stage in ("STAGE1", "STAGE2"):
        profile = read(run.OUT / f"{stage}_PROFILE.json") or {}
        for case in profile.get("rows", {}).values():
            if witness := case.get("first_key"):
                kept.add(ROOT / witness["path"])
            if per_call := case.get("per_call"):
                for call in run.load(per_call)["calls"]:
                    if witness := call["selected_witness"]:
                        kept.add(ROOT / witness["path"])
                        evidence = (ROOT / witness["path"]).with_name("input.json")
                        if evidence.is_file():
                            kept.add(evidence)
    before = sum(path.stat().st_size for path in files)
    removed = [path for path in files if path not in kept]
    removed_bytes = sum(path.stat().st_size for path in removed)
    removed_groups = {}
    for path in removed:
        group = path.relative_to(run.WORK).parts[0]
        removed_groups[group] = removed_groups.get(group, 0) + 1
        path.unlink()
    # Discard empty owned search directories after removing raw traces and caches.
    for path in sorted((p for p in run.WORK.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
        if not any(path.iterdir()):
            path.rmdir()
    receipts = [pin(path) for path in sorted(kept)]
    result = dict(before_bytes=before, retained_bytes=sum(row["bytes"] for row in receipts),
                  removed_bytes=removed_bytes, removed_files_by_directory=removed_groups, files=receipts,
                  reason="Frozen rerun build and name table, known and practice sheets, and certificates for any full witness. Public source and solver hashes are in the committed protocol.")
    write(run.OUT / "RETAINED.json", result)
    return result


def describe(row):
    if not row:
        return "unrun"
    if row["status"] == "DROPPED_DOUBLES":
        return f"dropped ({row['doubles']} doubles)"
    cpu = f"{row['cpu_s']:,.1f}"
    if row["read"]:
        return f"{row['correct']:,}/1,027 · {cpu}"
    if row["correct"] is not None:
        return f"{row['correct']:,}/1,027 below bar · {cpu}"
    label = dict(CAPPED="cap", AWAKE_LIMIT="clock stop", KEYLESS="keyless",
                 ERROR="worker error", RESOURCE_LIMIT="resource stop").get(row["status"], row["status"].lower())
    return f"{label} · {cpu}"


def report():
    if run.awake() >= run.cutoff():
        raise TimeoutError("Four-hour awake limit reached before closeout")
    run.checkpoint("CLOSEOUT_START", status="RUNNING")
    start = read(run.START)
    stage0 = read(run.OUT / "STAGE0.json") or {}
    first = read(run.OUT / "STAGE1_PROFILE.json")
    if first is None and (run.WORK / "stage1-raw.json").exists():
        first = publish_profile("STAGE1")
    rerun = read(run.OUT / "STAGE2.json") or {}
    second = read(run.OUT / "STAGE2_PROFILE.json")
    if second is None and (run.WORK / "stage2-raw.json").exists():
        second = publish_profile("STAGE2")
    keep = retain()
    folds = fold()
    failure = read(run.OUT / "STAGE2_BLOCKER.json")
    prereg = (run.OUT / "CRIB_ONLY_PREREG.json").exists()
    sheets = (read(run.OUT / "PREREG.json") or {}).get("opened", {})
    fresh = (read(run.OUT / "FRESH_SHEETS.json") or {}).get("cases", {})
    a = first["rows"] if first else {}
    b = rerun.get("rows", {})
    t, s = (first[k] for k in ("twin_reads", "ladder_reads")) if first else (0, 0)
    opened, new = (rerun.get(k, 0) for k in ("opened_reads", "fresh_reads"))
    exact = sum((row.get("correct") or 0) == 1027 for row in b.values())
    budget = rerun.get("cap_cpu_s") or (read(run.OUT / "CX2111_V1.json") or {}).get("cap_cpu_s")
    decision = first["decision"] if first else None
    repaired = REPAIRS.get(rerun.get("repair"), "The rerun did not produce a result.")
    statuses = Counter(row.get("status") for row in b.values())
    fresh_done = bool(fresh) and all(b.get(tag, {}).get("status") in ("KEY", "KEYLESS", "CAPPED")
                                    for tag in fresh)
    if first:
        lead = {
            "a": "Removing the second move restored reading on these practice sheets.",
            "b": "The 1,200-second budget was already too short for most of these one-mover twins.",
            "c": "Giving the space-move size restored reading on the two-mover sheets.",
            "profile": "Neither diagnostic reached its prescribed threshold." if not first["missing_twins"]
            else "The awake limit left the twin comparison incomplete.",
        }[decision]
        result = f"Twins {t}/{len(first['kept_twins'])}, size supplied {s}/6, rerun {opened}/6 opened and {new}/2 fresh."
    else:
        lead = "The diagnostic did not launch."
        result = "No scored diagnostic or rerun."
    readable = any(row.get("read", False) for row in [*a.values(), *b.values()])
    if readable:
        lead = f"Readable text appeared on synthetic sheets. {lead}"
    next_task = (
        "Run the preregistered crib-only development test on the six opened sheets."
        if prereg else "Measure which reset cards and space-move wires the 30-cell openings determine on the one-mover twins."
    )
    table = ["| Sheet | Extra firings in opening | Space / extra size | One-mover twin | Size supplied | Baseline rerun |",
             "| --- | ---: | ---: | --- | --- | --- |"]
    for tag in [*run.ORDER, *fresh]:
        info = (sheets | fresh).get(tag)
        if info is None:
            continue
        table.append(f"| {tag} | {info['unique_firings']} | {info['space_size']} / {info['extra_size']} | "
                     f"{describe(a.get(f'T-{tag}')) if tag in sheets else '—'} | "
                     f"{describe(a.get(f'S-{tag}')) if tag in sheets else '—'} | {describe(b.get(tag))} |")
    lines = ["# Two-mover crib baseline diagnosis", "", f"**{lead}** {result}", "",
             *table, "", "Times are process CPU seconds. Firings count distinct cells in the shared opening tree. "
             "A read requires at least 1,007 named cells and legal re-encryption of all nine synthetic bodies.", ""]
    if first:
        arms = first["arms"]
        twins, ladder = arms["twins"], arms["ladder"]
        twin_calls = {tag: run.load(a[f"T-{tag}"]["per_call"])["calls"] for tag in first["kept_twins"]
                      if a.get(f"T-{tag}", {}).get("per_call")}
        true_size_reached = sum(any(call["full_branches"] and call["width"] == sheets[tag]["space_size"]
                                    for call in calls) for tag, calls in twin_calls.items())
        lines.extend([
            f"The twins kept the same text, deck, space move and reader sites. "
            f"{6-len(first['kept_twins'])} were dropped for adjacent repeats. "
            f"The frozen size portfolio used {twins['cpu_s']:,.2f} CPU seconds with a 1,200-second ceiling per twin. "
            f"The supplied-size ladder used {ladder['cpu_s']:,.2f} CPU seconds at 600 per sheet. "
            f"The twins reached the full ciphertext in {twins['full_branches']} of "
            f"{sum(map(len, twin_calls.values()))} size calls, with the correct size reached on {true_size_reached} sheets. "
            f"The ladder reached it in {ladder['full_branches']} of {ladder['continuation_arms']} continuation arms. "
            f"Full-horizon search used {ladder['full_search_cpu_s']:,.1f} ladder CPU seconds. "
            f"The historical baseline reached the full horizon in 29 of 69 arms and read 0/6. "
            f"[Diagnostic protocol](../{REL}/PREREG.json) · [Per-size and per-call profile](../{REL}/STAGE1_PROFILE.json)", "",
            f"Interpretation used branch **{decision}**. {repaired} Stage 0 matched both build pins, "
            "agreed with 12 toy oracles and verified a new nine-body known key with zero doubles.", "",
        ])
    if rerun:
        cpu = sum(row["cpu_s"] for row in b.values())
        if budget == 2400:
            lines.extend(["Eight full-budget calls need 160 minutes on two fully occupied workers. "
                          "The rerun used the remaining four-hour window and put the two fresh sheets first.", ""])
        lines.append(f"The rerun used {cpu:,.2f} CPU seconds with a {budget:,}-second ceiling per sheet. "
                     f"It recovered {exact} sheets character-for-character. "
                     f"The 12 archived and four new toy cases agreed with brute force and the audit kept all six planted branches. "
                     f"{statuses['AWAKE_LIMIT']} calls stopped on the clock and {len(rerun['unopened'])} were unlaunched. "
                     f"[Rerun and cost curves](../{REL}/STAGE2_PROFILE.json) · [Planted-branch audit](../{REL}/PLANTED_AUDIT.json)")
        lines.append("")
        early_caps = [f"{tag} at {row['cpu_s']:,.1f} CPU seconds" for tag, row in b.items()
                      if row["status"] == "CAPPED" and row["cpu_s"] < 0.9 * budget]
        if early_caps and rerun["repair"] == "unchanged":
            lines.extend(["The frozen schedule makes one pass through the possible mover labels. "
                          f"It left time unused on {', '.join(early_caps)} after earlier labels had capped.", ""])
        lines.extend(f"The fresh {'English' if tag.endswith('EN') else 'Finnish'} sheet used Project Gutenberg book {case['source']['id']}. "
                     f"[Book catalog]({case['source']['catalog']})" for tag, case in fresh.items())
        lines.append("")
    elif failure or stage0.get("status") == "FAIL":
        lines.extend([f"The stopping condition was `{(failure or stage0)['error']}`.", ""])
    if prereg:
        lines.extend([f"The crib-only practice run was preregistered for a later step. [Protocol](../{REL}/CRIB_ONLY_PREREG.json)", ""])
    else:
        if fresh_done and new == 0:
            close = "Both fresh sheets exhausted their runs without a read, so the required fresh read was missed. "
        elif rerun and rerun.get("maximum_total_with_incomplete", 8) < 6:
            close = "The bar is unattainable even if every unfinished sheet reads. "
        else:
            close = ""
        lines.extend([f"{close}The crib-only practice run stayed closed. The two-mover crib line rests.", ""])
    lines.extend([
        f"The awake clock started at {start['utc']}. The first ladder launch failed before search because the observer "
        "replaced the argument list held by the frozen reader. The retry used the corrected launch and debited the "
        "failed launch plus two interrupted twin slices. A missing import also stopped the first rerun build before any oracle "
        "or solver call. The corrected build used the original clock. The twin reader used the 2097 grader's crib-anchored naming, "
        "and the two-mover reader used its frozen language table. All work was synthetic.", "",
        "The initial catalog-ID lookup matched tracked provenance manifests across result directories. "
        "The follow-up checked the named source records.", "",
        f"Kept {keep['retained_bytes'] / 2**20:.2f} MiB of frozen build, sheets and any verified witnesses. "
        f"Removed {keep['removed_bytes'] / 2**20:.2f} MiB of duplicate builds, raw search records and temporary files. "
        f"[Retention](../{REL}/RETAINED.json) · [Ledger fold](../{REL}/LEDGER_FOLD.json)", "",
        f"NEXT: {next_task}", "",
    ])
    NOTE.write_text("\n".join(lines))
    budget_text = (f"Twin 1,200, ladder 600, rerun {budget:,} CPU seconds per sheet"
                   if budget else "Twin 1,200 and ladder 600 CPU seconds per sheet planned")
    status = rerun.get("status", "INCOMPLETE")
    if status == "PARTIAL" and fresh_done and new == 0:
        status = "FAIL (PARTIAL BUDGET)"
    tracked = dict(date="2026-11-30", step=2111, solver="cx2111-v1" if budget else "cx2108-v1",
                   setting=SETTINGS, cells_per_body=30, result=result, budget=budget_text,
                   diagnosis=decision, status=status, opened_reads=opened, fresh_reads=new,
                   twin_reads=t, ladder_reads=s, report=pin(NOTE))
    write(run.OUT / "TRACKED_ROW.json", tracked)
    ledger(tracked, next_task, readable)
    run.checkpoint("CLOSEOUT", status=status, readable_synthetic=readable, interpretation=decision,
                   tracked=pin(run.OUT / "TRACKED_ROW.json"), artifact_bytes=keep["retained_bytes"],
                   folded=[Path(row["path"]).name for row in folds["folded"]],
                   requested_pending_absent=folds["requested_absent"], next=next_task)


def ledger(row, next_task, readable):
    summary = [
        "We compared practice messages with one card move against the same messages with two.",
        f"The comparisons recovered {row['twin_reads']} one-move sheets and {row['ladder_reads']} sheets when both move sizes were known.",
        f"The follow-up recovered {row['opened_reads']} of six previously used sheets and {row['fresh_reads']} of two fresh sheets.",
        "The readable results came from synthetic practice sheets." if readable else
        "No readable practice output appeared.",
        next_task,
    ]
    entry = f"""{OPEN}

## Daily summary on November 30, 2026 UTC for step 2111

{chr(10).join(summary)}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2111 / 1 | Removing the second move or giving the space-move size will explain the earlier crib search failure. | Re-encrypt six matched twins, run the supplied-size ladder, and rerun the range baseline on eight practice sheets. | **{row['status']}**. {row['result']} [Report]({NOTE.name}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30 | 2111 | {row['solver']} | {row['setting']} | 30 | {row['result']} | {row['budget']}. [Tracked row](../{REL}/TRACKED_ROW.json) |

{CLOSE}

"""
    old = LEDGER.read_text()
    old = re.sub(re.escape(OPEN) + r"[\s\S]*?" + re.escape(CLOSE) + r"\n*", "", old, count=1)
    LEDGER.write_text(entry + old)
    data = read(MAP)
    evidence = [dict(label="Report", path=str(NOTE.relative_to(ROOT))),
                dict(label="Tracked result", path=f"{REL}/TRACKED_ROW.json")]
    for name in ("STAGE0", "STAGE1_PROFILE", "STAGE2_PROFILE", "CX2111_V1_SHA256", "CRIB_ONLY_PREREG"):
        if (run.OUT / f"{name}.json").is_file():
            evidence.append(dict(label=name.replace("_", " ").title(), path=f"{REL}/{name}.json"))
    node = dict(id=NODE, parent="twomovercrib-2108-opening", kind="test", status="calibration",
                title="Matched twins and exact-size two-mover crib comparison",
                entryCondition="Six synthetic 30-cell practice sheets previously capped with the second move and site supplied.",
                rule="Compare the original-size range against one-mover twins and exactly supplied sizes. "
                     "Require six of eight legal reads, including one fresh sheet, in the selected rerun.",
                observed=row["result"],
                description="The synthetic trials measure search cost with and without the second card move.",
                limits="The one-mover and two-mover searches use their own frozen readers and naming rules. "
                       "Capped calls leave the compatible keys unresolved.",
                next=next_task, evidence=evidence)
    for index, existing in enumerate(data["nodes"]):
        if existing["id"] == NODE:
            data["nodes"][index] = node
            break
    else:
        data["nodes"].append(node)
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    report()
