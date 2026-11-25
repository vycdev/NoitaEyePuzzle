"""Record the W4 panel result, fold the lane ledger and retain replay evidence."""
from hashlib import sha256
from os.path import relpath
from pathlib import Path
import json
import re

from ft1578_runtime import GIB, ROOT
from sw1777_integrity import DRAW, FREEZE, OUT, PROTOCOL, WORK, begin, checkpoint, pin, read, remaining
from sw1777_panel import result_path

REPORT = ROOT / "notes/SEALW4840_20261125.md"
LEDGER = ROOT / "notes/IDEAS.md"
RESULTS = "../results/" + OUT.name


def retain():
    files = [path for path in sorted(WORK.rglob("*")) if path.is_file()]
    manifest = [pin(path) for path in files]
    before = sum(item["bytes"] for item in manifest)
    remove = []
    kept = before
    if before > GIB:
        selected = set()
        for tag in read(PROTOCOL)["order"]:
            row = read(result_path(tag))
            if row:
                selected.update(row["selection"][name]["path"] for name in ("proposal", "soft"))
        candidates = [(path, item) for path, item in zip(files, manifest, strict=True)
                      if path.is_relative_to(WORK / "tmp") or
                      (path.suffix == ".npz" and item["path"] not in selected)]
        for path, item in sorted(candidates, key=lambda pair: -pair[1]["bytes"]):
            if kept <= GIB:
                break
            remove.append((path, item))
            kept -= item["bytes"]
    removed = [item for _, item in remove]
    regeneration = (
        "Run python -B scripts/sw1777_integrity.py for the fixed-seed fresh control, and "
        "python -B scripts/sw1777_panel.py with an empty result directory and a new measured window "
        "for a replay of the frozen work on the same committed packets. Preserve the original receipts."
    )
    path_names = {item["path"] for item in removed}
    fields = dict(step_scratch_before_bytes=before, retained_bytes=kept, removed=removed,
                  retained=[item for item in manifest if item["path"] not in path_names],
                  original_directories=["generated/hiddenw4_1772", "generated/sealw4_1763"],
                  original_reason="Preserve the locked panel, opened practices, frozen binaries and earlier replay evidence.",
                  regeneration=regeneration, dependencies=["macOS Apple Silicon", "Python 3.12",
                  "NumPy", "SciPy", "Python-SAT", "step 1772 native libraries and sealed packets"],
                  commitments={"protocol_commit": FREEZE, "packet_commit": DRAW},
                  seed_source="Draw seeds remain locked. The fresh round-trip seeds are in STAGE0.json.")
    if removed:
        checkpoint("RETENTION", status="PINNED_BEFORE_REMOVAL", **fields)
        for path, _ in remove:
            path.unlink()
    return checkpoint("RETENTION", status="COMPLETE", **fields)


def fold_pending(previous):
    entries, pending = [], []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        if not path.is_file():
            continue
        payload = path.read_bytes()
        marker = f"<!-- FOLDED1777 {path.relative_to(ROOT)} {sha256(payload).hexdigest()} -->"
        pending.append(path)
        if marker in previous:
            continue

        def moved_link(match):
            target, _, fragment = match[1].partition("#")
            if not target or "://" in target or target.startswith("/"):
                return match[0]
            candidate = (path.parent / target).resolve()
            if not candidate.is_relative_to(ROOT) or not candidate.exists():
                return match[0]
            anchor = f"#{fragment}" if fragment else ""
            return f"]({relpath(candidate, LEDGER.parent)}{anchor})"

        body = re.sub(r"\]\(([^)]+)\)", moved_link, payload.decode())
        entries.append(f"{marker}\n{body.rstrip()}\n")
    return entries, pending


def label(tag):
    language = "English" if tag.startswith("en") else "Finnish"
    return f"{language} shuffle" if tag.endswith("-shuffle") else f"{language} {tag[-1]}"


