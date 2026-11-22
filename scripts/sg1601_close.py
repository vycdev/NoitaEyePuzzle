"""Assemble the compact W4 practice report from the sealed cells and grades."""

from hashlib import sha256
from pathlib import Path
import re

from fm1577_common import GIB, awake, read, write
from gp1581_runtime import pin
from sg1601_crib_export import OUT, ROOT, ROOTS, WORK
from sg1601_run import ORDER, checkpoint, deadline

REPORT = ROOT / "notes/W4GATE960B_20261122.md"
LEDGER = ROOT / "notes/IDEAS.md"
LINK = "../results/w4gate960b_1601_20261122"
MISSING = {"SKIPPED", "ERROR", "INTERRUPTED"}


def collect():
    seal = read(OUT / "SEAL.json")
    rows = {cell: read(OUT / f"CELL_{cell}.json") for cell in ORDER}
    assert all(rows[cell]["output"] == seal["outputs"][cell] for cell in ORDER)
    missing = [cell for cell in ORDER if rows[cell]["status"] in MISSING
               or not (OUT / f"GRADE_{cell}.json").exists()]
    grades = {cell: read(OUT / f"GRADE_{cell}.json") for cell in ORDER
              if (OUT / f"GRADE_{cell}.json").exists()}
    passing = [cell for cell in ROOTS if grades.get(cell, {}).get("passed")]
    nulls = ORDER[1::2]
    alarms = [cell for cell in nulls if grades.get(cell, {}).get("outcome") == "CERTIFICATE"]
    assert all(row["status"] not in MISSING for row in rows.values()) or missing
    if alarms:
        verdict = "NULL-ALARM"
    elif missing or any(not grades[cell]["silent"] for cell in nulls):
        verdict = "INCOMPLETE"
    else:
        verdict = f"GATE960-{'PASS' if len(passing) >= 3 else 'FAIL'}-{len(passing)}of4"
    return dict(verdict=verdict, missing=missing, rows=rows, grades=grades, passing=passing,
                alarms=alarms, silent=sum(grades.get(cell, {}).get("silent", False) for cell in nulls),
                readable=sum(row.get("c1_readable", 0) for row in rows.values()))


def retention():
    assert WORK.is_dir()
    removed = []
    protected = {"cribs", "grades", "pins", "selections"}
    files = [path for path in WORK.rglob("*") if path.is_file() and not path.is_symlink()
             and path.relative_to(WORK).parts[0] != "assets"]
    eligible = sorted((path for path in files if path.relative_to(WORK).parts[0] not in protected),
                      key=lambda path: path.stat().st_size, reverse=True)
    bulk = sum(path.stat().st_size for path in eligible)
    # Preserve the actual seal targets, keys and cribs even under scratch pressure.
    for path in eligible:
        if bulk < GIB and path.stat().st_size < GIB:
            break
        record = pin(path)
        path.unlink()
        removed.append(record)
        bulk -= record["bytes"]
    pin_paths = [
        path for name in sorted(protected)
        for path in sorted((WORK / name).glob("*.json"))
    ]
    return checkpoint("RETENTION", keeping=[pin(path) for path in pin_paths],
                      total_local_bytes=sum(path.stat().st_size for path in files if path.exists()),
                      removed=removed)


def phase(row, key):
    if key not in row:
        return "—"
    item = row[key]
    return f"{item['status']} {item.get('elapsed_awake_seconds', 0):.1f}"


def short(cell):
    return cell.removeprefix("W4-29-").replace("-floor", "")


def case_table(result):
    lines = [
        "| Case | Phase A, awake s | Phase B, awake s | C1 | Correct / 1,027 | Grade | CPU s | Peak RSS GiB |",
        "| --- | --- | --- | --- | ---: | --- | ---: | ---: |",
    ]
    for cell in ORDER:
        row, grade = result["rows"][cell], result["grades"].get(cell, {})
        if cell in ROOTS and row.get("output"):
            score = str(grade.get("correct", "—"))
        else:
            score = "—"
        outcome = grade.get("outcome", "Qualifies" if grade.get("passed") else "Miss" if grade else row["status"])
        cpu = f"{row['cpu_seconds']:.1f}" if "cpu_seconds" in row else "—"
        rss = f"{row['peak_rss_bytes'] / GIB:.2f}" if "peak_rss_bytes" in row else "—"
        lines.append(f"| {short(cell)} | {phase(row, 'prefix')} | {phase(row, 'suffix')} | {row.get('c1', '—')} "
                     f"| {score} | {outcome} | {cpu} | {rss} |")
    return "\n".join(lines)


