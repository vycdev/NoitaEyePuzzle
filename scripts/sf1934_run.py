"""Run the frozen readers on synthetic Finnish W4 practice puzzles."""

import ctypes
import os
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
from signal import SIGKILL
from subprocess import Popen, run
import sys
from time import process_time, sleep
from unittest.mock import patch

import ff1926_intake as frontier_intake
import ff1926_run as frontier
from ft1578_runtime import ROOT, Child, LIBPROC, awake, environment, free_disk, pin, read, task_info, utc, verify, write
import jm1896_run as joint
import sj1902_grade as grader
import sj1902_run as sealed
from se1731_panel import checked, confirm_pushed

OUT = ROOT / "results/sealff600_1934_20261127"
WORK = ROOT / "generated/sealff600_1934"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
SCRIPT = Path(__file__).resolve()
ARCHIVE = ROOT / "results/jointmenu_1896_20261127"
FF_FREEZE = ROOT / "results/frontierfirst_1926_20261127/ff1926_FREEZE.json"
JM_FREEZE = ARCHIVE / "jm1896_FREEZE.json"
FF_REV = "98d39ee2e8d1ba5fd59b1a692d4be34a63ae72b2"
JM_REV = "fa60e4bae07488418fdb6e05aa9f76c60c42556d"
FF_CPU = 1000
TOTAL_CPU = 1500
PROPOSAL_CPU = 1100
RESERVE = 240
FRONTIER_PROOFS = {"KEYLESS_PREFIX_LADDER", "KEYLESS_AT_FRONTIER"}


def receipt(label):
    return OUT / f"{label}.json"


def remaining():
    start = read(receipt("START"))
    return start["awake_origin"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, status, **fields):
    result = dict(utc=utc(), awake_seconds=round(14400 - remaining(), 3),
                  status=status, **fields)
    write(receipt(label), result)
    print(label, status, result["awake_seconds"], flush=True)
    return result


def begin(label):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Awake limit before {label}")
    checkpoint(f"{label}_START", "RUNNING", free_bytes=free_disk())


def copy_pin(spec, destination):
    own = ROOT / spec["path"]
    source = own if own.is_file() else LANE2 / spec["path"]
    verify(spec, source)
    destination.parent.mkdir(exist_ok=True, parents=True)
    copy2(source, destination)
    return verify(spec, destination)


def assets():
    from pysat import __version__
    from jm1896_toys import checks

    ff, jm = read(FF_FREEZE), read(JM_FREEZE)
    assert confirm_pushed(FF_FREEZE, FF_REV) == FF_REV
    assert confirm_pushed(JM_FREEZE, JM_REV) == JM_REV
    assert jm["arms"] == ["A"] and __version__ == jm["solver"]["pysat_version"]
    assert joint.prior.runner.STARTS == tuple(jm["archived_proposer"])
    code = {spec["path"]: verify(spec) for spec in ff["code"] + jm["code"]}
    binaries = {}
    for spec in ff["binaries"] + list(jm["assets"].values()):
        name = Path(spec["path"]).name
        binaries[name] = copy_pin(spec, WORK / "assets" / name)
    toy = checks()["singleton"]
    assert toy["letters"] == 115 and toy["plaintext_match"]
    detector = WORK / "assets/copy-detector.dylib"
    run(["clang++", "-O3", "-std=c++17", "-dynamiclib", "-o", detector,
         ROOT / "scripts/eg1279_detect.cpp"], cwd=ROOT, check=True, timeout=60)
    return checkpoint("ASSETS", "VERIFIED", code=list(code.values()), assets=binaries,
                      frontier_freeze=pin(FF_FREEZE), arm_freeze=pin(JM_FREEZE),
                      pysat_version=__version__, known_key_toy=toy, detector=pin(detector))


def configure():
    environment(WORK / "tmp")
    for name in ("inputs", "solve", "logs"):
        (WORK / name).mkdir(exist_ok=True)
    joint.WORK, joint.OUT = WORK, OUT
    prior = joint.prior
    prior.WORK, prior.OUT, prior.SCRIPT = WORK, OUT, SCRIPT
    prior.remaining, prior.RESERVE, prior.PROPOSAL = remaining, RESERVE, PROPOSAL_CPU
    prior.configure()
    configure_frontier()


