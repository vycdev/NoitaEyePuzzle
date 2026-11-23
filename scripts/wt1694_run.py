"""Freeze, run and checkpoint the bounded whole-text practice benchmark."""
import argparse
import json
from pathlib import Path
import os
import signal
import sys
import time

from ft1578_runtime import (Child, GIB, ROOT, awake, environment, free_disk, pin,
                            read, throw_interrupt, utc, verify, write)
# Set the numeric-library thread limits before imports in the controller.
environment(ROOT / "generated/wholetext57_1694/tmp")

from wt1694_inputs import FULL, NULL, OUT, inputs, prepare_null
from wt1694_solver import (BINARY, LEVELS, PIN_COUNT, RANDOM_SEED, SMOOTH_ITERATIONS,
                           SMOOTH_SECONDS, SMOOTH_SEED, SOURCE, WORK, stock)

RUN = WORK / "run"
RECEIPTS = OUT
REPORT_START = None
RESERVE = 240
RANK_CAP = 1800
STAGE2_CAPS = (3600, 1800)
STAGE3_CAP = 3600
STOCK = {"43-en-full": dict(status="CERTIFIED", awake_seconds=17379),
         "43-fi-null": dict(status="UNSAT", awake_seconds=3532),
         "57-fi-full": dict(status="TIME_CAP", awake_seconds=50400),
         "83-fi-full": dict(status="TIME_CAP", awake_seconds=108000),
         "57-en-full": dict(status="RUNNING_AT_HANDOFF", awake_seconds=None)}


def clock():
    start = REPORT_START or read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    return round(elapsed, 3), round(start["hard_awake_seconds"] - elapsed, 3)


def stamp(name, **record):
    elapsed, remaining = clock()
    row = dict(utc=utc(), awake_seconds=elapsed, remaining_seconds=remaining,
               **record)
    write(RECEIPTS / f"{name}.json", row)
    print(name, record.get("status", ""), elapsed, flush=True)
    return row


def begin(number):
    _, remaining = clock()
    if remaining < RESERVE:
        raise TimeoutError(f"Stage {number}: closeout reserve reached")
    stamp(f"STAGE{number}_START", status="RUNNING", free_bytes=free_disk())


def config():
    code = [pin(path) for path in sorted(SOURCE.glob("wt1694_*"))]
    inherited = [pin(SOURCE / name) for name in (
        "rx1254_soft.py", "nh1266_soft.py", "ft1578_runtime.py", "dt1568_paths.py",
        "ds1484_packets.py", "cr1413_prepare.py", "cr1413_common.py", "mb1405_decode.cpp",
        "nj1606_common.py", "cl1466_checks.py")]
    import numpy
    import pysolvers
    import scipy
    return dict(code=code + inherited, native_rank=pin(BINARY),
                native_sat=pin(Path(pysolvers.__file__)), python=sys.version.split()[0],
                numpy=numpy.__version__, scipy=scipy.__version__,
                rows=dict(m=list(LEVELS), k=PIN_COUNT,
                          widening="Only cuts in a failed core widen. Pins in the core are dropped.",
                          max_widenings_before_freedom=4,
                          pin_order="Most frequent supplied letters excluding fixed rows, then letter id."),
                smoother=dict(source="1266 plus 1686 native log-rank menu, floor readers",
                              cap_seconds=SMOOTH_SECONDS, iterations=SMOOTH_ITERATIONS,
                              seeds=list(range(SMOOTH_SEED, SMOOTH_SEED + 3))),
                random=dict(seed=RANDOM_SEED,
                            method="Ordered uniform sample of each complete ranked menu, same name phases"),
                budgets=dict(pilot_seconds=RANK_CAP, stage2_seconds=list(STAGE2_CAPS),
                             stage3_per_unit_seconds=STAGE3_CAP, stage3_min_left_seconds=4500,
                             max_workers=2, worker_threads=1, disk_free_floor_bytes=6 * GIB,
                             child_rss_limit_bytes=5 * GIB, stage_limits_include_shared_smoother=True),
                acceptance="A legal key re-encrypts all nine bodies and decodes all supplied letters. "
                           "Seal before grading reset names, move rows or letters.",
                stage2_success="Finnish certificate within cap and suffix shuffle proved UNSAT. "
                               "A capped shuffle is unresolved.",
                stock=STOCK)


