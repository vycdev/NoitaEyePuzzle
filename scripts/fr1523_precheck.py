"""Verify the step 1521 seal and run its toy oracle without opening the panel."""
import os
from shutil import disk_usage
from stat import S_IMODE
from subprocess import CalledProcessError

import pr1521_run as run
from pr1521_fresh import INPUTS, PLAN, SEAL, SEED, MIN_ENTRY

ROOT, WORK, runtime = run.ROOT, run.WORK, run.runtime
BULK = ROOT / "generated/fr1523"
OUT = ROOT / "results/freshrw25_1523_20261120"


def check():
    run.setup()
    runtime.OUT, runtime.HARD = OUT, 14400
    clock = BULK / "clock.json"
    os.environ["RO25B_HANDOFF_CLOCK"] = str(clock)
    runtime.checkpoint("START", status="RUNNING", initial=run.read(clock))
    problems = []
    handoff = run.read(run.OUT / "HANDOFF_CHECK.json")
    seal = run.read(SEAL)
    stage = run.read(run.OUT / "STAGE3.json")
    withhold_receipts = {"FRESH_INPUT_SEAL.json", "FRESH_PACKETS.json",
                        "FRESH_PLAN.json", "FRESH_SOURCES.json"}
    existing = sorted(str(p) for p in run.OUT.glob("FRESH_*.json") if p.name not in withhold_receipts)
    existing += [str(p) for p in (WORK / "fresh", WORK / "handoff_clock.json") if p.exists()]
    mode = S_IMODE(SEED.stat().st_mode)
    if (mode != 0 or handoff["evaluator_opened"] or handoff["solver_calls"] != 0
            or stage["status"] != "SEALED_HANDOFF" or stage["solver_calls"] != 0 or existing):
        problems.append(dict(check="unopened evaluator and zero solver calls",
                             mode=f"{mode:03o}", prior_status=stage["status"], existing=existing))
    plan = run.read(PLAN)
    deps = plan["dependencies"]
    if len(deps) != 125:
        problems.append(dict(check="dependency count", expected=125, actual=len(deps)))
    for spec in (stage["input_seal"], seal["plan"], seal["packets"], plan["sources"], *deps):
        path = ROOT / spec["path"]
        actual = run.pin(path) if path.is_file() else None
        if actual is None or any(actual[key] != spec[key] for key in ("bytes", "sha256")):
            problems.append(dict(check="frozen hash or size", expected=spec, actual=actual))
    for path, revision in ((PLAN, "9b86a2f8c"), (INPUTS, "3ed8ae38f"), (SEAL, "3ed8ae38f"),
                           (run.OUT / "STAGE3.json", "5e940ef14"),
                           (run.OUT / "HANDOFF_CHECK.json", "8c44f0b0c"), (SEAL, "origin/main")):
        try:
            run.committed(path, revision)
        except (AssertionError, CalledProcessError) as error:
            problems.append(dict(check="published bytes", path=str(path), revision=revision,
                                 error=str(error)))
    if problems:
        runtime.checkpoint("STAGE0", status="FAIL", problems=problems)
        raise SystemExit(1)
    packets = run.read(INPUTS)
    fields = {"a", "ciphertext", "crib", "lm", "moves", "n", "names", "source_model"}
    assert set(packets) == set(run.CASES)
    assert all(row.keys() == fields and row["n"] == 29 for row in packets.values())
    for raw in packets.values():
        assert [len(row) for row in raw["ciphertext"]] == plan["framing"]["lengths"]
        assert [sum(x is not None for x in row) for row in raw["crib"]] == plan["framing"]["prefixes"]
    run.verify_shuffle(run.from_data(packets["en0"]), run.from_data(packets[run.NULL]))

    toy = BULK / "toy.json"
    timing, = runtime.pair_jobs(run.Job(BULK / "toy_child", 180, lambda began: [
        run.PYTHON, "-B", ROOT / "scripts/pr1521_checks.py", "toys", toy, began]))
    rows = run.read(toy)
    assert timing["reaped"] and timing["watchdog"] is None and timing["returncode"] == 0
    assert len(rows) == 192
    runtime.checkpoint("STAGE0", status="PASS", dependencies=len(deps), packets=len(packets),
                       matched_shuffle=True, reader_positions_absent=True,
                       seed_mode="000", evaluator_opened=False, panel_solver_calls=0,
                       toy_comparisons=len(rows), toy_receipt=run.pin(toy), toy_child=timing)
    assert runtime.remaining() >= 13500 and runtime.remaining() >= MIN_ENTRY
    if disk_usage(WORK).free < 6 * run.GIB:
        raise SystemExit("Less than 6 GiB free before the frozen handoff")
    runtime.checkpoint("STAGE1_START", status="READY",
                       command="~/eyeloop/venv/bin/python -B scripts/pr1521_run.py fresh-handoff",
                       frozen_awake_seconds=13500)


if __name__ == "__main__":
    check()