def update_map(report_line, next_task):
    path = ROOT / "data/research-map.json"
    map_data = json.loads(path.read_text(encoding="utf-8-sig"))
    node = next(node for node in map_data["nodes"] if node["id"] == "fg1412-sealed-seven-sixteenths")
    evidence = dict(label="Step 1777 sealed W4 practice at 840 supplied letters",
                    path=str(REPORT.relative_to(ROOT)))
    if evidence not in node["evidence"]:
        node["observed"] += f" Step 1777. {report_line}"
        node["evidence"].append(evidence)
        node["next"] = next_task
        path.write_text(json.dumps(map_data, ensure_ascii=False, indent=2) + "\n")


def closeout():
    begin("CLOSEOUT")
    protocol = read(PROTOCOL)
    integrity = read(OUT / "STAGE0.json") or {}
    search = read(OUT / "STAGE1.json") or {}
    grade = read(OUT / "STAGE2.json") or {}
    decisions = {tag: read(result_path(tag)) for tag in protocol["order"]}
    plants, shuffles = grade.get("plants", {}), grade.get("shuffles", {})
    qualified = grade.get("qualifying_plants")
    completed = len(search.get("decisions_pushed", {}))
    readable = (qualified > 0 if qualified is not None else
                any(row and row["witness"] and not row["shuffle"] for row in decisions.values()))
    status = grade.get("status", "INTEGRITY_BLOCKED" if integrity.get("status") != "PASS" else "INCOMPLETE")
    if status == "PASS":
        next_task = "Test the W4 reader at 840 supplied letters on fresh practice decks with known non-adjacent reader sites."
    elif status == "FAIL":
        next_task = "Test the first recorded W4 menu or repair failure on fresh opened practice decks."
    else:
        next_task = "Resume the frozen W4 panel from the recorded checkpoint and push every decision before grading."
    if qualified is None:
        report_line = f"The frozen W4 panel has {completed}/6 pushed decisions and remains ungraded."
    else:
        report_line = (f"The frozen W4 panel **{'passed' if status == 'PASS' else 'failed'}** with "
                       f"{qualified}/4 qualifying plants and "
                       f"{sum(not row['key_found'] for row in shuffles.values())}/2 shuffles yielding no key.")
    headline = ("Readable practice text reproduced all nine messages under legal keys. " if readable else "") + report_line
    retention = retain()
    start = read(OUT / "START.json")
    receipt = checkpoint("TRACKED_ROW", status=status, date="2026-11-25", step=1777,
                         solver="v4w with W4 rows, at most 128 per letter", cards=83, width=4, layout="floor",
                         supplied=840, total=1027, fixed_starts_per_plant=len(protocol["start_order"]),
                         reader_cpu_budget_per_packet=protocol["reader_cpu"], reader_phases=protocol["phases"],
                         qualifying_plants=qualified,
                         correct={tag: row["correct"] for tag, row in plants.items()}, shuffles=shuffles,
                         decisions_pushed=completed)

    lines = [
        "# Sealed W4 practice at 840 supplied letters · Step 1777", "", headline, "",
        f"The four-hour awake clock started at {start['utc']}. The integrity check "
        f"{'passed' if integrity.get('status') == 'PASS' else 'did not pass'}. "
        f"[Integrity]({RESULTS}/STAGE0.json) · [Frozen protocol](../results/hiddenw4_1772_20261125/SEALED_PROTOCOL.json) "
        "· [Packet commitments](../results/hiddenw4_1772_20261125/SEALED_INPUTS.json)", "",
        "| Packet | Letters correct | Hidden correct before reading | Wrong move rows | Wrong reset names | Planted rows absent | Proposal CPU s | Reader CPU s |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for tag, record in decisions.items():
        if not record:
            lines.append(f"| {label(tag)} | Pending | — | — | — | — | — | — |")
            continue
        row = plants.get(tag, {})
        proposed = row.get("proposed")
        score = (f"{row['correct']:,}/1,027" if row.get("correct") is not None else
                 "No key" if record["witness"] is None else "Ungraded")
        hidden = f"{proposed['correct_hidden_letters']}/187" if proposed else "—"
        wrong_rows = f"{proposed['wrong_used_rows']}/{proposed['used_rows']}" if proposed else "—"
        wrong_names = f"{proposed['wrong_reset_names']}/83" if proposed else "—"
        absent = str(len(row["missing_planted_used_rows"])) if proposed else "—"
        lines.append(f"| [{label(tag)}]({RESULTS}/DECISION_{tag}.json) | {score} | {hidden} | {wrong_rows} | "
                     f"{wrong_names} | {absent} | {record['proposal_cpu_seconds']:,.2f} | "
                     f"{record['read_cpu_seconds']:,.2f} |")

    lines += ["", "Move-row, reset-name and hidden-letter counts describe each selected proposal before the reader. "
              "The hidden score uses the supplied letters as given and stops each hidden tail at its first unreadable glyph. "
              "Each shuffle reused its matching proposal after both input hashes agreed."]
    if grade:
        lines.append("")
        for tag, row in plants.items():
            if row["oracle"]:
                oracle = row["oracle"]
                active = oracle["reranked"] or oracle["selected"]
                radius = ("outside" if active["outside_exact_repair_radius"] else "within")
                absent = ", ".join(map(str, active["absent"])) or "none"
                unselected = ", ".join(map(str, active["present_not_selected"])) or "none"
                all_starts = ", ".join(map(str, oracle["absent_from_all_starts"])) or "none"
                lines.append(f"- {label(tag)} missed. Planted rows omitted from the last menu were {absent}. "
                             f"Available planted rows left unselected were {unselected}. "
                             f"The planted row changes were {radius} the exact repair radius of {oracle['radius']}. "
                             "The recorded repair phases yielded no qualifying key. "
                             f"Planted rows absent across all 19 starts were {all_starts}. "
                             f"[{label(tag)} grade]({RESULTS}/GRADE_{tag}.json)")
        for tag, row in plants.items():
            if row["certificate"]:
                key = row["final_key"]
                lines.append(f"- {label(tag)} replay certified {len(row['certificate']['residuals'])} residual "
                             f"letter differences. Its final key had {key['wrong_used_rows']} wrong used rows and "
                             f"{key['wrong_reset_names']} wrong reset names against the planted key. "
                             f"[{label(tag)} grade]({RESULTS}/GRADE_{tag}.json)")
        capped = [label(tag) for tag, row in shuffles.items() if row["status"] == "UNRESOLVED_KEYLESSNESS"]
        control_text = ("Both shuffles capped without a key, leaving exact keylessness unresolved. " if len(capped) == 2
                        else "Shuffle outcomes are recorded in the panel grade. ")
        lines += ["", "To pass, at least three decks had to match 1,007 of 1,027 letters with legal replay "
                  "of all nine messages and a certificate for every difference. "
                  + control_text + "A full-budget cap counts as a silent control. All six decisions reached "
                  f"origin before the four answers were read. Grading finished at {grade['awake_seconds']:,.0f} "
                  f"awake seconds. [Push verification]({RESULTS}/DECISIONS_PUSHED.json) · "
                  f"[Panel grade]({RESULTS}/STAGE2.json)"]
        overrun = max(row["read_cpu_seconds"] - protocol["reader_cpu"] for row in shuffles.values())
        if overrun > .05:
            lines += ["", f"The frozen launcher received the full configured CPU budget. Reaped-process accounting "
                      f"reported up to {overrun:.2f} seconds above 1,500 CPU seconds for the shuffles. "
                      "Launches used the 5 GiB pre-exec limit and the frozen 4.5 GiB limit for the ranked phase."]
    elif search:
        lines += ["", f"Search checkpoint records {search.get('reason', search.get('status'))}. "
                  f"[Resume state]({RESULTS}/STAGE1.json)"]

    lines += [
        "", "| Date and step | Solver and floor layout | Supplied | Result | Budget per packet |",
        "| --- | --- | ---: | --- | --- |",
        f"| 2026-11-25 · 1777 | v4w with width-four moves on 83 cards | 840/1,027 | {status} | "
        "19 fixed proposer starts per plant and 1,500 reader CPU seconds |", "",
        "The replay and panel used practice data only. The fresh control harness omitted two metadata fields on its first native launch. "
        "The completed control included them and cleared the native domain audit. The frozen solver files and inputs passed their hashes. "
        f"[Harness receipt]({RESULTS}/STAGE0_ADAPTER.json)", "",
        f"Retained {retention['retained_bytes'] / (1 << 20):.1f} MiB of this run's scratch with its hash manifest. "
        "Kept `hiddenw4_1772` for frozen inputs, answers, binaries and opened practice evidence, and "
        f"`sealw4_1763` for earlier whole-text replay. [Retention]({RESULTS}/RETENTION.json)", "",
        f"NEXT: {next_task}", "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    previous = LEDGER.read_text(encoding="utf-8")
    folded, pending = fold_pending(previous)
    controls = (f"Neither shuffled comparison produced a key within its allowance."
                if shuffles and all(not row["key_found"] for row in shuffles.values())
                else "The shuffled comparisons are recorded with their individual outcomes.")
    daily = [
        "We gave the puzzle reader 840 of the 1,027 letters in each of four practice texts.",
        ("Readable practice text reproduced all nine encoded messages." if readable
         else "The search produced no readable practice passage."),
        (("None", "One", "Two", "Three", "Four")[qualified] + " of the four practice texts met the accuracy and replay rules."
         if qualified is not None else "The sealed practice texts still await grading."),
        controls,
        "The next practice test will change where the cards are read." if status == "PASS" else
        "The next practice test will examine why the reader missed." if status == "FAIL" else
        "The next step is to finish the sealed practice test.",
    ]
    ledger_block = "\n".join([
        "<!-- SEALW4840_1777 -->", "## Daily summary — November 25, 2026, step 1777", "", *daily, "",
        "## Step 1777 · Sealed W4 practice at 840 supplied letters", "",
        "| Tier 1 row | Hypothesis and test | Result |", "| --- | --- | --- |",
        f"| 1777-SEAL | Verify six frozen packets, solver files and locked answers by hash, then replay a fresh known key. | "
        f"{integrity.get('status', 'pending')}. Fresh replay of 9 messages and 1,027 letters. [Receipt]({RESULTS}/STAGE0.json) |",
        "| 1777-W4 | Test whether four sealed width-four practice texts reach 98% accuracy with exact replay and silent shuffles. | "
        f"{report_line} [Report](SEALW4840_20261125.md) |",
        f"| 1777-TRACKED | W4 at 83 cards with floor readers, 840 supplied, 19 starts and 1,500 reader CPU seconds. | "
        f"{receipt['status']}. [Tracked row]({RESULTS}/TRACKED_ROW.json) |",
        "", f"NEXT: {next_task}", "<!-- END_SEALW4840_1777 -->", "",
    ])
    marker = "<!-- SEALW4840_1777 -->"
    if marker in previous:
        end = "<!-- END_SEALW4840_1777 -->"
        previous = previous.split(marker, 1)[1].split(end, 1)[1].lstrip("\n")
    LEDGER.write_text("\n".join([ledger_block, *folded, previous]), encoding="utf-8")
    for path in pending:
        path.unlink()
    update_map(report_line.replace("**", ""), next_task)
    earlier = read(OUT / "CLOSEOUT.json") or {}
    checkpoint("CLOSEOUT", status="FILES_READY", result=status,
               pending_rows_folded=earlier.get("pending_rows_folded", 0) + len(pending),
               report=pin(REPORT), retained_bytes=retention["retained_bytes"])
    assert remaining() > 0


if __name__ == "__main__":
    closeout()
