"""Run the guarded width-five practice study, one child at a time."""
from importlib.metadata import version
import os
from pathlib import Path
import resource
from shutil import disk_usage, rmtree
import signal
import subprocess
import sys
from time import sleep

from cf1583_worker import prefix_packet
from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin, same_bytes
import lg1603_runtime as runtime
from pf1474_select import GUARDS
from sc1409_sat import SEED
from we1647_checks import support
from we1647_worker import FULL_WIDTH, INITIAL_WIDTH
from wf1635_panel import grade_control, grade_plant
from wf1635_runtime import ASSETS, ENDING_BUDGET, PREFIX_BUDGET
import wf1641_fullcrop as baseline

OUT = ROOT / "results/widthescalate29_1647_20261123"
WORK = ROOT / "generated/widthescalate1647"
TAGS = baseline.TAGS
PANEL_BUDGET = 900
RESERVE = 240
FILENAMES = ("we1647_worker.py", "we1647_checks.py", "we1647_run.py")
STOCK = ROOT / "results/fullwidthfive_1641_20261122"


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    elapsed = read(OUT / "START.json")["hard_awake_seconds"] - left
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status"), flush=True)
    return row


def disk_check():
    free = disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"Disk below 6 GiB before dispatch: {free} bytes")
    return free


def begin(stage, budget=0):
    if remaining() < budget + RESERVE:
        raise TimeoutError(f"Insufficient awake time for {stage} plus closeout")
    checkpoint(stage + "_START", status="RUNNING", required_budget_seconds=budget,
               disk_free_bytes=disk_check())


def launch(label, budget, script, *args):
    begin(label, budget)
    output = WORK / "outputs" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    assert not output.exists()
    started_utc = utc()
    with log.open("x") as stream:
        started = awake()
        deadline = started + budget
        child = subprocess.Popen([str(PYTHON), "-B", str(ROOT / "scripts" / script),
                                  str(output), str(deadline), *map(str, args)],
                                 stdout=stream, stderr=subprocess.STDOUT, env=runtime.environment())
        timed_out = False
        try:
            while True:
                pid, state, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                left = deadline - awake()
                if left <= 0:
                    timed_out = True
                    child.kill()
                    _, state, usage = os.wait4(child.pid, 0)
                    break
                sleep(min(.20, left))
        except BaseException:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
            raise
        finally:
            child.returncode = os.waitstatus_to_exitcode(state)
        seconds = awake() - started
    raw = read(output) if output.exists() else {}
    status = ("TIME_CAP" if timed_out or seconds >= budget
              else "ERROR" if child.returncode else raw.get("status", "ERROR"))
    details = {k: raw[k] for k in ("build_seconds", "stock_cnf", "current_cnf", "selectors",
                                  "caps", "core_history", "sat", "full_width_unsat",
                                  "endings_found", "exhausted", "rule", "seed_legal") if k in raw}
    if status == "ERROR":
        details["error_log"] = log.read_text()[-3000:]
    run = checkpoint("RUN_" + label, status=status, started_utc=started_utc,
                     budget_seconds=budget, seconds=round(seconds, 3),
                     cpu_seconds=round(usage.ru_utime + usage.ru_stime, 3),
                     peak_rss_bytes=usage.ru_maxrss, reaped=True, exit=child.returncode,
                     output=pin(output) if output.exists() else None, **details)
    return run, raw


def prepare():
    prepared, census = {}, {}
    # Use the stock controller to reassemble the exact historical worker
    # packets, writing all derived files into this study's own directory.
    baseline.WORK = WORK
    old = read(STOCK / "FREEZE.json")
    for spec in (*old["verified_solver_files"], *old["old_receipts"], old["adapter"]):
        baseline.checked(spec)
    assert old["seed"] == SEED and old["sat"] == version("python-sat")
    amended = read(baseline.PRIOR / "CONTROLLER_CORRECTION.json")
    baseline.checked(amended["replacement"], ROOT / "scripts/wf1635_panel.py")
    available_fi = ROOT / "generated/fullwidthfive1641/inputs/FI0.json"
    for tag in TAGS:
        info = baseline.inputs(tag, old)
        saved = read(STOCK / f"{tag}_INPUTS.json")
        assert saved["old_inputs"] == info["old_inputs"]
        for label, derived in info["worker_inputs"].items():
            historical = saved["worker_inputs"][label]
            assert same_bytes(derived, historical), label
            if label == "FI0" and available_fi.exists():
                assert pin(available_fi) == historical
        answer = read(baseline.checked(info["old_inputs"]["answer"]))
        widths = [support(row) for row in answer["T"]]
        assert len(widths) == 27 and max(widths) == FULL_WIDTH
        census[tag] = dict(four=widths.count(4), five=widths.count(5),
                           three_or_fewer=sum(n <= 3 for n in widths))
        prepared[tag] = info
    return old, prepared, census