def bounded_proposals(entries, batch):
    """Keep the frozen starts and charge saved work when a controller resumes."""
    runner = joint.prior.runner
    state = WORK / "solve" / f"fl1887_{batch}.json"
    caps_path = WORK / "solve" / f"sf1934_{batch}_proposal_caps.json"
    caps = read(caps_path) or {}
    saved = read(state) or {}
    spent = {case: sum(row["timing"]["cpu_seconds"] for row in saved.get(case, {}).values())
             for case in entries}
    for case, record in caps.items():
        if case in spent:
            spent[case] = record["cpu_seconds"]
    active = {case: entry for case, entry in entries.items() if case not in caps}
    stock_worker, stock_collect = runner.worker, runner.collect_parallel

    def supervised(tag, *args, **kwargs):
        case = tag.rsplit(".start", 1)[0]
        job = stock_worker(tag, *args, **kwargs)
        poll = job.poll

        def capped_poll(stop=False):
            used = task_info(job.child.pid)[1]
            budget_stop = used is not None and spent[case] + used >= PROPOSAL_CPU - 2
            result = poll(stop or budget_stop)
            if result is not None:
                spent[case] += result["cpu_seconds"]
                if budget_stop and result["status"] == "SESSION_LIMIT":
                    result["status"] = "PROPOSAL_CPU_CAP"
            return result

        job.poll = capped_poll
        return job

    def collect(cases, launch, accept):
        def checked_accept(case, job, args, timing):
            status = timing["status"]
            if status == "FINISHED" and spent[case] <= PROPOSAL_CPU:
                return accept(case, job, args, timing)
            if status == "FINISHED" or status == "CPU_CAP":
                status = "PROPOSAL_CPU_CAP"
            if status not in {"PROPOSAL_CPU_CAP", "MEMORY_CAP", "SESSION_LIMIT"}:
                runner.good_worker(timing)
            caps[case] = dict(status=status, cpu_seconds=spent[case], timing=timing)
            write(caps_path, caps)
        return stock_collect([case for case in cases if case not in caps], launch, checked_accept)

    if active:
        # The inherited schedule reads its saved state even when some entries
        # have been capped. It launches only the explicit active tags.
        if saved and any(case not in saved for case in active):
            write(state, saved | {case: {} for case in active if case not in saved})
        with patch.multiple(runner, worker=supervised, collect_parallel=collect):
            runner.proposals(active, tags=tuple(active), state_name=f"fl1887_{batch}")
    saved = read(state) or {}
    menus = {}
    for case in entries:
        rows = saved.get(case, {})
        ordered = [rows[str(index)] for index in runner.STARTS if str(index) in rows]
        status = caps[case]["status"] if case in caps else "COMPLETE"
        if status == "COMPLETE":
            assert len(ordered) == len(runner.STARTS)
        menus[case] = dict(status=status, completed=len(ordered), cpu_seconds=round(spent[case], 6),
                           rejection=caps.get(case), rows=ordered,
                           selection=runner.choose(rows.values()) if rows else None)
    return menus


def make_menus(specs, batch):
    for case, spec in specs.items():
        verify(spec["packet"])
        verify(spec["mask"])
        if not read(receipt(f"ROOT_{case}")):
            entry = joint.prior.prepare(case, spec)
            checkpoint(f"ROOT_{case}", "EXPORTED", entry=entry)
    entries = {case: read(receipt(f"ROOT_{case}"))["entry"] for case in specs
               if not read(receipt(f"MENU_{case}"))}
    if entries:
        menus = bounded_proposals(entries, batch)
        for case, menu in menus.items():
            entry, spec = entries[case], specs[case]
            choice = (joint.domains(case, read(checked(spec["packet"])),
                                    read(checked(spec["mask"]))["mask"], menu) if menu["rows"] else None)
            checkpoint(f"MENU_{case}", menu["status"], choices=choice,
                       proposal_cpu_seconds=menu["cpu_seconds"], starts=menu["completed"],
                       root_cpu_seconds=entry["root_timing"]["cpu_seconds"],
                       selection=menu["selection"],
                       rejection=menu["rejection"],
                       starts_metrics=[{k: row[k] for k in ("index", "hits", "loss")}
                                       for row in menu["rows"]])
    return {case: read(receipt(f"MENU_{case}")) for case in specs}


def tree_cpu(pid):
    """Sample one owned process and its currently active or reaped children."""
    # Darwin rusage_info_v1 starts with two uint64 slots for the UUID.
    stats = (ctypes.c_uint64 * 18)()
    if LIBPROC.proc_pid_rusage(pid, 1, stats) != 0:
        return 0.0
    children = (ctypes.c_int32 * 8)()
    count = LIBPROC.proc_listchildpids(pid, children, ctypes.sizeof(children))
    own_and_reaped = sum(stats[i] for i in (2, 3, 12, 13)) / 1e9
    return own_and_reaped + sum(tree_cpu(child) for child in children[:max(count, 0)] if child)


def run_frontier(packet_path, menu_path, output, case, cap, end):
    """The subprocess uses exactly the frozen ladder, backbone and native handoff."""
    started = process_time()
    configure_frontier()
    result, key = frontier.decode_case(read(packet_path), read(menu_path), case, cap, end)
    children = getrusage(RUSAGE_CHILDREN)
    charged = process_time() - started + children.ru_utime + children.ru_stime
    write(output, dict(result=result, key=key, process_tree_cpu_seconds=charged))


def configure_frontier():
    frontier.WORK = frontier_intake.WORK = WORK
    frontier.ENGINE = WORK / "assets/ff1926_frontier"
    frontier.finish.__defaults__ = (WORK / "assets/cd1917_search", "first")


