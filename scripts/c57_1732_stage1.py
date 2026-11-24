"""Fix the menu rule from opened cases and finish the archive-only coverage audit."""
from pathlib import Path

import c57_1732_run as task
from ft1578_runtime import ROOT, awake, pin, read


def audit(label, end):
    dest = task.OUT / f"AUDIT_{label.upper().replace('-', '_')}.json"
    if not dest.is_file():
        log = task.launch_local("audit", (label, dest), f"{label}-exact", 750, end)
        assert log["returncode"] == 0 and not log["watchdog"], (log, (ROOT/log["log"]["path"]).read_text())
    return dest, read(dest)


def summary(row):
    if "rows" not in row:
        return {k: row[k] for k in ("grade_basis", "used_absent", "used_supplied", "stored_rows")}
    used = row["rows"] if row["label"].endswith("shuffle") else [
        item for item in row["rows"] if item["use"] != "unused"]
    needed = max(item["native_rank"] for item in used)
    allowed = max(item["root_rank"] for item in used)
    stats = row["rank_curves"]["adaptive"]["1024"]
    adaptive = [item["menu_ranks"]["adaptive"] for item in used]
    return dict(grade_basis=row["grade_basis"], targets=len(used),
                misses=sum(item["stored_rank"] is None for item in used), menu_v3=row["stored_rows"],
                native_depth=needed, native_size=sum(min(needed, x["native_total"]) for x in
                                                     {item["letter"]: item for item in row["rows"]}.values()),
                admissible_depth=allowed, adaptive_depth=max(rank for rank in adaptive if rank is not None),
                adaptive_size=row["adaptive_rows"], adaptive_covered=stats["covered"],
                menus={key: row["rank_curves"]["adaptive"][key] for key in ("8", "32", "128", "256", "512", "1024")})


def fix(end):
    paths, records = zip(*(audit(label, end) for label in ("opened-en", "opened-fi")), strict=True)
    assert all(row["native_arithmetic"] for row in records)
    stats = list(map(summary, records))
    passed = all(row["adaptive_covered"] == row["targets"] and
                 row["adaptive_size"] <= 4 * row["menu_v3"] for row in stats)
    path = task.OUT / "MENU_RULE.json"
    if not path.exists():
        sources = sorted(Path("scripts").glob("c57_1732_*"))
        code = [pin(ROOT / p) for p in sources if p.stem != "c57_1732_close"]
        task.run.checkpoint("MENU_RULE", status="FIXED_FROM_OPENED_CASES" if passed else "COVERAGE_GATE_MISS",
                           variant="adaptive", regular_depth=256, maximum_depth=1024, wide_letters=8,
                           first_preserved=8, calibration=[pin(path) for path in paths], code=code,
                           native_library=pin(task.TMP / "rows.dylib"),
                           opened=dict(zip(("opened-en", "opened-fi"), stats, strict=True)),
                           rule="Keep the stored first eight; continue the adopted v3 ranking among root-"
                                "compatible rows, alternating with archived soft ranking on incomplete "
                                "prefixes. Give 1,024 slots to the eight least-used supplied action rows "
                                "and 256 to the others; the identity row has one. Deduplicate in order.",
                           changes="Fixed starting rows, names and repair margins. Last ranked cutoff "
                                   "takes the available per-letter menu. Earlier cuts, caps and repair are inherited.",
                           allowlist="Opened 1725 EN and 1729 FI only for menu rule confirmation. "
                                     "No EN1 planted-row or plaintext content read before this record.")
    return read(path)


def main():
    task.initialize()
    assert read(task.OUT / "STAGE0.json")["status"] == "PASS"
    end = task.run.begin(1, 3600)
    plan = fix(end)
    labels = ("opened-en", "opened-fi", "en0", "fi0", "en-shuffle", "fi-shuffle", "en1")
    cases = {}
    for label in labels:
        path, row = audit(label, end)
        cases[label] = summary(row) | dict(receipt=pin(path))
    task.run.checkpoint("STAGE1", status="PROCEED" if plan["status"] == "FIXED_FROM_OPENED_CASES" else "COVERAGE_GATE_MISS",
                        cases=cases, rule=pin(task.OUT / "MENU_RULE.json"),
                        cost="Stock v3 adds at most 57 implication clauses per newly encoded row "
                             "plus cutoff clauses and their per-slot unions. Up to 9,472 extra rows "
                             "add up to 539,904 implication clauses. Exact repair ignores menus. "
                             "The whole-message engine can lift the last menu cut entirely.")


if __name__ == "__main__":
    main()
