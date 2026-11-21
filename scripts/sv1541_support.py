"""Frozen inputs and bounded child launches for the SEEDVARY29 practice run."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import shutil
import subprocess

from sc1409_replay_io import parse, pin, read, verify, write
from sd1540_inputs import EN391, EN400, P1, P3, P4, SHUFFLE
import sd1540_watch as watch


ROOT = watch.ROOT
SOURCE = ROOT / "generated/sd1540"
SOLVER = SOURCE / "solver"
WORK = ROOT / "generated/sv1541"
OUT = ROOT / "results/seedvary29_1541_20261121"
PRIOR = ROOT / "results/seedport29_1540_20261121"
BG = ROOT / "results/budget29_1535_20261120"
RA = ROOT / "results/rowagree29_1538_20261121"
VARIANTS = tuple(range(15411, 15417))
LIMIT = 4 * 3600
CLOSEOUT_RESERVE = 300
PYTHON = watch.PYTHON
awake = watch.awake


def configure():
    watch.WORK = WORK
    watch.configure()


def start():
    return read(OUT / "START.json")["awake_clock"]


def checkpoint(name, **fields):
    elapsed = awake() - start()
    row = dict(utc=watch.utc(), awake_seconds=round(elapsed, 3),
               remaining_seconds=round(LIMIT - elapsed, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status", ""), flush=True)
    return row


def begin(stage):
    deadline = start() + LIMIT - CLOSEOUT_RESERVE
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=deadline)
    if awake() >= deadline:
        raise TimeoutError(f"{stage}: awake budget exhausted")
    return deadline


def run(jobs, deadline, stage):
    result = watch.supervise(jobs, 2, deadline, stage)
    for row in result.values():
        assert row["reaped"] and row["max_threads"] <= 1, row
    return result


def worker(name, cap, action, *args):
    output = WORK / "outputs" / f"{name}.json"

    def argv(begun):
        command = [PYTHON, "-B", ROOT / "scripts/sv1541_worker.py", action]
        if action == "search":
            mode, variant, spec, calls = args
            return [*command, mode, variant, spec["packet"]["path"], spec["root"]["path"],
                    output, begun + cap - .8, begun, calls]
        if action == "check":
            mode, variant, spec, *wrong = args
            return [*command, mode, variant, *(spec[field]["path"] for field in ("packet", "root", "answer")),
                    output, *wrong]
        return [*command, *args, output]

    return (name, cap, argv, SOLVER)


def indexed(rows):
    return {Path(row["copied"]["path"]).name: row["copied"] for row in rows}


def layout_assets(receipt):
    for name, row in receipt.items():
        dest = WORK / "assets" / name
        if not dest.exists():
            dest.symlink_to(row["path"])


def verify_inputs():
    import numpy
    import pysolvers

    prior = read(PRIOR / "INPUTS.json")
    budget = read(BG / "INPUTS.json")
    agree = read(RA / "INPUTS.json")
    scripts, assets = {}, {}
    for prior_group, budget_group, result in (
        ("solver", "solver_scripts", scripts), ("assets", "assets", assets)
    ):
        budget_files = indexed(budget[budget_group])
        assert budget_files.keys() == prior[prior_group].keys()
        for name, row in prior[prior_group].items():
            local = verify(row["copied"])
            assert budget_files[name]["sha256"] == local["sha256"]
            verify(budget_files[name])
            result[name] = local
    layout_assets(assets)
    assert prior["selector"] == budget["selector"]
    selector = [verify(row) for row in prior["selector"]]
    assert prior["runtime"] == budget["runtime"]
    runtime = [verify(row) for row in prior["runtime"]]
    assert {Path(row["path"]).resolve() for row in runtime} == {
        PYTHON.resolve(), Path(pysolvers.__file__).resolve()}
    controller = verify(prior["controller"]["copied"])
    assert controller["sha256"] == agree["controller"]["copy"]["sha256"]
    controller_paths = (ROOT / "scripts/bg1535_run.py",
                        ROOT.with_name("NoitaEyePuzzle-lane3") / "scripts/bg1535_run.py")
    for path in controller_paths:
        verify(dict(controller, path=str(path)))
    original = subprocess.check_output(
        ["git", "show", f'{agree["controller_commit"]}:scripts/bg1535_run.py'],
        cwd=ROOT, timeout=30)
    assert original == Path(controller["path"]).read_bytes()
    roots = read(SOURCE / "manifest.json")
    assert roots == prior["cases"]
    roots_1528 = read(ROOT / "results/known391_1525_20261120/FRESH_ROOTS.json")["cases"]
    finnish = read(ROOT / "results/findesc29_1530_20261120/R360_ROOTS.json")["cases"]
    board400 = verify(budget["cases"][EN400]["root"])
    sources = {EN400: dict(root=board400, packet=budget["cases"][EN400]["packet"]),
               EN391: roots_1528["fresh_en1"]}
    sources.update({label: finnish[f"{tag}_360"] for label, tag in (
        (P1, "P1"), (P3, "P3"), (P4, "P4"), (SHUFFLE, "shuffle"))})
    cases = {}
    for label, item in roots.items():
        assert label in sources
        case = parse(verify(item["packet"])["path"])
        raw_packet = verify(item["packet_archive"]["copied"])
        assert verify(sources[label]["packet"])["sha256"] == raw_packet["sha256"]
        assert case.packet() == parse(raw_packet["path"]).packet()
        assert case.n == 29 and case.a == 27 and case.readers == [29*x//27 for x in range(27)]
        assert not case.names and case.moves == {0: list(range(29))}
        assert len(case.ciphertext) == 9 and sum(map(len, case.ciphertext)) == 1027
        assert sum(line.index(None) for line in case.crib) == item["known"]
        root = verify(item["root"])
        assert root["sha256"] == verify(sources[label]["root"])["sha256"]
        assert Path(case.lm).name in assets and Path(case.source_model).name in assets
        assert case.lm == assets[Path(case.lm).name]["path"]
        assert case.source_model == assets[Path(case.source_model).name]["path"]
        cases[label] = dict(known=item["known"], packet=item["packet"], root=root,
                            source_packet=raw_packet)
    plant, null = [parse(cases[label]["packet"]["path"]) for label in (P3, SHUFFLE)]
    assert plant.crib == null.crib and plant.ciphertext != null.ciphertext
    for crib, left, right in zip(plant.crib, plant.ciphertext, null.ciphertext, strict=True):
        n = crib.index(None)
        assert left[:n] == right[:n] and Counter(left[n:]) == Counter(right[n:])
    checkpoint("INPUTS", status="PASS", cases=cases, solver=scripts, tables=assets,
               runtime=runtime, numpy_version=numpy.__version__, C1=selector,
               controller=controller, matched_shuffle=True)
    return roots


def plan_reached_remote():
    path = OUT / "PLAN.md"
    relative = path.relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                     cwd=ROOT, text=True, timeout=30).strip()
    original = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT, timeout=30)
    assert original == path.read_bytes()
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"],
                   cwd=ROOT, timeout=30, check=True)
    for name in ("diversifier", "worker", "support", "campaign"):
        driver = Path(f"scripts/sv1541_{name}.py")
        pinned = subprocess.check_output(["git", "show", f"{commit}:{driver}"], cwd=ROOT, timeout=30)
        assert pinned == (ROOT / driver).read_bytes(), driver
    return dict(commit=commit, **pin(path))


def initialize_clock():
    path = OUT / "START.json"
    receipt = read(path)
    at = datetime.fromisoformat(receipt["clock_recorded_utc"])
    first = datetime.fromisoformat(receipt["start_utc"])
    receipt.update(awake_clock=receipt["clock_recorded_awake"] - (at - first).total_seconds(),
                   clock="CLOCK_UPTIME_RAW", start_basis="Initial UTC and disk sample",
                   step=1541, lane=2, worker_slots=2)
    write(path, receipt)
