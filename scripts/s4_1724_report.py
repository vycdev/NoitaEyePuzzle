"""Summarize published decisions and retain the local files needed for replay."""

import sys

import ld1719_runtime as runtime
from s4_1724_run import ORDER, OUT, WORK, checkpoint, setup

PENDING = runtime.ROOT / "notes/pending/step1724_IDEAS_ROWS.md"
NOTE = runtime.ROOT / "notes/SEALED43_840_20261124.md"
NEXT_RESUME = "Finish the remaining 840-letter cases in lane 2 session 2, pushing each decision before grading."
NEXT_SUCCESS = "Use a fresh sealed 43-card panel to test the next lower supplied-letter rung."
NEXT_MISS = "Use the 1719 oracle diagnoses to choose one new 43-card practice panel at 840 supplied letters."
LABEL = {"TIME_CAP": "capped", "PROVED_KEYLESS": "proved keyless", "EXHAUSTED": "exhausted", "LEGAL_KEY": "legal key"}


def retained(decisions):
    from ld1719_close import LIMIT, bytes_unique, selected_paths

    paths = [path for path in WORK.rglob("*") if path.is_file()]
    before = bytes_unique(paths)
    protected = selected_paths({tag: row["case"] for tag, row in decisions.items()})
    removed = []
    if before > LIMIT:
        for path in sorted(paths, key=lambda item: item.stat().st_size, reverse=True):
            if path.parent != runtime.RUNS or path in protected or ".start-" not in path.name:
                continue
            if not any(path.name.startswith(f"ld1719_{tag}.start-") for tag in decisions):
                continue
            removed.append(runtime.pin(path))
            path.unlink()
            if bytes_unique(p for p in paths if p.exists()) <= LIMIT:
                break
    after = bytes_unique(p for p in paths if p.exists())
    return dict(before_bytes=before, after_bytes=after, removed=removed,
                preserved="1719 frozen assets, packets and roots, and evaluator files. Step 1724 case state, "
                          "solver and oracle receipts, replay keys and selected proposals remain lane-local.")


def diagnostic(row):
    if row.get("status") == "ORACLE_INCOMPLETE":
        return "Oracle incomplete"
    helped = []
    for kind in ("rows", "names"):
        arm = row.get(kind, {})
        if any(arm.get(route, {}).get("qualifying") for route in ("grade", "repair_grade")):
            helped.append(kind)
    description = " and ".join(helped) if helped else "coverage unresolved by either fix"
    return (f"{description}, {len(row.get('wrong_rows', []))} wrong proposal rows, "
            f"{len(row.get('wrong_names', []))} wrong proposal names")


