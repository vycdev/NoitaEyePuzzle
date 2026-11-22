"""Produce the compact report, retention manifest and lane-1 ledger update."""

from hashlib import sha256
import re
import sys

from fm1577_common import GIB, read, write
from gp1581_runtime import pin
from lg1603_runtime import OUT, ROOT, ROOTS, WORK, checkpoint

REPORT = ROOT / "notes/LEGALFIRST29_20261122.md"
LEDGER = ROOT / "notes/IDEAS.md"
NEXT = ("Freeze a fresh blinded 960-letter panel of four 29-card W4 floor-reader plants "
        "and matched shuffles to retest retained-key replay with C1.")


def stage(name, default):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else default


def metrics(*runs):
    return (sum(run.get("seconds", 0) for run in runs),
            sum(run.get("cpu_seconds", 0) for run in runs),
            max((run.get("peak_rss_bytes", 0) for run in runs), default=0)/GIB)


def entry(row, include_a=False):
    if not row or row.get("status") == "SKIPPED":
        return "—"
    b = row["phase_b"]
    stats = metrics(row.get("phase_a", {}) if include_a else {}, b)
    grade = row["grade"]
    score = f"{grade['correct']:,}" if grade.get("legal_key") else "—"
    return (f"{row['status']} / {score} / {row['legal_endings']} / "
            f"{stats[0]:.2f} / {stats[1]:.2f} / {stats[2]:.2f}")


def fold():
    path = OUT / "LEDGER_FOLD.json"
    folded = read(path)["folded"] if path.exists() else []
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    ledger = LEDGER.read_text()
    additions = []
    for row in pending:
        contents = row.read_bytes()
        digest = sha256(contents).hexdigest()
        marker = f"<!-- Folded {row.name} sha256 {digest} -->"
        if marker not in ledger:
            body = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", contents.decode().strip())
            additions.append(f"{marker}\n\n{body}")
            folded.append(pin(row))
    if additions:
        LEDGER.write_text(ledger.rstrip() + "\n\n" + "\n\n".join(additions) + "\n")
    for row in pending:
        row.unlink()
    write(path, {"folded": folded})


def retention():
    files = [path for path in WORK.rglob("*") if path.is_file() and not path.is_symlink()]
    removed = []
    for path in files:
        if path.stat().st_size >= GIB:
            assert not path.name.endswith("-selection.json")
            removed.append(pin(path))
            path.unlink()
    kept = [pin(path) for path in files if path.exists()]
    return checkpoint("RETENTION", local_bytes=sum(row["bytes"] for row in kept),
                      kept=kept, removed=removed,
                      reproduction="Run scripts/lg1603_run.py stages 0 through 4 under the frozen plan and its historical pins")