def make_child(label, cap, args):
    _, remaining = clock()
    if cap <= 0 or remaining < cap + RESERVE:
        raise TimeoutError(f"{label}: {remaining:.2f} awake seconds left for a {cap:.2f} s cap")
    return Child("wt1694_worker.py", args, RUN / f"{label}.log", cap)


def run_checked(label, cap, args):
    child = make_child(label, cap, args)
    result = child.wait()
    write(RUN / f"{label}.timing.json", result)
    if result["watchdog"] or result["returncode"]:
        raise RuntimeError(f"{label}: {result}; see {child.log}")
    return result


def stage0():
    begin(0)
    try:
        pinned = inputs()
        compile_time = run_checked("compile-ranking", 120, (
            "compile", "-dynamiclib", SOURCE / "wt1694_rank.cpp", "-o", BINARY))
        toy = RUN / "toy.json"
        toy_time = run_checked("toy", 120, ("toy", toy))
        keyed = {}
        for label in FULL:
            packet, root, answer = [ROOT / pinned["units"][label][field]["path"]
                                    for field in ("packet", "root", "answer")]
            dest = RUN / f"{label}.keyed.json"
            timing = run_checked(f"keyed-{label}", 240, (
                "keyed", "stock" if label.startswith("43") else "compact", packet, root,
                answer, json.dumps(pinned["initial_cnf"][label]), dest))
            keyed[label] = dict(read(dest), timing=timing)
            write(RUN / "keyed-checkpoint.json", keyed)
        null = prepare_null(pinned, run_checked)
        pinned["units"][NULL] = null["unit"]
        freeze = config() | dict(inputs=pinned, regenerate_suffix=dict(seed=null["seed"],
                   cuts=null["cuts"], protected=null["protected"],
                   generated_root_sha256=null["unit"]["root"]["sha256"]),
                   regenerate_commands=[
                       "python -B scripts/wt1694_run.py preflight",
                       "python -B scripts/wt1694_run.py benchmark"],
                   evaluator_paths_only_used_by_preflight_and_after_seal=True)
        stamp("STAGE0", status="PASS", native_compile=compile_time, toy=read(toy),
              toy_timing=toy_time, planted=keyed, suffix=null)
        stamp("FREEZE", status="FROZEN", **freeze)
    except Exception as error:
        stamp("STAGE0", status="FAIL", error=str(error))
        raise


def frozen():
    import subprocess

    freeze_path = OUT / "FREEZE.json"
    record = read(freeze_path)
    committed = subprocess.check_output(["git", "show", f"HEAD:{freeze_path.relative_to(ROOT)}"],
                                        cwd=ROOT)
    assert committed == freeze_path.read_bytes()
    for field, expected in config().items():
        assert record[field] == expected, field
    for spec in record["inputs"]["source_code"]:
        verify(spec)
    for unit in record["inputs"]["units"].values():
        for field in ("packet", "root"):
            verify(unit[field])
    return record


def set_up_unit(freeze, label):
    unit = freeze["inputs"]["units"][label]
    packet, root = [ROOT / unit[field]["path"] for field in ("packet", "root")]
    soft = RUN / f"{label}.soft.npz"
    info = RUN / f"{label}.smoother.json"
    smooth = make_child(f"smooth-{label}", SMOOTH_SECONDS + 12, ("smooth", packet, soft, info))
    return dict(label=label, unit=unit, packet=packet, root=root, soft=soft, info=info,
                smooth=smooth, started=smooth.started, jobs={})


def launch_search(unit, arm, cap):
    remaining = cap - (awake() - unit["started"])
    label = unit["label"]
    variant = "stock" if label.startswith("43") else "compact"
    output = RUN / f"{label}.{arm}.json"

    def args(started):
        return ("search", variant, unit["packet"], unit["root"], unit["soft"], arm,
                started + remaining - .4, output, os.getpid())

    job = make_child(f"{label}-{arm}", remaining, args)
    unit["jobs"][arm] = dict(job=job, output=output)


def require_valid(unit, result):
    key = result["certificate"]
    case = stock.load_case(unit["packet"])
    assert len(stock.replay(case.packet(), key)) == 1027
    assert len(key["plaintext"]) == 9
    if unit["label"] != NULL:
        assert key["plaintext"] == case.crib