def frontier_read(case, spec, menu, budget, end):
    log = WORK / "logs" / f"{case}.frontier.log"
    output = WORK / "solve" / f"{case}.frontier.json"
    argv = [sys.executable, "-B", SCRIPT, "frontier", checked(spec["packet"]), checked(menu),
            output, case, str(budget), str(end)]
    used, stop = 0.0, None
    with log.open("x") as stream:
        child = Popen(argv, stdout=stream, stderr=stream, start_new_session=True)
        try:
            while child.poll() is None:
                used = max(used, tree_cpu(child.pid))
                if used >= budget - .4 or awake() >= end:
                    stop = "CPU watchdog" if used >= budget - .4 else "awake watchdog"
                    break
                sleep(.2)
        finally:
            if child.poll() is None:
                os.killpg(child.pid, SIGKILL)
                child.wait()
    saved = read(output)
    if stop and saved is None:
        return dict(status="CAPPED", reason=stop, solver_cpu_seconds=used,
                    timing="Last sampled process-tree CPU", log=pin(log)), None
    assert child.returncode == 0 and saved is not None, log
    result, key = saved["result"], saved["key"]
    result["reported_phase_cpu_seconds"] = result["solver_cpu_seconds"]
    result["solver_cpu_seconds"] = max(result["solver_cpu_seconds"], saved["process_tree_cpu_seconds"])
    if result["solver_cpu_seconds"] > budget or awake() >= end:
        result.update(status="CAPPED", reason="portfolio CPU or awake ceiling")
        key = None
    return result, key


def arm_read(case, spec, menu, budget, end):
    log = WORK / "logs" / f"{case}.A.log"
    output = WORK / "solve" / f"{case}.A.json"
    child = Child("jm1896_solver.py", (checked(spec["packet"]), checked(menu), output,
                                     end, max(0, budget - 1)), log, end - awake())
    try:
        while child.result is None:
            used = task_info(child.proc.pid)[1]
            child.poll("cpu" if used is not None and used >= budget - .5 else None)
            if child.result is None:
                sleep(.2)
    finally:
        if child.result is None:
            child.poll("interrupted")
    timing = child.result
    if timing["watchdog"] or timing["cpu_seconds"] > budget:
        progress = read(output.with_suffix(".progress.json")) or {}
        result = progress | dict(status="CAPPED", reason=timing["watchdog"] or "CPU ceiling")
    else:
        assert timing["returncode"] == 0, timing
        result = read(output)
    key = result.pop("key", None)
    return result | dict(solver_cpu_seconds=timing["cpu_seconds"], timing=timing), key


def certify(packet, truth, key):
    with patch.object(grader.intake, "remaining", remaining):
        return grader.check_a(packet, truth, key)


def intake_replay():
    source = read(ARCHIVE / "jm1896_INTAKE.json")["decks"]["FB"]
    spec = {name: copy_pin(source["frozen"]["600"][name], WORK / "packets" /
                           f"FB-600.{name}.json") for name in ("packet", "mask")}
    menu = make_menus({"FB-600": spec}, "intake")["FB-600"]
    assert menu["status"] == "COMPLETE"
    old = read(ROOT / "results/finladder_1887_20261127/fl1887_RUNG_600_PROPOSALS.json")
    old = old["menus"]["fl1887_FB-600"]
    want = [{k: row[k] for k in ("index", "hits", "loss")} for row in old["rows"]]
    assert menu["starts_metrics"] == want, "FB-600 frozen start metrics differ"
    domain = menu["choices"]["arms"]["A"]["input"]
    end = awake() + remaining() - RESERVE
    packet = read(checked(spec["packet"]))
    results = {}
    truth_spec = copy_pin(source["truth"], WORK / "evaluator/FB-600.opened.json")
    for name, reader, cap in (("ff1926-v1", frontier_read, FF_CPU),
                              ("1896 arm A", arm_read, TOTAL_CPU)):
        result, key = reader("FB-600-intake", spec, domain, cap, end)
        grade = certify(packet, read(checked(truth_spec)), key) if key else None
        results[name] = dict(decision=result, grade=grade)
        checkpoint("ARCHIVE_REPLAY", "READ" if grade and grade["read"] else "MISSED",
                   results=results, packet=spec["packet"], mask=spec["mask"], menu=domain,
                   matched_proposal_starts=len(want))
    return all(r["grade"] and r["grade"]["read"] for r in results.values())


def main():
    stage, *args = sys.argv[1:]
    if stage == "frontier":
        packet, menu, output, case, cap, end = args
        return run_frontier(packet, menu, output, case, float(cap), float(end))
    if stage == "worker":
        import wr1784_rule
        import wr1784_worker
        wr1784_rule.WORK, wr1784_rule.ASSETS = WORK, WORK / "assets"
        wr1784_rule.SOUND_ROOT = wr1784_rule.ASSETS / "sound-root.dylib"
        return wr1784_worker.main(*args)
    if stage == "intake":
        try:
            assets()
            configure()
            passed = intake_replay()
        except Exception as error:
            checkpoint("STAGE0_REPLAY", "FAILED", error=repr(error))
            raise
        checkpoint("STAGE0_REPLAY", "PASS" if passed else "FAILED")
        return
    raise ValueError(stage)


if __name__ == "__main__":
    main()