def inputs_for(prepared, tag):
    return prepared[tag]["worker_inputs"]


def solve(label, spec, budget):
    path = baseline.checked(spec)
    run, raw = launch(label, budget, "we1647_worker.py", path)
    replay = None
    status = run["status"]
    if status == "SAT":
        data = read(path)
        key = raw["certificate"]
        assert key["plaintext"] == data["crib"]
        replay = baseline.verify_key(data, key)
        assert replay["exact_bodies"] == 9
        assert replay["exact_letters"] == sum(map(len, data["crib"]))
    if status == "UNSAT":
        assert raw["full_width_unsat"] and raw["caps"] == [FULL_WIDTH] * 27
        assert raw["certificate"] is None
    return checkpoint(label + "_OUTCOME", status=status, input=spec,
                      run=pin(OUT / f"RUN_{label}.json"), replay=replay,
                      seconds=run["seconds"], certificate=run["output"] if replay else None)


def partial(tag, packet_specs):
    prefix = solve(tag + "-960-prefix", packet_specs["crop"], PREFIX_BUDGET)
    outcomes = {}
    for kind in ("plant", "control"):
        label = tag + "-960-" + kind
        spec = packet_specs[kind]
        data = baseline.checked(spec)
        prior = prefix["certificate"]
        assert prefix_packet(read(data)) == read(baseline.checked(packet_specs["crop"]))
        run, raw = launch(label, ENDING_BUDGET, "wf1635_search.py", "ending", 5,
                          data, baseline.checked(prior) if prior else "-", ASSETS, tag[:2].lower())
        # The stock C1 worker stores the selected certificate in its own output.
        sealed = dict(width=5, packet=spec, prefix=prefix, prefix_hint=prior,
                      shared_prefix=kind == "control", ending=run,
                      selection=run["output"] if run["status"] == "C1_PICK" else None)
        assert sealed["selection"] is None or raw.get("certificate") is not None
        outcomes[kind] = dict(seal=checkpoint(label + "_SEAL", status="SEALED", **sealed))
    outcomes["plant"]["grade"] = grade_plant(outcomes["plant"]["seal"], packet_specs["answer"])
    outcomes["control"]["grade"] = grade_control(outcomes["control"]["seal"])
    return checkpoint(tag + "-960_GRADE", status="GRADED", prefix=prefix, **outcomes)


def cleanup():
    # All historical inputs remain at their original paths. The derived worker
    # packets and keys can be reproduced from the compact manifests.
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    sizes = [path.stat().st_size for path in files]
    logs = {str(path.relative_to(WORK)): path.read_text()[-3000:] for path in files
            if path.suffix == ".log" and path.stat().st_size}
    rmtree(WORK)
    runs = [read(path) for path in OUT.glob("RUN_*.json")]
    checkpoint("CLOSEOUT", status="CLEAN", removed_files=len(files), removed_bytes=sum(sizes),
               largest_file_bytes=max(sizes, default=0), retained_scratch_paths=[],
               logs=logs, child_cpu_seconds=round(sum(row["cpu_seconds"] for row in runs), 3),
               children_reaped=len(runs), peak_child_rss_bytes=max(
                   (row["peak_rss_bytes"] for row in runs), default=0),
               final_disk_free_bytes=disk_usage(OUT).free)