def seal(unit, arm):
    entry = unit["jobs"][arm]
    job, output = entry["job"], entry["output"]
    timing = job.result
    raw = read(output) or {}
    seconds = job.started - unit["started"] + timing["awake_seconds"]
    live = raw.pop("certificate", None)
    outcome = ("MEMORY" if timing["watchdog"] == "memory" else
               "TIME_CAP" if timing["watchdog"] == "time" else
               "ERROR" if timing["returncode"] else raw.get("status", "ERROR"))
    if live is not None and outcome == "CERTIFIED":
        try:
            require_valid(unit, dict(certificate=live))
        except (AssertionError, ValueError, IndexError, KeyError):
            outcome = "REPLAY_ERROR"
    rounds = raw.get("rounds", [])
    widened = sorted({x for row in rounds for x in row.get("rows_widened", [])})
    freed = sorted({x for row in rounds for x in row.get("rows_freed", [])})
    pins = sorted({x for row in rounds for x in row.get("pins_dropped", [])})
    # Time the fully replayed candidate at its final worker snapshot.
    accepted_at = raw["snapshot_awake"] - unit["started"] if outcome == "CERTIFIED" else None
    if accepted_at is not None and accepted_at > unit["cap"]:
        outcome, accepted_at = "TIME_CAP", None
    seal_record = dict(outcome=outcome, end_to_end_awake_seconds=seconds,
                       accepted_awake_seconds=accepted_at, timing=timing, snapshot=raw,
                       distinct_rows_widened=widened, distinct_rows_freed=freed,
                       pins_dropped=pins, total_widenings=sum(len(row.get("rows_widened", []))
                                                            for row in rounds),
                       search_seal=pin(output) if output.exists() else None)
    stamp(f"SEAL_{unit['label']}_{arm}", status=outcome, **seal_record)
    return seal_record, live if outcome == "CERTIFIED" else None


def run_units(freeze, plans):
    """At most two owned children, with shared soft tables for pilot arms."""
    assert sum(len(arms) for _, arms, _ in plans) <= 2
    active = []
    try:
        for label, arms, cap in plans:
            unit = set_up_unit(freeze, label)
            active.append(unit | dict(arms=arms, cap=cap, results={}, witnesses={}))
        while not all(unit.get("finished") for unit in active):
            for unit in active:
                if unit.get("finished"):
                    continue
                label, smooth = unit["label"], unit["smooth"]
                if not unit.get("smooth_done"):
                    timing = smooth.poll()
                    if timing is None:
                        continue
                    unit["smooth_done"] = True
                    output = read(unit["info"])
                    unit["timings"] = dict(smoother=timing, summary=output)
                    if timing["watchdog"] or timing["returncode"] or not output:
                        status = "SMOOTHER_" + (timing["watchdog"] or "ERROR").upper()
                        unit.update(finished=True, results={arm: dict(outcome=status)
                                                            for arm in unit["arms"]})
                        continue
                    unit["timings"]["soft"] = pin(unit["soft"])
                    for arm in unit["arms"]:
                        launch_search(unit, arm, unit["cap"])
                for arm, entry in unit["jobs"].items():
                    if arm not in unit["results"] and entry["job"].poll() is not None:
                        result, witness = seal(unit, arm)
                        unit["results"][arm] = result
                        unit["witnesses"][arm] = witness
                unit["finished"] = len(unit["results"]) == len(unit["arms"])
            if not all(unit.get("finished") for unit in active):
                time.sleep(.2)
        return {unit["label"]: grade(unit) for unit in active}
    finally:
        for unit in active:
            if unit["smooth"].result is None:
                unit["smooth"].poll("interrupted")
            for entry in unit["jobs"].values():
                if entry["job"].result is None:
                    entry["job"].poll("interrupted")