def report(session):
    end = runtime.hard_end()
    if runtime.awake() >= end:
        raise TimeoutError("The session awake limit has expired")
    records = OUT / "STAGE1.json"
    seal = runtime.read(records) or runtime.read(OUT / f"SESSION{session}.json")
    decisions = {tag: runtime.read(OUT / f"{tag}.json") for tag in seal["finished"]}
    grade_path = OUT / "STAGE2.json"
    grade = runtime.read(grade_path)
    grades = grade["grades"] if grade else {}
    opener = None
    if grade:
        passed = grade["status"] == "PASS_PRACTICE"
        recovered = sum(row["qualifying"] for row in grades.values())
        opener = f"The 840-letter panel {'passed' if passed else 'did not pass'} with {recovered} of 4 qualifying plants."
        if recovered:
            opener = "Readable practice text appeared. " + opener
        else:
            opener = "No qualifying practice text appeared. " + opener
        next_task = NEXT_SUCCESS if passed else NEXT_MISS
    else:
        assert seal["evaluator_locked"] and seal["remaining"]
        key_count = sum(row["key"] is not None and not tag.endswith("-shuffle") for tag, row in decisions.items())
        opener = f"The panel was not graded after session {session}. {len(decisions)} of 6 decisions were pushed."
        if key_count:
            opener += f" {key_count} practice {'key' if key_count == 1 else 'keys'} replayed all nine messages."
        next_task = NEXT_RESUME

    lines = [
        "# Sealed 43-card practice at 840 supplied letters · Step 1724",
        "",
        f"**{opener}**",
        "",
        "| Case | Decision | Supplied replay | Route | CPU s | Correct / 1,027 |",
        "| --- | --- | ---: | --- | ---: | ---: |",
    ]
    for tag in ORDER:
        name = tag.removeprefix("sealed-").replace("-840", "").upper().replace("-SHUFFLE", " shuffle")
        row = decisions.get(tag)
        if not row:
            lines.append(f"| {name} | Pending | — | — | — | — |")
            continue
        decision = LABEL.get(row["status"], row["status"].lower().replace("_", " "))
        correct = grades.get(tag, {}).get("correct")
        link = f"../results/{OUT.name}/{tag}.json"
        lines.append(f"| [{name}]({link}) | {decision} | {row['supplied_replay']}/840 | {row['route']} | "
                     f"{row['cpu_seconds']:.2f} | {correct if correct is not None else '—'} |")
    start = runtime.read(runtime.START)
    total = sum(row["cpu_seconds"] for row in decisions.values())
    last = next((seal["finished"][tag][:9] for tag in reversed(ORDER) if tag in decisions), "none")
    lines.extend(("", f"Session {session} started at {start['start_utc']}. The first check verified "
                  f"{start['verified_hashes']} hashes and reproduced the archived English witness exactly. "
                  f"Finished cases used {total:.2f} CPU seconds. Latest decision commit `{last}`.",
                  "", "Each shuffle had a 480-second allocation. Caps leave keylessness unresolved. "
                  "This panel used synthetic messages and carries zero owner-gate credit."))
    if grade:
        if runtime.awake() >= end - 20:
            raise TimeoutError("No closeout window remains")
        stage3 = runtime.awake()
        checkpoint(OUT / "STAGE3_START.json", status="REPORT_ONLY", max_awake_seconds=600)
        oracle = runtime.read(OUT / "ORACLE.json")
        if oracle["diagnoses"]:
            lines.extend(("", "The planted component checks gave the following results.", ""))
            for tag, row in oracle["diagnoses"].items():
                lines.append(f"- {tag.removeprefix('sealed-')}, {diagnostic(row)}.")
        lines.extend((
            "", "| Cards | Supplied letters | Existing result |",
            "| ---: | ---: | --- |",
            "| 37 | 750 | 4/4 plants qualified. The panel missed its shuffle rule. [1711](MULTIPIN750_37_20261124.md) |",
            "| 43 | 960 | 4/4 sealed plants qualified. The panel missed its shuffle proof rule. [1710](SHUFFLEPROOF43_20261123.md) |",
            f"| 43 | 840 | {grade['qualifying']}/4 qualified. {'Practice pass' if passed else 'Panel did not pass'}. |",
            "| 57 | 960 | 3/4 qualified and passed the practice rule. [1718](RENAME57_20261124.md) |",
            "| 83 | 960 | Sealed panel pending in step 1723. |",
            "", "The recorded rungs do not point toward fewer supplied letters at larger decks.",
        ))
        assert runtime.awake() - stage3 < 600
        checkpoint(OUT / "STAGE3.json", status="REPORTED", computed_new_results=False)
    else:
        lines.extend(("", f"All evaluator files remained unreadable. {seal['reason']}. "
                      f"[Continuation](../results/{OUT.name}/SESSION{session}.json)",
                      "", "Resume in lane 2 with `python -B scripts/s4_1724_preflight.py 2`, then "
                      "`python -B scripts/s4_1724_run.py 2`, then `python -B scripts/s4_1724_report.py 2`."))

    local = retained(decisions)
    resources = [runtime.read(path) for path in runtime.TMP.glob("*.timing.json")]
    assert all(row["reaped"] and row["free_bytes_before"] >= 6 << 30 for row in resources)
    checkpoint(OUT / f"CLOSEOUT_SESSION{session}.json", status="REAPED", children=len(resources),
               child_cpu_seconds=round(sum(row["cpu_seconds"] for row in resources), 3),
               peak_rss_bytes=max((row["peak_rss_bytes"] for row in resources), default=0), retention=local)
    prior = "The 1719 directory remains available for independent replay." if grade else (
        "The 1719 directory was kept intact so session 2 can use the same inputs and evaluator locks.")
    lines.extend(("", f"Kept {local['after_bytes'] / (1 << 20):.1f} MiB of step 1724 scratch for replay and "
                  f"case continuation. {prior}", "", f"NEXT: {next_task}", ""))
    NOTE.write_text("\n".join(lines), encoding="utf-8")

    if grade:
        summary = [f"At 840 supplied letters, {grade['qualifying']} of 4 sealed plants qualified.",
                   f"The practice panel {'passed' if passed else 'did not pass'} its frozen rule."]
    else:
        summary = [f"The 840-letter sealed panel has {len(decisions)} of 6 decisions pushed.",
                   "The evaluator remained locked for the remaining cases."]
    ledger = ["# Step 1724 Tier 1 rows", "", " ".join(summary), "",
              "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
              f"| 1724-SEALED43-840 | Test the frozen 43-card method on four sealed plants with 840 supplied letters. | {summary[0]} |",
              f"| 1724-SEALED43-840-NULL | Test one matched shuffle per language at the full frozen allocation. | "
              + ", ".join(f"{tag.split('-')[1].upper()} {LABEL[decisions[tag]['status']] if tag in decisions else 'pending'}"
                          for tag in ORDER if tag.endswith("-shuffle")) + ". |",
              "", "[Report](../SEALED43_840_20261124.md)", ""]
    PENDING.write_text("\n".join(ledger), encoding="utf-8")

    paths = [NOTE, PENDING, OUT / f"CLOSEOUT_SESSION{session}.json", WORK / ".gitignore",
             runtime.ROOT / "scripts/s4_1724_preflight.py", runtime.ROOT / "scripts/s4_1724_report.py"]
    if grade:
        paths.extend(OUT / name for name in (
            "STAGE1.json", "STAGE2_START.json", "STAGE2.json", "ORACLE.json", "STAGE3_START.json", "STAGE3.json",
        ))
    commit = runtime.publish(paths, f"Report the sealed 43-card practice panel after session {session}")
    print(f"Report {commit}\n{opener}\nNEXT: {next_task}", flush=True)


if __name__ == "__main__":
    session = int(sys.argv[1])
    setup(session)
    report(session)
