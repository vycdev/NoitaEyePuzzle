"""Record gated stages, retained artifacts, and lane-one ledger handoffs."""

import re
import sys
from unittest.mock import patch

import sp1809_panel as panel
from sp1809_panel import CPU_CAP, SHUFFLE, expose_packets, run_workers
from sp1809_run import OUT, ROOT, WORK, awake, checkpoint, pin, read, setup, verify, write
from wd1806_data import DEVELOPMENT

MARKER = "<!-- END_SUPPORT6_1809 -->"


def has_menu_result(row):
    return row["status"] == "UNSAT" or (bool(row.get("used_letters"))
            and row.get("menus", {}).get("reported") == row["used_letters"])


def check_development_supports():
    """Recheck the actual archived plants after all candidate menus are sealed."""
    from sp1809_checks import admissible
    from sp1809_support import SupportSAT, case_from, extract, signature

    refs = read(OUT / "STAGE0.json")["replays"]
    results = {}
    for tag in DEVELOPMENT:
        case = case_from(read(panel.input_path(tag)))
        answer = read(ROOT / verify(refs[tag]["answer"])["path"])
        paths = extract(case)
        rows = answer["T"]
        signed = signature(rows, case.n)
        supports = [{p for p, old in enumerate(row) if old != p} for row in rows]
        assert admissible(paths, supports, signed, case.n)
        with SupportSAT(case, paths, 6) as solver:
            assert solver.solve(sorted(signed))
        results[tag] = dict(support_clauses=len(paths.clauses), short_routes=len(paths.short),
                            hard_violations=0, satisfiable_with_planted_supports=True)
    return results


def finalize_support():
    attempts = [("direct", "STAGE1"), ("native", "RETRY"), ("local", "PROJECTION")]
    reports = {method: report["cases"] for method, path in attempts
               if (report := read(OUT / f"{path}.json")) is not None}
    choices = {}
    for tag in (*DEVELOPMENT, SHUFFLE):
        tried = [(method, cases[tag]) for method, cases in reports.items() if tag in cases]
        if not tried:
            continue
        selected = next(((method, row) for method, row in tried if has_menu_result(row)),
                        max(tried, key=lambda attempt: attempt[1].get("menus", {}).get("reported", 0)))
        method, row = selected
        choices[tag] = dict(method=method, status=row["status"], menu_result_complete=has_menu_result(row),
                            menus=row.get("menus"),
                            used_letters=row.get("used_letters"), hits=row.get("hits"),
                            exact_six_hits=row.get("exact_six_hits"), qualifies=row.get("qualifies", False),
                            timings={engine: dict(status=result["worker"]["status"],
                                                  cpu_seconds=result["worker"].get("cpu_seconds"))
                                     for engine, result in tried})
        native = next((result for engine, result in tried if engine == "native"), None)
        if native and native["worker"].get("log"):
            log = (ROOT / native["worker"]["log"]["path"]).read_text()
            depths = re.findall(r"^native width=6 exact=False depth=(\d+) clauses=(\d+) result=(\w+)$", log, re.M)
            choices[tag]["native_staged_checks"] = [dict(max_clause_length=int(bound), clauses=int(count), result=result)
                                                    for bound, count, result in depths]
    qualifying = sum(choices[tag]["qualifies"] for tag in DEVELOPMENT if tag in choices)
    shuffle = choices.get(SHUFFLE, {})
    controlled = shuffle.get("status") == "UNSAT" or (
        shuffle.get("menu_result_complete") and shuffle["menus"]["unique"] == 0
        and 10 * shuffle["menus"]["truncated"] >= 9 * shuffle["used_letters"])
    checkpoint("STAGE1_FINAL", status="PASS" if qualifying >= 3 and controlled else "GATE_MISS",
               support_gate_passes=qualifying, control_pass=controlled, cases=choices,
               checked_development_supports=check_development_supports() if choices else {},
               selection="First completed projection in direct, native, local order, otherwise most menus reported.")


