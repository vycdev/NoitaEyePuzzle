"""Freeze, dispatch and checkpoint the width-five practice panel."""

from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
import os
from shutil import disk_usage
import subprocess
import sys
from time import sleep

from cw1656_worker import leaf_order
from fm1577_common import LENGTHS, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin
from wf1641_fullcrop import checked, verify_key

OUT = ROOT / "results/widthfiveresplit29_1661_20261123"
WORK = ROOT / "generated/rs1661"
FREEZE = OUT / "FREEZE.json"
BRIDGE = WORK / "deadline.dylib"
SCRIPTS = ROOT / "scripts"
PRIOR = ROOT / "results/widthfivefinish29_1656_20261123"
SPLIT = ROOT / "results/widthfivecube29_1655_20261123"
BUDGETS = {"exactness": 600, "pilot": 600, "EN0": 2700, "EN1": 3300,
           "FI1": 2700, "FI1-shuffle": 450}
SHARED = WORK / "outputs/FI1.split.json"
PILOT = WORK / "outputs/EN0.pilot.json"
GO = OUT / "STAGE3_START.json"


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(14400 - left, 3),
               remaining_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(f"{name} {row['awake_seconds']:.3f}s {fields.get('status', '')}", flush=True)
    return row


def begin(name, requested=0):
    left = remaining()
    free = disk_usage(WORK).free
    if left < requested + 30:
        raise TimeoutError(f"{name} needs {requested} s, with {left:.2f} s of the run left")
    if free < 6 * (1 << 30):
        raise OSError(f"{name} has less than 6 GiB of free disk")
    return checkpoint(f"{name}_START", status="STARTED", free_disk_bytes=free)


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
    old = read(PRIOR / "FREEZE.json")
    first = read(SPLIT / "FREEZE.json")
    first_inputs = read(SPLIT / "INPUTS.json")
    assert first["inputs"] == old["inputs"] == first_inputs["inputs"]
    assert version("python-sat") == first["sat"] == old["split_settings"]["sat"]
    for spec in first["code"] + first_inputs["old_solver_files"]:
        checked(spec)
    for tag, spec in old["inputs"].items():
        packet = ROOT / f"generated/supportladder1653/inputs/{tag}.json"
        data = read(checked(spec, packet))
        assert data["n"] == 29 and data["a"] == 27
        assert data["sites"] == [letter * 29 // 27 for letter in range(27)]
        assert not data["names"] and not data["moves"] and list(map(len, data["crib"])) == list(LENGTHS)

    parents, inherited = {}, [PRIOR / "FREEZE.json", SPLIT / "FREEZE.json", SPLIT / "INPUTS.json"]
    for tag, stage, count in (("EN0", "STAGE2", 7), ("EN1", "STAGE3", 16)):
        base = old["continuations"][tag]
        earlier = SPLIT / f"RUN_{tag}.json"
        evidence = read(earlier)["detail"]
        assert evidence["split"] == base["plan"] and evidence["open_leaves"] == base["leaves"]
        earlier_exclusions = (evidence["propagation_prefixes"] + evidence["row_rejected_leaves"] +
                              [row["prefix"] for row in evidence["sat_refutations"]])
        assert earlier_exclusions == base["excluded"]
        path = PRIOR / f"{stage}.json"
        later = read(path)
        detail = later["detail"]
        assert later["status"] == "ARM_CAP" and detail["found_leaf"] is None
        assert detail["order"] == base["frozen_order"] and detail["split"] == base["plan"]
        open_bits = set(map(tuple, detail["open_leaves"]))
        order = [b for b in detail["order"] if tuple(b) in open_bits]
        assert len(order) == len(open_bits) == count
        assert order == [list(bits) for bits in leaf_order(base["plan"], order)]
        finish_exclusions = [row["prefix"] for row in detail["proofs"]]
        parents[tag] = dict(plan=base["plan"], leaves=order, frozen_order=order,
                            excluded=earlier_exclusions + finish_exclusions,
                            prior_exclusion_counts={"1655": len(earlier_exclusions),
                                                    "1656": len(finish_exclusions)})
        control = read(checked(old["prior_shuffles"][tag]["receipt"]))
        assert control["status"] == "UNSAT" and control["open_leaves"] == 0
        inherited.extend([earlier, path, checked(old["prior_shuffles"][tag]["receipt"])])
    sources = [SCRIPTS / path for path in ("rs1661_run.py", "rs1661_worker.py", "rs1661_checks.py",
                                           "cw1656_deadline.cpp", "cw1656_worker.py",
                                           "cw1656_checks.py")]
    subprocess.run(["clang++", "-std=c++17", "-O2", "-dynamiclib", str(sources[3]), "-o",
                    str(BRIDGE)], check=True, timeout=60, env=environment())
    checkpoint(
        "FREEZE", status="FROZEN", step=1661, width=5, cards=29, known_letters=1027,
        code=list(map(pin, sources)), native_bridge=pin(BRIDGE), inputs=old["inputs"],
        inherited=list(map(pin, inherited)), prior_shuffles=old["prior_shuffles"],
        budgets=BUDGETS, split_settings=old["split_settings"], continuations=parents,
        recursive=dict(depth=3, flags=6, per_letter=3, allowances=[8, 12, 16]),
        pilot_baseline=.265, workers=2,
        parent_rule="Subsequence of 1656 frozen order after removing its proven exclusions. "
                    "Restore every recorded 1655 and 1656 exclusion as its negated-prefix clause.",
        stall_rule="After the cumulative native allowance at each depth, re-split at the next "
                   "visit. Reuse learning. Continue at depth three or when there are no fresh "
                   "indicators until the arm deadline.",
        flag_rule="Among the same top three letters, rank fresh sites by the product of one plus "
                  "new implications on each side under the entire parent path. Require both sides "
                  "consistent in propagation. Break ties by frequency, letter ID and site ID.",
        child_order="Rank all children by the product of one plus the chosen-side trail gains "
                    "for their flags. Break ties by ascending binary suffix. Propagate and drop "
                    "empty prefixes. Append live children in this order to the round-robin queue.",
        proof_rule="A failed-assumption core refutes any live path containing that core. "
                   "A split node closes only once all descendants are refuted.",
        pilot_rule="EN0 uses the first 600 s of its inclusive arm cap. Continue the same solver "
                   "only on a verified witness or a strictly better combined per-minute rate "
                   "than 0.265. Count refuted and rolled-up parent/child nodes once each. "
                   "Report the parent-only rate separately.",
        fi_rule="Require both English roots to read. Build FI1 root flags and use row and "
                "propagation filters under the 1655 rule. The FI1 shuffle inherits only root "
                "flags and ordering scores. Its own search must fully exhaust.",
        grading="Independent exact replay of all nine bodies and 1027 supplied letters. "
                "Seal worker output before reading planted answers. Known-text practice only.",
        source_revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
    checkpoint("STAGE0", status="PASS", freeze=pin(FREEZE), parent_counts={k: len(v["leaves"])
                                                                         for k, v in parents.items()})


@dataclass
class Job:
    tag: str
    child: subprocess.Popen
    started: float
    deadline: float
    output: Path
    log: Path


def launch(tag, freeze):
    output = WORK / "outputs" / f"{tag}.json"
    log = WORK / "outputs" / f"{tag}.log"
    assert not output.exists()
    start = awake()
    stop = start + freeze["budgets"][tag]
    base = [str(PYTHON), "-B"]
    if tag == "exactness":
        command = [SCRIPTS / "rs1661_checks.py", output, stop, FREEZE, BRIDGE]
    else:
        packet = ROOT / freeze["inputs"][tag]["path"]
        command = [SCRIPTS / "rs1661_worker.py", output, start, stop, packet, FREEZE, BRIDGE, tag,
                   PILOT if tag == "EN0" else "-", GO if tag == "EN0" else "-",
                   SHARED if tag.startswith("FI1") else "-"]
    with log.open("x") as stream:
        child = subprocess.Popen(base + list(map(str, command)), env=environment(),
                                 stdout=stream, stderr=subprocess.STDOUT)
    return Job(tag, child, start, stop, output, log)


def reap(job, freeze, force=False):
    pid, state, usage = os.wait4(job.child.pid, os.WNOHANG)
    killed = not pid and (force or awake() >= job.deadline)
    if killed:
        job.child.kill()
        pid, state, usage = os.wait4(job.child.pid, 0)
    if not pid:
        return None
    elapsed = awake() - job.started
    job.child.returncode = os.waitstatus_to_exitcode(state)
    raw = read(job.output) if job.output.exists() else {}
    status = "ARM_CAP" if killed else "ERROR" if job.child.returncode else raw.get("status", "ERROR")
    certificate = raw.pop("certificate", None)
    grade = None
    if status == "SAT":
        grade = verify_key(read(ROOT / freeze["inputs"][job.tag]["path"]), certificate)
        assert grade["exact_bodies"] == 9 and grade["exact_letters"] == 1027
    return dict(status=status, root=job.tag, elapsed_seconds=elapsed,
                budget_seconds=freeze["budgets"][job.tag], worker_cpu_seconds=usage.ru_utime+usage.ru_stime,
                peak_rss_bytes=usage.ru_maxrss, reaped=True, watchdog_killed=killed,
                independent_replay=grade, output_pin=pin(job.output) if job.output.exists() else None,
                error_tail=job.log.read_text()[-4000:] if status == "ERROR" else None, detail=raw)


def collect(jobs, settings):
    results = {}
    try:
        while jobs:
            for tag, job in list(jobs.items()):
                row = reap(job, settings)
                if row is None:
                    continue
                del jobs[tag]
                results[tag] = checkpoint(f"ARM_{tag}", **row)
                if tag != "exactness" and row["status"] == "UNSAT" and not tag.endswith("-shuffle"):
                    checkpoint("STOP", status="EXACTNESS_FAILURE", root=tag,
                               reason="The known-planted root exhausted without a verified key.")
                    return results
                if row["status"] == "ERROR":
                    return results
            if jobs:
                sleep(.2)
    finally:
        for job in jobs.values():
            if job.child.returncode is None:
                row = reap(job, settings, force=True)
                checkpoint(f"ARM_{job.tag}", **(row | {"status": "INTERRUPTED"}))
    return results


def run():
    settings = read(FREEZE)
    for spec in settings["code"] + settings["inherited"] + [settings["native_bridge"]]:
        checked(spec)
    for tag, spec in settings["inputs"].items():
        checked(spec, ROOT / f"generated/supportladder1653/inputs/{tag}.json")
    committed = subprocess.check_output(["git", "show", f"HEAD:{FREEZE.relative_to(ROOT)}"])
    assert committed == FREEZE.read_bytes(), "Commit the frozen settings before any solve"

    begin("STAGE1", BUDGETS["exactness"])
    exact = collect({"exactness": launch("exactness", settings)}, settings)["exactness"]
    checkpoint("STAGE1", status=exact["status"], cases=exact["detail"].get("cases"), arm=exact["output_pin"])
    if exact["status"] != "PASS":
        checkpoint("STOP", status="STAGE1_STOP", reason=exact["status"])
        return

    begin("STAGE2", BUDGETS["pilot"])
    en0 = launch("EN0", settings)
    live = {"EN0": en0}
    english = {}
    try:
        while not PILOT.exists():
            row = reap(en0, settings)
            if row:
                live.pop("EN0")
                checkpoint("ARM_EN0", **row)
                checkpoint("STAGE2", status="ERROR", reason="EN0 stopped without a pilot checkpoint")
                return
            sleep(.2)
        pilot = read(PILOT)
        checkpoint("STAGE2", status="PASS" if pilot["pilot_passed"] else "STOP", **pilot["pilot_rates"],
                   pilot_outcome=pilot["status"], elapsed_seconds=pilot["elapsed_seconds"],
                   cpu_seconds=pilot["cpu_seconds"], by_depth=pilot["tree"]["depths"], snapshot=pin(PILOT))
        if not pilot["pilot_passed"]:
            collect(live, settings)
            if pilot["status"] == "UNSAT":
                return
            checkpoint("STOP", status="PILOT_RATE_STOP", baseline=settings["pilot_baseline"])
            return
        begin("STAGE3", max(BUDGETS["EN1"], BUDGETS["EN0"] - BUDGETS["pilot"]))
        live["EN1"] = launch("EN1", settings)
        english = collect(live, settings)
    finally:
        for job in live.values():
            if job.child.returncode is None:
                reap(job, settings, force=True)
    checkpoint("STAGE3", status="COMPLETE", english={tag: row["status"] for tag, row in english.items()})
    if len(english) != 2 or any(row["status"] != "SAT" for row in english.values()):
        begin("STAGE4")
        checkpoint("STAGE4", status="SKIPPED", reason="Both English roots must replay exactly.")
        return

    begin("STAGE4", BUDGETS["FI1"] + BUDGETS["FI1-shuffle"])
    fi = collect({"FI1": launch("FI1", settings)}, settings)["FI1"]
    shuffle = "SKIPPED"
    if fi["status"] not in {"UNSAT", "ERROR"} and SHARED.is_file():
        begin("STAGE4_SHUFFLE", BUDGETS["FI1-shuffle"])
        null = collect({"FI1-shuffle": launch("FI1-shuffle", settings)}, settings)["FI1-shuffle"]
        shuffle = null["status"]
        checkpoint("STAGE4_SHUFFLE", status=shuffle, silent_exhaustion=shuffle == "UNSAT")
    checkpoint("STAGE4", status="COMPLETE", FI1=fi["status"], shuffle=shuffle)


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()