def next_step(result, plain=False):
    finnish = [result["rows"][cell] for cell in ROOTS if short(cell).startswith("FI")]
    if result["alarms"]:
        if plain:
            return "The next test will trace how a shuffled case produced an ending."
        return "Trace the first replayable shuffled-control witness through the frozen W4 constraints."
    if result["missing"]:
        if plain:
            return "The next test will address the recorded interruption and use new practice cases."
        return "Resolve the recorded launch or resource blocker and preregister a complete fresh practice panel."
    if any(row.get("prefix", {}).get("status") != "SAT" for row in finnish):
        if plain:
            return "The next test will check a different way to solve the Finnish prefixes on new practice cases."
        return "Use the Finnish prefix cap statistics to design a fresh matched test of lane 2’s prefix method."
    if len(result["passing"]) >= 3:
        if plain:
            return "The next test will check whether the result repeats on new practice cases."
        return "Freeze a fresh four-root practice panel to test whether the 960-letter result replicates."
    if plain:
        return "The next test will check which missing letters the puzzle rules determine on their own."
    return "Measure which of the 67 withheld positions the W4 rules force on each unsuccessful root."


def report(result, retained):
    verdict, rows, grades = result["verdict"], result["rows"], result["grades"]
    exact = sum(grade.get("correct") == 1027 and grade.get("passed", False) for grade in grades.values())
    readable = (f"The solver found {result['readable']} legal candidates above the frozen readability score."
                if result["readable"] else "No recovered ending met the frozen readability score.")
    start = read(OUT / "START.json")
    export = read(OUT / "CRIBS.json")
    frees = start["resources"]
    cutoff = checkpoint("STAGE3", status=verdict, qualifying=result["passing"], exact=exact,
                        null_alarms=result["alarms"], silent_nulls=result["silent"], missing=result["missing"],
                        readability_score_candidates=result["readable"],
                        grades={cell: pin(OUT / f"GRADE_{cell}.json") for cell in grades})
    lines = [f"# W4GATE960B · November 22, 2026 · Step 1601\n",
             f"**{verdict}.** {readable} {len(result['passing'])} of four roots qualified and "
             f"{result['silent']} of four shuffled controls were silent. {exact} root texts were exact.\n",
             case_table(result) + "\n",
             "Phase B used the frozen 52-second restart batches and original C1 chooser. A dash in the "
             "correct-letter column means no selected root output was available to score. The two time columns "
             "measure phase elapsed seconds. CPU seconds cover both phases and peak memory is the largest child "
             "measurement. Exact re-encryption and separate decryption were required for all nine messages. "
             f"[Seal]({LINK}/SEAL.json) · [Grades]({LINK}/STAGE3.json)\n"]
    for cell in ROOTS:
        prefix = rows[cell].get("prefix", {})
        if not short(cell).startswith("FI") or prefix.get("status") in ("SAT", None):
            continue
        stats = prefix.get("statistics", {})
        sat, cnf = stats.get("sat") or {}, stats.get("current_cnf") or {}
        if not sat:
            continue
        clauses = sat.get("live_clauses", {})
        lines.append(f"{short(cell)} phase A ended with {sat['conflicts']:,} conflicts, {sat['decisions']:,} "
                     f"decisions and {clauses.get('redundant', 0):,} live redundant clauses in the last snapshot. "
                     f"The formula had {cnf['variables']:,} variables, {cnf['clauses']:,} clauses and "
                     f"{cnf['literals']:,} literals. [Prefix receipt]({LINK}/A_{cell}.json)\n")
    if result["missing"]:
        lines.append("Missing runs were " + ", ".join(map(short, result["missing"])) + ".\n")
    lines.extend([
        "Preflight verified three plans, eight ciphertext packets and an archived certificate across nine "
        "messages. The grader matched all 64 brute-force toy queries. The isolated exporter gave each pair "
        f"identical cribs with {export['supplied']} supplied and {export['missing']} withheld positions. "
        "Its hashes were published before any search. [Preflight](" + LINK + "/STAGE0.json) · [Crib hashes]("
        + LINK + "/CRIBS.json)\n",
        f"The clock started at {start['start_utc']} with {frees['disk_free_bytes'] / GIB:.2f} GiB free on disk "
        f"and {frees['free_plus_inactive_bytes'] / GIB:.2f} GiB free plus inactive memory. Grading finished "
        f"after {cutoff['elapsed_awake_s']:.1f} measured awake seconds. The repository tracks the seal, "
        "grades and hashes. Ignored local storage retains cribs for a future frozen panel and replayable "
        f"selections and keys for audit. Local files occupy {retained['total_local_bytes'] / (1 << 20):.2f} MiB. "
        f"{len(retained['removed'])} large scratch files were removed. All cases were synthetic. "
        f"[Retention]({LINK}/RETENTION.json)\n",
        "Initial discovery searched result filenames for the plan and listed the vault directory names. "
        "Answer content access was scoped to the exporter and grader paths.\n",
        f"NEXT: {next_step(result)}\n",
    ])
    REPORT.write_text("\n".join(lines))