def record():
    stage = read(OUT / "STAGE1_FINAL.json") or read(OUT / "STAGE1.json")
    assert stage["status"] != "PASS", "Values and reset stage must run after a support pass"
    checkpoint("STAGE2", status="GATED_BY_STAGE1", cpu_budget_per_deck=1500, cpu_seconds_used=0,
               development={tag: "UNRUN" for tag in DEVELOPMENT}, shuffle="UNRUN", archive_w4="UNRUN",
               method_changes=0, reason="Stage 1 did not meet the 3-of-4 support-menu power gate.")
    checkpoint("STAGE3", status="GATED_BY_STAGE1", pilot_english="UNRUN", pilot_finnish="UNRUN",
               shuffle="UNRUN", qualifying=0, drawn=0, sealed_draws=0, sealed_commitments=0)
    extra_caps = {name: read(OUT / f"{name}_PROTOCOL.json")["cpu_cap"] for name in ("RETRY", "PROJECTION")
                  if (OUT / f"{name}_PROTOCOL.json").exists()}
    write(OUT / "TRACKED_ROWS.json", dict(step=1809, law="W6", cards=83, supplied_letters=1027,
                                        sites_supplied=True, reset_withheld=True, opened=True,
                                        development_layouts=["floor", "non-adjacent"],
                                        support_menu_cap=8, support_cpu_budget_per_case=CPU_CAP,
                                        support_additional_cpu_caps=extra_caps,
                                        support_qualifying=stage["support_gate_passes"],
                                        support_cases=len(DEVELOPMENT), values_reset_cpu_budget_per_deck=1500,
                                        values_reset_cases_run=0, fresh_opened_drawn=0, gate_credit=0))
    folders = ["inputs", "solve", "logs"]
    if (WORK / "failed-projection").is_dir():
        folders.append("failed-projection")
    files = [pin(path) for folder in folders
             for path in sorted((WORK / folder).iterdir()) if path.is_file()]
    assert sum(item["bytes"] for item in files) < 2**30
    checkpoint("RETENTION", status="KEPT_FOR_REPLAY", files=files, bytes=sum(item["bytes"] for item in files),
               regenerate_command="python -B scripts/sp1809_closeout.py reproduce",
               dependencies=["macOS", "Python 3.12", "PySAT CaDiCaL 1.9.5", "pinned 1758 footprint launcher",
                             "pinned opened practice inputs from steps 1758 and 1806"],
               prior_preserved=["generated/wide6_1806", "generated/width83_1758",
                                "generated/sealw4na720_1801", "generated/rowgen_1797",
                                "generated/rowrepair_1798", "generated/w4repair_1784 (frozen reader)",
                                "committed sealed packets"])


def fold_pending():
    ledger = ROOT / "notes/IDEAS.md"
    body = ledger.read_text()
    pending = sorted(ledger.parent.joinpath("pending").glob("*_IDEAS_ROWS.md"))
    blocks = []
    for path in pending:
        info = pin(path)
        if info["sha256"] in body:
            continue
        marker = f"<!-- FOLDED1809 {info['path']} {info['sha256']} -->"
        rows = path.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        rows = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", rows)
        blocks.append(f"\n\n{marker}\n\n{rows}\n")
    if blocks:
        assert body.count(MARKER) == 1
        lead, tail = body.split(MARKER, 1)
        ledger.write_text(lead + MARKER + "".join(blocks) + tail)
    for path in pending:
        path.unlink()
    print(f"Folded or verified {len(pending)} pending ledger files")


def reproduce():
    expose_packets()
    deadline = awake() + 4500
    args = (deadline, WORK / "tmp/reproduction-timings.json")
    timing = run_workers(("soundness",), *args)
    assert timing["soundness"]["status"] == "FINISHED"
    timing = run_workers((*DEVELOPMENT, SHUFFLE), *args)
    assert all(item["status"] in {"FINISHED", "CPU_CAP"} for item in timing.values())
    for label, prefix in (("RETRY", "retry"), ("PROJECTION", "project")):
        protocol = read(OUT / f"{label}_PROTOCOL.json")
        if protocol:
            tags = [f"{prefix}-{tag}" for tag in protocol["selected"]]
            if label == "RETRY":
                tags.insert(0, "retry-toys")
            with patch.multiple(panel, ENTRY=ROOT / "scripts/sp1809_retry.py", CPU_CAP=protocol["cpu_cap"]):
                timing = run_workers(tags, deadline, WORK / "tmp" / f"reproduction-{prefix}.json")
            assert all(item["status"] in {"FINISHED", "CPU_CAP"} for item in timing.values())


if __name__ == "__main__":
    setup()
    {"finalize-support": finalize_support, "record": record, "fold": fold_pending,
     "reproduce": reproduce}[sys.argv[1]]()
