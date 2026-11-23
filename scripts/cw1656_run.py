"""Freeze and run the step 1656 width-five practice continuation."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from importlib.metadata import version
import os
from pathlib import Path
import resource
from shutil import disk_usage
import subprocess
from time import sleep

from cw1655_worker import coordinates
from cw1656_worker import leaf_order
from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin, same_bytes
from wf1641_fullcrop import checked, verify_key

OUT = ROOT / "results/widthfivefinish29_1656_20261123"
OLD = ROOT / "results/widthfivecube29_1655_20261123"
WORK = ROOT / "generated/cw1656"
BRIDGE = WORK / "cw1656_deadline.dylib"
FREEZE = OUT / "FREEZE.json"
ROOTS = ("EN0", "EN1", "FI1")
BUDGETS = {"EXACT": 600, "EN0": 2400, "EN1": 3000, "FI1": 2700, "FI1-shuffle": 450}
MIN_DISK = 6 * GIB


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    seconds = awake() - start["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(seconds, 3),
               remaining_seconds=round(start["hard_awake_seconds"]-seconds, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status", ""), flush=True)
    return row


def begin(stage):
    free = disk_usage(WORK).free
    checkpoint(f"{stage}_START", status="STARTED", free_disk_bytes=free)
    if free < MIN_DISK:
        raise RuntimeError("Free disk is below the required 6 GiB")
    if remaining() <= 0:
        raise TimeoutError("Four measured awake hours elapsed")


def environment():
    env = os.environ.copy()
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        env[key] = "1"
    for key in ("TMPDIR", "TMP", "TEMP"):
        env[key] = str(WORK / "tmp")
    env.update(PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(WORK / "cache"),
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"), MallocSpaceEfficient="1")
    return env


def freeze():
    begin("STAGE0")
    assert not FREEZE.exists()
    old_freeze = read(OLD / "FREEZE.json")
    assert old_freeze["sat"] == version("python-sat")
    old_inputs = read(OLD / "INPUTS.json")
    expected = old_inputs["inputs"]
    assert expected == old_freeze["inputs"]
    for spec in old_freeze["code"] + old_inputs["old_solver_files"]:
        checked(spec)
    for tag, spec in expected.items():
        data = read(checked(spec, ROOT / f"generated/supportladder1653/inputs/{tag}.json"))
        assert data["n"] == 29 and data["a"] == 27 and data["sites"] == [x*29//27 for x in range(27)]
        assert not data["names"] and not data["moves"] and list(map(len, data["crib"])) == list(LENGTHS)
    old_panel = read(OLD / "STAGE3.json")["roots"]
    continuations, shuffles = {}, {}
    for tag, expected_count in (("EN0", 19), ("EN1", 48)):
        previous = read(OLD / f"RUN_{tag}.json")
        assert previous["status"] == "TIME_CAP"
        detail = previous["detail"]
        plan, leaves = detail["split"], detail["open_leaves"]
        assert len(leaves) == previous["open_leaves"] == old_panel[tag]["plant"]["open_leaves"] == expected_count
        assert list(map(list, coordinates(plan))) == old_panel[tag]["flags"]
        assert len(plan) == 8 and len(set(map(tuple, leaves))) == len(leaves)
        excluded = detail["propagation_prefixes"] + detail["row_rejected_leaves"]
        excluded += [row["prefix"] for row in detail["sat_refutations"]]
        continuations[tag] = dict(plan=plan, leaves=leaves, excluded=excluded,
                                  frozen_order=leaf_order(plan, leaves),
                                  previous_leaf_seconds=detail["leaf_slice_seconds"])
        control = read(OLD / f"RUN_{tag}-shuffle.json")
        assert control["status"] == "UNSAT" and control["open_leaves"] == 0
        shuffles[tag] = dict(status=control["status"], seconds=control["dispatch_seconds"],
                             receipt=pin(OLD / f"RUN_{tag}-shuffle.json"))
    flags = ("letters", "letter_26_first", "per_letter", "flag_count", "conflict_ladder",
             "rank", "seed", "sat", "row_check")
    sources = [ROOT / "scripts" / f"cw1656_{name}" for name in
               ("deadline.cpp", "worker.py", "checks.py", "run.py")]
    subprocess.run(["clang++", "-std=c++17", "-O2", "-dynamiclib", str(sources[0]), "-o", str(BRIDGE)],
                   env=environment(), check=True, timeout=60)
    inherited = [pin(OLD / name) for name in ("FREEZE.json", "INPUTS.json", "STAGE3.json",
                                              "RUN_EN0.json", "RUN_EN1.json")]
    checkpoint("FREEZE", status="FROZEN", inputs=expected, inherited=inherited,
               code=list(map(pin, sources)), native_bridge=pin(BRIDGE), prior_shuffles=shuffles,
               split_settings={key: old_freeze[key] for key in flags}, continuations=continuations,
               allowances=[60, 240, 960], budgets=BUDGETS, seal_margin_seconds=.25,
               schedule="One bounded visit per living leaf per sweep; repeat the recorded conflict ladder tail. "
                        "Share learning within an arm. Apply prior exclusions as redundant prefix clauses in English.",
               rank="Descending product of one plus each flag's 1655 trail length on the chosen polarity; "
                    "ties in ascending binary leaf order. FI1 computes 1655 trails before solving. "
                    "Its shuffle inherits the full plan and its ordering scores.",
               diagnostic_order="Ascending binary leaf index among initially open leaves.",
               accounting="New native awake time since rebuilt solver. Cumulative across rounds; "
                          "keep historical 1655 time separate. Require results to return within each cutoff.",
               grading="First legal witness with 9/9 bodies and 1027/1027 supplied letters verified independently. "
                       "Both English arms run; FI1 and its shuffle run only if both English arms pass. "
                       "The FI1 shuffle must be UNSAT. No fresh or unknown-plaintext credit.",
               workers=1, known_letters=1027, cards=29, width=5)
    checkpoint("STAGE0", status="PASS", packet_hashes=6, english_open_leaves=[19, 48],
               freeze=pin(FREEZE))


def launch(label, stop, *args):
    exact = label == "EXACT"
    output = WORK / "outputs" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    script = ROOT / "scripts" / ("cw1656_checks.py" if exact else "cw1656_worker.py")
    assert not output.exists()
    with log.open("x") as stream:
        child = subprocess.Popen([str(PYTHON), "-B", str(script), str(output), str(stop), *map(str, args)],
                                 stdout=stream, stderr=subprocess.STDOUT, env=environment())
        killed = False
        try:
            while True:
                pid, state, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                left = stop - awake()
                if left <= 0:
                    killed = True
                    child.kill()
                    _, state, usage = os.wait4(child.pid, 0)
                    break
                sleep(min(.2, left))
        except BaseException:
            child.kill()
            _, _, _ = os.wait4(child.pid, 0)
            raise
        child.returncode = os.waitstatus_to_exitcode(state)
    end = awake()
    raw = read(output) if output.exists() else {}
    state = "ARM_CAP" if killed else "ERROR" if child.returncode else raw.get("status", "ERROR")
    grade = None
    certificate = raw.pop("certificate", None)
    if state == "SAT":
        data = read(args[0])
        assert data["crib"] == certificate["plaintext"]
        grade = verify_key(data, certificate)
        assert grade["exact_bodies"] == 9 and grade["exact_letters"] == 1027
    return dict(status=state, dispatch_seconds=end-(stop-BUDGETS[label]),
                budget_seconds=BUDGETS[label], exit=child.returncode, reaped=True,
                cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=usage.ru_maxrss,
                watchdog_killed=killed, output_pin=pin(output) if output.exists() else None,
                independent_replay=grade,
                error_tail=log.read_text()[-4000:] if state == "ERROR" else None,
                detail=raw)


def run_stage(stage, label, settings, matched=None):
    begin(stage)
    budget = settings["budgets"][label]
    if remaining() < budget:
        return checkpoint(stage, status="BLOCKED_TIME", budget_seconds=budget)
    args = (FREEZE, BRIDGE) if label == "EXACT" else (
        ROOT / settings["inputs"][label]["path"], FREEZE, BRIDGE, label, matched or "-")
    row = launch(label, awake() + budget, *args)
    return checkpoint(stage, root=label, **row)


def panel():
    settings = read(FREEZE)
    exact = run_stage("STAGE1", "EXACT", settings)
    if exact["status"] != "PASS":
        checkpoint("STOP", status="STAGE1_STOP", reason=exact["status"])
        return
    english = [run_stage(stage, tag, settings) for stage, tag in zip(("STAGE2", "STAGE3"), ROOTS)]
    if all(row["status"] == "SAT" for row in english):
        plant = run_stage("STAGE4_PLANT", "FI1", settings)
        if plant.get("detail", {}).get("split") is not None and plant.get("output_pin"):
            shuffle = run_stage("STAGE4_SHUFFLE", "FI1-shuffle", settings,
                                WORK / "outputs/FI1.json")
        else:
            shuffle = dict(status="BLOCKED", reason="FI1 worker did not seal a split plan")
        checkpoint("STAGE4", status="MEASURED", plant=plant["status"], shuffle=shuffle["status"],
                   shuffle_required="UNSAT")
    else:
        begin("STAGE4")
        checkpoint("STAGE4", status="SKIPPED", reason="Both English roots must replay exactly",
                   english={row.get("root", stage): row["status"]
                            for row, stage in zip(english, ("STAGE2", "STAGE3"))})


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--start-utc")
    parser.add_argument("--start-awake", type=float)
    parser.add_argument("--freeze-only", action="store_true")
    parser.add_argument("--after-freeze", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("tmp", "cache", "logs", "outputs"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    start = OUT / "START.json"
    if not start.exists():
        started = args.start_awake if args.start_awake is not None else awake()
        timestamp = args.start_utc or datetime.now(timezone.utc).isoformat()
        write(start, dict(utc=timestamp, start_awake=started, hard_awake_seconds=14400,
                          initial_disk_free_bytes=disk_usage(WORK).free))
    if not args.after_freeze:
        freeze()
    if not args.freeze_only:
        panel()


if __name__ == "__main__":
    main()