def main(resume_parity=False):
    def interrupted(signum, _frame):
        raise SystemExit(128 + signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, interrupted)
    runtime.WORK = WORK
    runtime.configure_worker()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    begin("STAGE1", 120)
    if resume_parity:
        assert read(OUT / "PARITY.json")["status"] == "PASS"
        assert read(OUT / "RUN_parity.json")["status"] == "PASS"
        assert not (OUT / "PREPILOT.json").exists()
        checkpoint("CONTROLLER_CORRECTION", status="RESUMED_BEFORE_PILOT",
                   initial_stop=pin(OUT / "STOP.json"),
                   reason="Verify the frozen 1641 dependency list directly. The added grader import uses the separately amended 1635 controller.")
    else:
        parity_run, parity = launch("parity", 120, "we1647_checks.py")
        if parity_run["status"] != "PASS":
            checkpoint("STAGE1", status="PARITY_STOP", run=parity_run)
            checkpoint("RESULT", status="PARITY_STOP", owner_gate_credit=0, full={}, partial={})
            return
        checkpoint("PARITY", **parity)
    old, prepared, census = prepare()
    checkpoint("STAGE1", status="PASS", inputs=prepared, row_census=census)
    stock_time = read(STOCK / "FI0_RUN.json")["seconds"]
    pilot_budget = 2 * stock_time
    solver_pins = [pin(ROOT / "scripts" / filename) for filename in FILENAMES]
    prepilot = checkpoint("PREPILOT", status="FROZEN", baseline=old, new_files=solver_pins,
                          initial_cap=INITIAL_WIDTH, final_cap=FULL_WIDTH,
                          cadence="One increment for each failed row, cumulative CaDiCaL clauses",
                          seed=old["seed"], pilot_budget_seconds=pilot_budget,
                          min_disk_bytes=6*GIB, pilot_shuffle_budget_seconds=PANEL_BUDGET,
                          limits=dict(conflicts=240, decisions="max(12000, 2*variables)"),
                          full_input_pins={tag: inputs_for(prepared, tag) for tag in TAGS})
    begin("STAGE2", pilot_budget + PANEL_BUDGET)
    full, endings = {}, {}
    tag = "FI0"
    for label, budget in ((tag, pilot_budget), (tag+"-shuffle", PANEL_BUDGET)):
        full[label] = solve(label, inputs_for(prepared, tag)[label], budget)
        if label == tag and full[label]["status"] != "SAT":
            break
    pilot_pass = (full[tag]["status"] == "SAT" and full[tag]["seconds"] <= pilot_budget
                  and full.get(tag+"-shuffle", {}).get("status") == "UNSAT")
    checkpoint("STAGE2", status="PASS" if pilot_pass else "PILOT_STOP", full=full)
    if not pilot_pass:
        checkpoint("RESULT", status="PILOT_STOP", full=full, partial=endings, owner_gate_credit=0)
        return

    begin("STAGE3", 6 * PANEL_BUDGET)
    freeze = checkpoint("FREEZE", status="FROZEN", pilot_settings=pin(OUT / "PREPILOT.json"),
                        panel_order=TAGS[1:], budget_seconds=PANEL_BUDGET,
                        success="At least one extra replayed plant and every completed shuffle UNSAT at full width. A cap remains unresolved.",
                        partial=dict(known_letters=960, prefix=PREFIX_BUDGET,
                                     ending=ENDING_BUDGET, selection="stock C1",
                                     min_seconds_remaining=2400))
    assert all(pin(ROOT / spec["path"]) == spec for spec in prepilot["new_files"])
    for tag in TAGS[1:]:
        for label, spec in inputs_for(prepared, tag).items():
            full[label] = solve(label, spec, PANEL_BUDGET)
    extra = [tag for tag in TAGS[1:] if full[tag]["status"] == "SAT"]
    controls = [full[tag+"-shuffle"]["status"] for tag in TAGS]
    success = bool(extra) and all(status in ("UNSAT", "TIME_CAP") for status in controls)
    checkpoint("STAGE3", status="PASS" if success else "NO_ADVANCE", full=full,
               new_certified=extra, shuffles_rejected=controls.count("UNSAT"),
               shuffles_unresolved=controls.count("TIME_CAP"), freeze=freeze)
    if not success:
        checkpoint("STAGE4", status="SKIPPED", reason="Panel success condition failed")
    elif remaining() < max(2400, len(extra)*(PREFIX_BUDGET+2*ENDING_BUDGET)+RESERVE):
        checkpoint("STAGE4", status="SKIPPED", reason="Remaining awake time cannot fit the 960-letter stage and closeout")
    else:
        begin("STAGE4", len(extra)*(PREFIX_BUDGET+2*ENDING_BUDGET))
        historical = read(baseline.PRIOR / "FREEZE.json")
        asset_paths = {Path(GUARDS), *(ASSETS / f"{kind}_{tag[:2].lower()}.bin"
                                 for tag in extra for kind in ("lm", "S"))}
        relative = {str(path.relative_to(ROOT)) for path in asset_paths}
        specs = {spec["path"]: spec for spec in historical["files"] if spec["path"] in relative}
        assert specs.keys() == relative
        for spec in specs.values():
            baseline.checked(spec)
        for tag in extra:
            endings[tag] = partial(tag, prepared[tag]["old_inputs"])
        checkpoint("STAGE4", status="COMPLETE", partial=endings, asset_pins=specs)
    checkpoint("RESULT", status="PASS" if success else "NO_ADVANCE", full=full,
               partial=endings, owner_gate_credit=0)


if __name__ == "__main__":
    try:
        assert sys.argv[1:] in ([], ["--resume-parity"])
        main(resume_parity=bool(sys.argv[1:]))
    except Exception as exc:
        checkpoint("STOP", status="ERROR", reason=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        # Preserve diagnostic scratch on an implementation error so the
        # controller can be repaired and resumed from named receipts.
        if (OUT / "RESULT.json").exists():
            cleanup()