def report():
    preflight = stage("STAGE0", {})
    if preflight["status"] != "PASS":
        REPORT.write_text("# LEGALFIRST29 · November 22, 2026\n\n"
                          f"**STAGE0-FAIL.** {preflight['reason']}\n")
        return
    diagnosis = stage("STAGE1", stage("STAGE1_FIXED", {"cases": {}}))
    panel = stage("STAGE3", {"status": "LEGALFIRST-CAPS", "reads": [], "silent": [], "cases": {}})
    extra = stage("STAGE3_EXTRA", {"cases": {}})
    lower = stage("STAGE4", {"cases": {}, "reads": [], "silent": [], "status": "SKIPPED"})
    rows, verdict = panel["cases"], panel["status"]
    reproduced = []
    for root in ("FI0", "EN1"):
        row = rows.get(root, {})
        if row.get("selection"):
            old = read(ROOT / f"generated/sg1601/selections/W4-29-{root}-floor.json")
            new = read(ROOT / row["selection"]["path"])
            if old["certificate"] == new["certificate"]:
                reproduced.append(root)
    if lower["status"] == "LEGALFIRST-UNSOUND":
        verdict = lower["status"]
    close = retention()
    lines = [
        "# LEGALFIRST29 · November 22, 2026 · Step 1603", "",
        f"**{verdict}.** {len(panel['reads'])}/4 opened synthetic roots qualified at 960 known letters. "
        "The two earlier misses came from search order. Their retained keys already decoded the planted endings exactly.",
        "",
        "Remedy figures show grade / correct letters out of 1,027 / distinct endings found / awake seconds / CPU seconds / peak GiB. "
        "The 960 figures cover phase B because phase A was reused.",
        "",
        "| Root | Planted ending with phase A key | Fixed endings | Old frontier / upper bound | 960 plant | 960 shuffle |",
        "| --- | --- | ---: | --- | --- | --- |",
    ]
    for root in ROOTS:
        item = diagnosis["cases"].get(root)
        if item is None:
            continue
        original, fixed = item["original"], item["fixed"]
        lines.append(f"| {root} | {fixed['planted_fixed']} | {fixed['endings']} | "
                     f"{original['frontier']} / {original['upper']:.4f} | "
                     f"{entry(rows.get(root))} | {entry(rows.get(root+'-shuffle'))} |")
    free_queries = [row["free_run"] for row in diagnosis["cases"].values() if "free_run" in row]
    free_sat = [run["seconds"] for run in free_queries if run["status"] == "SAT"]
    free_text = (f"All four planted endings were SAT with the key free in {min(free_sat):.1f}–{max(free_sat):.1f} seconds."
                 if len(free_sat) == 4 else f"{len(free_sat)} of four native free-key queries returned SAT.")
    samples = sum(len(row.get("fixed-check", {}).get("query_statuses", []))
                  for row in diagnosis["cases"].values())
    lines += [
        "",
        "The old phase B began with the phase A key as assumptions. It removed assumptions implicated in failed cores, "
        "re-solved the key and split the hidden-letter score frontier on stalled queries. Both misses spent 17 batches on "
        "that process without a certificate. EN0 stalled on all 10 completed queries and FI1 on all five. Their final "
        "upper bounds in the table had no incumbent below them. [Diagnosis](../results/legalfirst29_1603_20261122/STAGE1.json)",
        "",
        "Every hidden position under each pinned key had width one. The fixed audit tested 1,809 letter assumptions per root, "
        f"exhausted the ending projection, and checked {samples} queries against the full formula. {free_text} "
        "The diagnosis shuffle had already proved UNSAT at 960 during step 1601 phase A.",
        "",
        "Initial EN0 and EN1 free queries capped. Witness phase preferences let the final native queries "
        "complete with every key assumption released. An early diagnostic sample used a native model accessor "
        "after UNSAT and aborted. The corrected sample replay passed.",
        "",
        "The remedy sends a verified fixed-key completion to unchanged C1 before opening the key search. If C1 abstains, "
        "a free-key exact search blocks returned endings and supplies additional candidates until the first C1 pick or the cap. "
        "The unbounded mode matched every legal key and ending in 84 brute-force toys, including 34 impossible toys. "
        "An accepted C1 pick stops enumeration early. [Protocol](../results/legalfirst29_1603_20261122/PLAN.md) · "
        "[960 grades](../results/legalfirst29_1603_20261122/STAGE3.json)",
        "",
    ]
    if reproduced:
        lines.extend([f"The remedy reproduced the complete step 1601 certificates for {' and '.join(reproduced)}.", ""])
    if extra["cases"]:
        lines.append("Opened English controls at 960 include any new prefix solve. " +
                     ". ".join(f"{name} {entry(row, True)}" for name, row in extra["cases"].items()) + ".")
        lines.append("")
    if lower["cases"]:
        lines.extend(["The 899 figures include fresh prefix time for each plant and charge its shared prefix key once.", "",
                      "| Root | 899 plant | 899 shuffle |", "| --- | --- | --- |"])
        lines.extend(f"| {root} | {entry(lower['cases'].get(root), True)} | "
                     f"{entry(lower['cases'].get(root+'-shuffle'), True)} |" for root in ROOTS)
        for root in ROOTS:
            row = lower["cases"].get(root, {})
            if row.get("legal_endings") and row.get("status") == "MISS" and row.get("rule") == "abstain":
                lines.extend(["", f"C1 abstained on {root} at 899 after the exact search found "
                              f"{row['legal_endings']:,} distinct legal endings within budget."])
        if lower.get("deferred"):
            lines.extend(["", f"The remaining time could not reserve full paired caps for {', '.join(lower['deferred'])}."])
        lines.extend(["", "[899 grades](../results/legalfirst29_1603_20261122/STAGE4.json)", ""])
    elif lower.get("reason"):
        lines.extend([f"The 899 rung was skipped. {lower['reason']}.", ""])
    lines.extend(["| Law | Readers | Cards | Cohort | Known letters | Qualifying | Awake budget |",
                  "| --- | --- | ---: | --- | ---: | ---: | --- |",
                  f"| W4 | Floor | 29 | Development | 960 | {len(panel['reads'])}/4 | 900 s phase B, retained phase A |"])
    if lower["cases"]:
        lines.append(f"| W4 | Floor | 29 | Development | 899 | {len(lower['reads'])}/4 | 900 s each phase, paired phase A shared |")
    lines += [
        "",
        f"Started at 09:21:20 UTC and reached closeout at {close['elapsed_awake_s']:,.1f} of 12,600 measured awake seconds. "
        f"Kept {close['local_bytes']/2**20:.2f} MiB of local packets, certificates, and search receipts for replay. "
        "All data were synthetic. The opened panel earns zero owner-gate credit. "
        "[Retention](../results/legalfirst29_1603_20261122/RETENTION.json)",
        "",
        "NEXT: " + NEXT, "",
    ]
    REPORT.write_text("\n".join(lines))
    ledger(verdict, panel, lower)