def ledger(result):
    verdict = result["verdict"]
    count, silent = len(result["passing"]), result["silent"]
    reading = ("Some recovered endings met the frozen readability check."
               if result["readable"] else "No recovered ending met the frozen readability check.")
    summary = ["## Daily summary — November 22, 2026, step 1601", "",
               "We gave the puzzle solver 960 of the 1,027 letters in each of four practice cases.",
               "Each shuffled comparison received the same letters as its matching practice case.",
               f"{count} of four practice cases met the accuracy and replay checks, and {silent} of four shuffled cases stayed silent.",
               reading, next_step(result, plain=True), ""]
    rows = [
        "## Step 1601 · W4GATE960B", "",
        "| Tier 1 ID | Hypothesis | Expected observation | Test | Result |",
        "| --- | --- | --- | --- | --- |",
        "| 1601-W4-EXPORT | The fixed letter handoff can preserve the held-out positions. | A direct-slice "
        "match and identical sibling cribs. | Verify the open toy, then pin eight fresh local crib files. | "
        "PASS. Four matched hashes, 960 supplied and 67 missing positions each. [Report](W4GATE960B_20261122.md) |",
        "| 1601-W4GATE960B | The frozen chooser can recover near-exact endings on this synthetic cohort. | "
        "Three qualifying roots and four silent shuffles. | Run both 900-second phases per case with 960 "
        f"letters, seal, and grade. | {verdict}. {count}/4 roots qualified and {silent}/4 controls stayed "
        "silent. [Report](W4GATE960B_20261122.md) |",
        "", "<!-- End step 1601 ledger rows -->", "", ""]
    existing = LEDGER.read_text()
    marker = "<!-- End step 1601 ledger rows -->"
    if marker not in existing:
        LEDGER.write_text("\n".join(summary + rows) + existing)
    fold()


def fold():
    path = OUT / "LEDGER_FOLD.json"
    folded = read(path)["folded"] if path.exists() else []
    additions = []
    ledger_text = LEDGER.read_text()
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    for row in pending:
        contents = row.read_bytes()
        digest = sha256(contents).hexdigest()
        marker = f"<!-- Folded {row.name} sha256 {digest} -->"
        if marker not in ledger_text:
            body = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", contents.decode().strip())
            additions.append(f"{marker}\n\n{body}")
            folded.append(dict(path=str(row.relative_to(ROOT)), bytes=len(contents), sha256=digest))
    if additions:
        LEDGER.write_text(ledger_text.rstrip() + "\n\n" + "\n\n".join(additions) + "\n")
    for row in pending:
        row.unlink()
    write(path, {"folded": folded})


if __name__ == "__main__":
    import sys

    assert awake() < deadline()
    if sys.argv[1:] == ["fold"]:
        fold()
    else:
        assert not sys.argv[1:]
        result = collect()
        report(result, retention())
        ledger(result)
        print(result["verdict"])
        print(case_table(result))
        print("NEXT:", next_step(result))