def grade(unit):
    label = unit["label"]
    info = dict(arms=unit["results"], smoother=unit["timings"])
    if label == NULL or not unit["jobs"]:
        return info
    spec = unit["unit"]["answer"]
    answer_path = ROOT / verify(spec)["path"]
    answer = read(answer_path)
    for arm, witness in unit["witnesses"].items():
        if witness is None:
            continue
        result = unit["results"][arm]
        exact = lambda a, b: sum(x == y for x, y in zip(a, b, strict=True))
        result["grade"] = dict(letters_correct=sum(exact(a, b) for a, b in zip(
            witness["plaintext"], answer["plaintext"], strict=True)),
            names_correct=exact(witness["q"], answer["q"]), total_names=len(answer["q"]),
            move_rows_correct=exact(witness["T"], answer["T"]), exact_messages=9)
        print(f"{label} {arm}: CERTIFIED all nine practice messages", flush=True)
    rank_output = RUN / f"{label}.truth-ranks.json"
    rank_time = run_checked(f"{label}-truth-ranks", 60, (
        "ranks", unit["packet"], unit["soft"], answer_path, rank_output))
    case = stock.load_case(unit["packet"])
    ranks = read(rank_output)
    used = {x for body in case.crib for x in body[:-1]}
    info.update(true_move_ranks=ranks["ranks"], used_rows=sorted(used),
                menu_counts=ranks["counts"], ranks_timing=rank_time)
    return info


def outcome(units, label, arm="ranked"):
    return units[label]["arms"][arm]["outcome"]


def benchmark():
    freeze = frozen()
    begin(1)
    pilot = run_units(freeze, [(FULL[0], ("ranked", "random"), RANK_CAP)])
    passed = outcome(pilot, FULL[0]) == "CERTIFIED"
    stamp("STAGE1", status="PASS" if passed else "FAIL", units=pilot)
    if not passed:
        stamp("STAGE2", status="SKIPPED", reason="43-card ranked arm did not certify within 1800 s")
        stamp("STAGE3", status="SKIPPED", reason="Stage 1 gate failed")
        return

    begin(2)
    plant = run_units(freeze, [(FULL[1], ("ranked",), STAGE2_CAPS[0])])
    stamp("STAGE2_PLANT", status=outcome(plant, FULL[1]), units=plant)
    null = run_units(freeze, [(NULL, ("ranked",), STAGE2_CAPS[1])])
    result = plant | null
    passed = outcome(result, FULL[1]) == "CERTIFIED" and outcome(result, NULL) == "UNSAT"
    stamp("STAGE2", status="PASS" if passed else "FAIL", units=result)
    if not passed or clock()[1] < 4500:
        reason = "Stage 2 gate failed" if not passed else "Under 75 minutes of awake time remained"
        stamp("STAGE3", status="SKIPPED", reason=reason)
        return

    begin(3)
    units = run_units(freeze, [(label, ("ranked",), STAGE3_CAP) for label in FULL[2:]])
    stamp("STAGE3", status="REPORT_ONLY", units=units)
    commands = []
    for label in FULL[2:]:
        unit = units[label]
        timing = unit["arms"]["ranked"].get("timing", {})
        commands.append(dict(label=label, command=["python", "-B", "scripts/wt1694_run.py",
                              "report-unit", label], awake_seconds=STAGE3_CAP, workers=1,
                              inputs={field: freeze["inputs"]["units"][label][field]
                                      for field in ("packet", "root", "answer")},
                              outcome=outcome(units, label),
                              memory_pilot_bytes=timing.get("peak_rss_bytes")))
    stamp("LONGJOB_PROPOSAL", status="FOR_LANE_3_REVIEW", runs=commands,
          max_child_rss_bytes=5 * GIB, engine=pin(OUT / "FREEZE.json"))


def main():
    global RUN, RECEIPTS, REPORT_START

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "benchmark", "report-unit"))
    parser.add_argument("unit", nargs="?", choices=FULL[2:])
    args = parser.parse_args()
    for directory in ("inputs", "evaluator", "run"):
        (WORK / directory).mkdir(exist_ok=True)
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, throw_interrupt)
    if args.action == "preflight":
        stage0()
    elif args.action == "benchmark":
        benchmark()
    else:
        # A proposal runner starts from an independent copy of the frozen
        # workspace and gets a fresh process log and whole-text run budget.
        freeze = frozen()
        if args.unit is None:
            parser.error("report-unit requires a practice unit")
        REPORT_START = dict(start_awake=awake(), hard_awake_seconds=STAGE3_CAP + RESERVE + 120)
        RUN = RECEIPTS = WORK / f"report-{args.unit}-{os.getpid()}"
        RUN.mkdir()
        free_disk()
        unit = run_units(freeze, [(args.unit, ("ranked",), STAGE3_CAP)])
        stamp(f"REPORT_{args.unit}", status=outcome(unit, args.unit), units=unit)


if __name__ == "__main__":
    main()