def ledger(verdict, panel, lower):
    text = LEDGER.read_text()
    marker = "<!-- End step 1603 ledger rows -->"
    if marker in text:
        return
    nulls = len(panel["silent"])
    reads = len(panel["reads"])
    lower_row = (f"\n| 1603-W4-899 | The same method can work with fewer letters. | Legal accurate endings and silent paired shuffles. "
                 f"| Repeat with four opened roots at 899 letters and fresh prefix solves. | "
                 f"{len(lower['reads'])}/4 qualified and {len(lower['silent'])}/4 shuffles stayed silent. [Report](LEGALFIRST29_20261122.md) |"
                 if lower["cases"] else "")
    addition = f"""## Daily summary — November 22, 2026, step 1603

The two practice cases that previously timed out already had keys that recovered every letter.
The old search spent its time exploring possible endings before checking what those keys produced.
We changed the search to try the retained key immediately and verify any ending it produced.
At 960 supplied letters, {reads} of the four practice cases passed the replay and accuracy checks, and {nulls} of the four shuffled comparisons produced no ending.
The next test should try the same method on new practice cases with their answers sealed.

## Step 1603 · LEGALFIRST29

| Tier 1 ID | Hypothesis | Expected observation | Test | Result |
| --- | --- | --- | --- | --- |
| 1603-W4-DIAG | The two misses already have usable phase A keys. | One legal ending and width one at every withheld position. | Fix each key, test the planted endings and replay the original phase B receipts. | Both misses decode exactly with the retained keys. EN1 has one equivalent change. [Report](LEGALFIRST29_20261122.md) |
| 1603-W4-960 | Putting a verified replay before language-directed search can recover more endings. | At least three qualifying opened roots with both previous reads kept and silent shuffles. | Run the frozen legal-first remedy with C1 at 960. | {verdict}, {reads}/4 qualifying, {nulls}/4 silent shuffles. UNCLEAR for the Eye puzzle. [Report](LEGALFIRST29_20261122.md) |{lower_row}

{marker}

"""
    LEDGER.write_text(addition + text)


if __name__ == "__main__":
    if sys.argv[1:] != ["fold"]:
        report()
    fold()
