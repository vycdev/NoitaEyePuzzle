"""Frozen tg2103-v1 composition and its opened synthetic power pilot."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Event
from unittest.mock import patch

import cg2100_runtime as p31
import sf2097_search as search
from cd2089_banks import pattern
from dr2012_model import LENGTHS, replay, support
from ft1578_runtime import ROOT, pin, read, verify, write
from pn2020_sheets import source_closure
from sf2097_oracle import audit
from tg2103_run import (BUDGET, BUILD, EYE, OUT, SIZES, WORK, begin, check, checkpoint,
                        initialize, pinned_json, time_left)

PLAN = OUT / "TG2103_V1.json"
FREEZE = OUT / "TG2103_V1_SHA256.json"
CONTROLS = ("2100-W4", "2100-tree-shuffle", "2097-tree-shuffle", "2097-near")
CAPPED = ("2100-EN1", "2097-D3")
WORKERS = 2


def opened():
    p31_packets = read(p31.PACKETS)["packets"]
    p31_rows = read(p31.OUT / "STAGE2.json")["results"]
    retained = {item["path"]: item for item in read(p31.OUT / "RETAINED.json")["files"]}
    p31_answers_path = (p31.WORK / "evaluator/answers.json").relative_to(ROOT)
    p31_answers = retained[str(p31_answers_path)]
    p31_roles = ("EN1", "EN2", "FI1", "FI2")
    sources = {f"2100-{role}": p31_packets[p31_rows[role]["opaque"]]
               for role in (*p31_roles, "W4", "tree-shuffle")}
    answers = {f"2100-{role}": dict(file=p31_answers, role=role) for role in p31_roles}

    profile = pinned_json(read(p31.ARCHIVE / "STAGE1.json")["inputs"])
    recent = read(p31.ARCHIVE / "STAGE2.json")
    retained = {item["path"]: item for item in read(p31.ARCHIVE / "RETAINED.json")["files"]}
    for role in ("D1", "D2", "D3", "D4"):
        sources[f"2097-{role}"] = profile["true"][role]
        path = p31.ARCHIVE / "generated/profile" / f"{role}-answer.json"
        answers[f"2097-{role}"] = dict(file=retained[str(path.relative_to(ROOT))])
    for role in ("tree-shuffle", "near"):
        sources[f"2097-{role}"] = pinned_json(recent["controls"][role]["journal"])["identity"]["source"]
    for spec in sources.values():
        verify(spec)
    for entry in answers.values():
        verify(entry["file"])
    return sources, answers


def freeze():
    begin("FREEZE")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    sources, answers = opened()
    built = read(OUT / "STAGE0_BUILD.json")
    eye = pinned_json(read(p31.PLAN)["eye_plan"])
    assert eye["first_tier"]["reader"].startswith("Frozen sp2097-v1 range model")
    assert read(p31.ARCHIVE / "PORTFOLIO_PLAN.json")["use_refutation"] is False
    dependencies = source_closure(("tg2103_pilot", "sb2005_worker", "sf2097_worker", "sf2097_oracle"))
    for path in (PLAN, FREEZE):
        if path.exists():
            raise FileExistsError(path)
    write(PLAN, dict(id="tg2103-v1", scope="Synthetic Noita puzzle sheets only", sizes=list(SIZES),
                     eye_contract=pin(EYE), source=[pin(path) for path in dependencies],
                     archived_oracle=pin(p31.ARCHIVE / "ORACLE.json"),
                     builds=built["binaries"], backend=built["backend"], portfolio=built["portfolio"],
                     budget_cpu_s=BUDGET, workers=WORKERS,
                     tier1=dict(width=[SIZES.start, SIZES.stop - 1], cap=eye["first_tier"]["per_pattern_cap"],
                                proof="One all-size range call. KEYLESS refutes all nine. Any other result "
                                      "supplies no individual size refutations. Retain any legal witness."),
                     tier2=dict(screen_cpu_s=p31.SCREEN_CAP, use_refutation=False,
                                rule="Run the unchanged 2097 screen and portfolio on all range survivors. "
                                     "Debit actual range CPU before the portfolio slices. Preserve the "
                                     "30-second exact screens, arm order and slice ceilings. "
                                     "Prefer an earlier legal range witness if available."),
                     pilot=dict(packets=sources, answers=answers, controls=CONTROLS, report_only=CAPPED,
                                soundness="Zero true sizes refuted by the range, plus the archived 12-toy audit.",
                                power="All four controls must be proved keyless across 8–16. "
                                      "Any surviving size or legal key closes the pilot before sealing.")))
    write(FREEZE, dict(status="FROZEN_BEFORE_STAGE1", protocol=pin(PLAN)))
    checkpoint("FREEZE", status="FROZEN", hash_receipt=pin(FREEZE))


def verified_plan():
    plan = pinned_json(read(FREEZE)["protocol"])
    for item in [*plan["source"], *plan["builds"], plan["backend"], plan["portfolio"],
                 plan["eye_contract"], plan["archived_oracle"]]:
        verify(item)
    return plan


def run_range(directory, source, scripts=ROOT / "scripts"):
    return search.solve(directory / "range", source, [SIZES.start, SIZES.stop - 1],
                        p31.SCREEN_CAP, scripts)


def range_result(first):
    proved = list(SIZES) if first["status"] == "KEYLESS" else []
    return dict(range=first, range_refuted_sizes=proved, range_survivors=[m for m in SIZES if m not in proved])


def run_portfolio(directory, source, first, scripts=ROOT / "scripts"):
    row = range_result(first)
    assert first["status"] in search.TERMINAL | {"AWAKE_LIMIT"}
    if first["status"] in {"KEYLESS", "AWAKE_LIMIT"}:
        return dict(row, status=first["status"], cpu_s=first["cpu_s"], key=None, portfolio=None,
                    proved_sizes=row["range_refuted_sizes"], surviving_sizes=row["range_survivors"])

    initial = search.screen(directory / "screen", source, scripts, stop_on_key=True)
    complete = len(initial) == len(SIZES) or any(item["status"] == "KEY" for item in initial.values())
    if not complete or any(item["status"] not in search.TERMINAL for item in initial.values()):
        key = first if first["status"] == "KEY" else None
        proved = [size for size, item in initial.items() if item["status"] == "KEYLESS"]
        return dict(row, status="KEY" if key else "AWAKE_LIMIT", key=key, portfolio=None,
                    proved_sizes=proved, surviving_sizes=[size for size in SIZES if size not in proved],
                    cpu_s=first["cpu_s"] + sum(r["cpu_s"] for r in initial.values()))

    # Carry the range charge in the existing journal as a screen receipt without a fixed-size arm.
    initial[None] = dict(first, status="RANGE_CHARGE")
    second = search.portfolio(directory, source, initial, False, scripts)
    second["surviving"].remove(None)
    proved = sorted(set(row["range_refuted_sizes"]) | set(proved_by_portfolio(second)))
    surviving = [size for size in SIZES if size not in proved]
    key = first if first["status"] == "KEY" else second["key"]
    status = "KEY" if key else second["status"]
    assert (status == "KEYLESS") == (proved == list(SIZES))
    assert second["interrupted_charge"] == 0 and second["cpu_s"] <= BUDGET
    return dict(row, status=status, key=key, portfolio=second, cpu_s=second["cpu_s"],
                proved_sizes=proved, surviving_sizes=surviving)


def proved_by_portfolio(row):
    journal = pinned_json(row["journal"])
    attempts = journal["identity"]["screen"] + journal["events"]
    return [event["width"] for event in attempts if event["status"] == "KEYLESS"]


def run_sheet(directory, source, scripts=ROOT / "scripts"):
    return run_portfolio(directory, source, run_range(directory, source, scripts), scripts)


def batch(jobs, progress):
    stop = Event()

    def child_clock():
        return 0 if stop.is_set() else time_left()

    rows = {}
    with patch.multiple(search, BUILD=BUILD, time_left=child_clock):
        with ThreadPoolExecutor(max_workers=WORKERS) as workers:
            pending = {workers.submit(action, *args): name for name, (action, *args) in jobs.items()}
            try:
                for finished in as_completed(pending):
                    name = pending[finished]
                    row = rows[name] = finished.result()
                    write(progress, rows)
                    print(f"{name} {row['status']} {row['cpu_s']:.3f} CPU s", flush=True)
            except BaseException:
                stop.set()
                for future in pending:
                    future.cancel()
                raise
    return rows


def truth(spec):
    value = pinned_json(spec["file"])
    return value["answers"][spec["role"]] if "role" in spec else value


def stage1():
    begin("STAGE1")
    plan = verified_plan()
    setup = plan["pilot"]
    packets = setup["packets"]
    roots = {name: WORK / "pilot" / name for name in packets}
    (WORK / "pilot").mkdir(exist_ok=True)
    truths = {name: truth(spec) for name, spec in setup["answers"].items()}
    for name, answer in truths.items():
        packet = pinned_json(packets[name])
        assert support(answer["key"]) == answer["size"] and answer["size"] in SIZES
        assert pattern(answer["plaintext"]) == packet["pattern"]
        assert replay(answer["key"], answer["plaintext"], packet["ciphertext"]) == LENGTHS
    toys = audit(check)
    prior = pinned_json(plan["archived_oracle"])
    assert all(toys[field] == prior[field] for field in ("rows", "fixed_comparisons", "legal_keys"))
    checkpoint("STAGE1_ORACLE", **toys)
    ranges = batch({name: (run_range, roots[name], source) for name, source in packets.items()},
                   WORK / "pilot/range_progress.json")
    refuted_true = [name for name in truths if ranges[name]["status"] == "KEYLESS"]
    complete = all(item["status"] in search.TERMINAL for item in ranges.values())
    checkpoint("STAGE1_RANGE", status="FAIL" if refuted_true else "PASS" if complete else "INCOMPLETE",
               true_refuted=refuted_true, true_cribs=len(truths), rows={name: range_result(row)
                                                                      for name, row in ranges.items()},
               cpu_s=round(sum(row["cpu_s"] for row in ranges.values()), 6))
    rows = {}
    diagnosable = setup["controls"] + setup["report_only"]
    if complete and not refuted_true:
        rows = batch({name: (run_portfolio, roots[name], packets[name], ranges[name]) for name in diagnosable},
                     WORK / "pilot/composed_progress.json")
        for name in setup["report_only"]:
            search.score(rows[name], truths[name])
    unresolved = [name for name in setup["controls"] if rows.get(name, {}).get("status") != "KEYLESS"]
    false_alarms = [name for name in setup["controls"] if rows.get(name, {}).get("key")]
    shown = {name: rows[name] for name in setup["controls"] if name in rows}
    reports = {name: rows[name] for name in setup["report_only"] if name in rows}
    status = "FAIL" if refuted_true or false_alarms else "INCOMPLETE" if not complete or any(
        row["status"] == "AWAKE_LIMIT" for row in shown.values()) else "FAIL" if unresolved else "PASS"
    cpu = toys["cpu_s"] + sum(row["cpu_s"] for name, row in ranges.items() if name not in rows)
    cpu += sum(row["cpu_s"] for row in rows.values())
    checkpoint("STAGE1", status=status, soundness="PASS" if complete and not refuted_true else "STOP",
               range=pin(OUT / "STAGE1_RANGE.json"), oracle=pin(OUT / "STAGE1_ORACLE.json"),
               true_cribs=len(truths), true_refuted=refuted_true, controls=shown, capped_plant_reports=reports,
               controls_unresolved=unresolved, false_alarms=false_alarms, cpu_s=round(cpu, 6))


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "stage1"))
    stage = parser.parse_args().stage
    initialize()
    try:
        globals()[stage]()
    except (Exception, KeyboardInterrupt) as exc:
        checkpoint(f"{stage.upper()}_ERROR", status="ERROR", error=f"{type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main()
