"""Build practice roots and run the sealed AGREE360 development comparison."""
from dataclasses import dataclass, replace
from pathlib import Path
import os
import platform
import shutil
import signal
import subprocess
import sys
import time

import bg1535_run as controller
import fd1530_plants as plants
from fd1530_run import lengths
from ag1539_grade import (
    BACKENDS, EAGER, GIB, OUT, PLANTS, SHUFFLE, WORK, agreement, answer, calibrate,
    grade, packet, root, seal, select,
)
from k391_1525_run import check_shuffle
from kn25_1493_fresh import digest
from lb1394_common import LENGTHS, READERS
from sc1409_replay_io import native_input, parse, pin, read, verify, write

START = OUT / "START.json"
FREEZE = Path("results/known25_1493_20261120")
STEP1525 = Path("results/known391_1525_20261120")
STEP1530 = Path("results/findesc29_1530_20261120")
PREFIXES = tuple(lengths(360))
SEEDS = {"EN-A": {"source_seed": 333247375979791120328322, "key_seed": 662969944619565822857855},
         "EN-B": {"source_seed": 931571415792804029104486, "key_seed": 665026898687695604434229},
         SHUFFLE: 258719939930710400397300}
CLOSEOUT = 300
PYTHON = controller.PYTHON
awake = controller.awake
utc = controller.utc
WORKER = Path("scripts/ag1539_worker.py")
EAGER_SCRIPT = Path("scripts/kn25_1493_eager.py")
PLAN_FILES = [OUT / "PLAN.md", Path(__file__).relative_to(Path.cwd()), WORKER, Path("scripts/ag1539_grade.py")]


def checkpoint(name, **data):
    elapsed = awake() - read(START)["awake_clock"]
    entry = dict(utc=utc(), awake_seconds=round(elapsed, 3), remaining_seconds=round(12600 - elapsed, 3),
                 free_bytes=shutil.disk_usage(WORK).free, **data)
    write(OUT / f"{name}.json", entry)
    print(name, entry.get("status"), entry["awake_seconds"], flush=True)
    return entry


def configure():
    controller.WORK = WORK.resolve()
    controller.OUT = OUT.resolve()
    controller.SOLVER = (WORK / "solver").resolve()
    controller.configure()
    for name in ("answers", "certificates", "formulas", "inputs", "sources"):
        (WORK / name).mkdir(exist_ok=True)


def published_plan():
    for path in PLAN_FILES:
        frozen = subprocess.check_output(("git", "show", f"origin/main:{path}"))
        assert frozen == path.read_bytes(), path


def deadline(stage):
    start = read(START)["awake_clock"]
    cap = read(START)[f"stage{stage}_cap_seconds"]
    end = start + cap if stage == 0 else min(awake() + cap, start + 12600 - CLOSEOUT)
    assert end > awake()
    checkpoint(f"STAGE{stage}_START", status="RUNNING", cap_seconds=cap,
               awake_clock_deadline=end, published_plan=pin(PLAN_FILES[0]))
    return end


def copy(spec, destination, source=None):
    original = controller.LANE2 / spec["path"] if source is None else source
    observed = verify(dict(spec, path=str(original)))
    shutil.copy2(original, destination)
    return dict(source=observed, retained=verify(dict(spec, path=str(destination))))


@dataclass(frozen=True)
class Job:
    name: str
    cap: int
    argv: tuple
    engine: str | None = None
    label: str | None = None
    pins: Path | None = None

    def command(self, began):
        stop = began + self.cap
        if self.engine == EAGER:
            output = WORK / "outputs" / f"{self.name}.json"
            if self.pins is None:
                # Exact step 1535 solver arguments, including the 0.8 s snapshot reserve.
                args = (EAGER_SCRIPT, packet(self.label), root(self.label), output, stop - .8, 400, began, EAGER)
            else:
                args = (WORKER, "pinned", self.label, self.name, self.pins, began, stop)
        elif self.engine:
            args = (WORKER, "backend", self.label, self.engine, self.name, began, stop)
        else:
            if self.argv[0] == WORKER:
                return [str(arg) for arg in (PYTHON, "-B", *self.argv)]
            return [str(arg) for arg in self.argv]
        return [str(arg) for arg in (PYTHON, "-B", *args)]


class Child:
    """The step 1535 awake-time process watchdog, polled cooperatively for two slots."""
    def __init__(self, job, end):
        self.job, self.began, self.stamp = job, awake(), utc()
        self.free = shutil.disk_usage(WORK).free
        assert self.free >= 6 * GIB, f"{job.name}: less than 6 GiB free"
        assert self.began + job.cap + 1 < end, f"{job.name}: too little stage time for {job.cap}s"
        self.log = WORK / "tmp" / f"{job.name}.log"
        self.argv = job.command(self.began)
        self.peak = 0
        write(WORK / f"{job.name}.launch.json",
              dict(utc=self.stamp, command=self.argv, free_bytes_before=self.free, budget_seconds=job.cap))
        with self.log.open("x") as stream:
            self.proc = subprocess.Popen(self.argv, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)

    def poll(self):
        self.peak = max(self.peak, controller.resident(self.proc.pid))
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        reason = None
        if self.peak >= 4 * GIB:
            reason = "memory"
        elif not pid and awake() - self.began >= self.job.cap:
            reason = "time"
        if not pid:
            if reason is None:
                return None
            self.proc.kill()
            _, status, usage = os.wait4(self.proc.pid, 0)
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        self.peak = max(self.peak, usage.ru_maxrss)
        if self.peak >= 4 * GIB:
            reason = "memory"
        return dict(command=self.argv, launched_utc=self.stamp, free_bytes_before=self.free,
                    budget_seconds=self.job.cap, awake_seconds=round(awake() - self.began, 6),
                    watchdog=reason, peak_rss_bytes=self.peak, returncode=self.proc.returncode,
                    reaped=True, cpu_seconds=usage.ru_utime + usage.ru_stime, log=pin(self.log))

    def stop(self):
        if self.proc.returncode is None:
            self.proc.kill()
            self.proc.wait()


def run_jobs(jobs, end, *, resume_checks=False):
    done, unfinished = {}, []
    for job in jobs:
        receipt = WORK / f"{job.name}.timing.json"
        saved = read(receipt) if resume_checks and receipt.is_file() else None
        if saved and saved["returncode"] == 0 and saved["watchdog"] is None:
            assert saved["reaped"] and job.engine is None
            verify(saved["log"])
            done[job.name] = saved
        else:
            unfinished.append(job)
    waiting, active = iter(unfinished), []
    pending = next(waiting, None)

    def interrupt(signum, _):
        raise KeyboardInterrupt(f"Controller signal {signum}")

    saved = {sig: signal.signal(sig, interrupt) for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
    try:
        while pending or active:
            while pending and len(active) < 2:
                active.append(Child(pending, end))
                pending = next(waiting, None)
            for child in active[:]:
                row = child.poll()
                if row is not None:
                    active.remove(child)
                    name = child.job.name
                    done[name] = row
                    write(WORK / f"{name}.timing.json", row)
                    print(name, row["returncode"], row["watchdog"], row["awake_seconds"], flush=True)
            if active and (not pending or len(active) == 2):
                time.sleep(.2)
    finally:
        for child in active:
            child.stop()
        for sig, handler in saved.items():
            signal.signal(sig, handler)
    return done


def prepare():
    import kn25_1493_eager as eager
    import numpy
    import pysat
    import pysolvers

    freeze = read(FREEZE / "FREEZE.json")
    assert freeze["versions"] == dict(python=platform.python_version(), pysat=pysat.__version__,
                                      numpy=numpy.__version__)
    assert eager.SEED == 1409 and freeze["settings"]["eager"] == EAGER
    assert freeze["pool_limit_per_engine"] == 400
    frozen = {item["path"]: item for group in ("sources", "deps", "receipts") for item in freeze[group]}
    selector = ("scripts/kn25_1493_grade.py", "scripts/pf1474_select.py", "scripts/pf1474_common.py",
                "scripts/lr1434_score.py", "scripts/lf1458_grade.py", "scripts/rv1454_grade.py")
    needed = {*selector, *(f"scripts/{name}.py" for name in plants.sampler.SOLVER_DEPS)}
    known_exports = read(STEP1525 / "OPENED_ROOTS.json")["solver_export"]
    frozen_scripts = [verify(frozen[path]) for path in sorted(needed)]
    for spec in known_exports:
        path = f"scripts/{Path(spec['path']).name}"
        if path in needed:
            assert spec["sha256"] == frozen[path]["sha256"]
    runtime = [verify(spec) for spec in read(STEP1525 / "FRESH_PLAN.json")["dependencies"]
               if Path(spec["path"]).resolve() in {Path(pysolvers.__file__).resolve(), PYTHON.resolve()}]
    assert any(Path(spec["path"]).resolve() == Path(pysolvers.__file__).resolve() for spec in runtime)
    assets = [copy(spec, WORK / "assets" / Path(spec["path"]).name,
                   controller.LANE2 / "generated/k391_1525/fresh_solver/assets" / Path(spec["path"]).name)
              for spec in read(FREEZE / "CONTROL_INPUTS.json")["assets"]]
    exporter = copy(read(STEP1525 / "OPENED_ROOTS.json")["root_exporter"], WORK / "root_export")
    old_books = read(FREEZE / "FRESH_PLAN.json")["cases"]
    books, sources = {}, {}
    for label, tag in zip(PLANTS[:2], ("fresh_en0", "fresh_en1"), strict=True):
        book = old_books[tag]
        sources[label] = copy(book["body"], WORK / "sources" / Path(book["body"]["path"]).name)
        books[label] = dict(book, body=sources[label]["retained"])

    (packets, answers, offsets, attempts), _ = plants.build(
        books, SEEDS, PREFIXES, SHUFFLE, PLANTS[0], WORK / "answers" / "seeds.json")
    for label, key in answers.items():
        write(answer(label), key)
    for label, blob in packets.items():
        case = controller.case_from(blob, WORK / "assets")
        sizes = [line.index(None) for line in case.crib]
        assert sizes == list(PREFIXES) and tuple(map(len, case.crib)) == LENGTHS
        native_input(case, packet(label), 1200)
        prefix = replace(case, crib=[line[:n] for line, n in zip(case.crib, sizes, strict=True)],
                         ciphertext=[line[:n] for line, n in zip(case.ciphertext, sizes, strict=True)])
        native_input(prefix, WORK / "inputs" / f"{label}.root.txt", 90)
    from k391_1525_run import PREFIXES as previous_prefixes
    import k391_1525_run as previous
    try:
        previous.PREFIXES = PREFIXES
        check_shuffle(packets[PLANTS[0]], packets[SHUFFLE])
    finally:
        previous.PREFIXES = previous_prefixes

    p4 = read(STEP1530 / "R360_ROOTS.json")["cases"]["P4_360"]
    p4_path = WORK / "inputs" / "P4.original.txt"
    archived = {"packet": copy(p4["packet"], p4_path), "root": copy(p4["root"], root("P4")),
                "answer": copy(read(STEP1530 / "STAGE0.json")["answer_files"]["P4"]["answer"], answer("P4"))}
    case = parse(p4_path)
    assert [line.index(None) for line in case.crib] == list(PREFIXES)
    assert (tuple(map(len, case.crib)), tuple(case.readers), case.n, case.a) == (LENGTHS, READERS, 29, 27)
    data = p4_path.read_text()
    for original in (case.lm, case.source_model):
        assert data.count(original) == 1
        data = data.replace(original, str(WORK / "assets" / Path(original).name))
    packet("P4").write_text(data)

    eager_seal = read(STEP1530 / "R360_P4_P4_360_SEAL.json")["engines"]["eager"]
    archived_output = controller.LANE2 / eager_seal["output"]["path"]
    archive_baseline = archived_output.is_file()
    if archive_baseline:
        archived["E+P"] = copy(eager_seal["output"], WORK / "outputs/baseline-P4.json")
        archived["E+P_timing"] = eager_seal["timing"]

    # Prove the new draws differ from the opened English roots even when the source book is shared.
    opened = read(STEP1525 / "OPENED_PACKETS.json")
    prior = {digest(opened["cases"][tag]["ciphertext"]) for tag in ("fresh_en0", "fresh_en1")}
    fresh = {digest(packets[label]["ciphertext"]) for label in PLANTS[:2]}
    assert len(fresh) == 2 and fresh.isdisjoint(prior)
    dependencies = [pin(Path("scripts") / name) for name in ("bg1535_run.py", "sp1534_formula.py",
                    "fd1530_plants.py", "fd1530_run.py", "kn25_1493_fresh.py")]
    from rv1454_grade import GUARDS
    dependencies.append(verify(frozen[str(GUARDS.relative_to(controller.ROOT))]))
    return dict(books=sources, offsets=offsets, prefixes=PREFIXES, seed_digest=digest(SEEDS),
                shuffle_attempts=attempts, fresh_ciphertext_sha256=sorted(fresh), archived_P4=archived,
                archive_baseline=archive_baseline, frozen_scripts=frozen_scripts, dependencies=dependencies,
                runtime=runtime, assets=assets, exporter=exporter)


def stage0():
    end = deadline(0)
    inputs = prepare()
    roots = [Job(f"root-{label}", 90, (WORK / "root_export", WORK / "inputs" / f"{label}.root.txt",
                                      root(label), "root")) for label in (*PLANTS[:2], SHUFFLE)]
    first = run_jobs(roots, end, resume_checks=True)
    assert all(item["returncode"] == 0 and item["watchdog"] is None for item in first.values())
    prefix_files = [(WORK / "inputs" / f"{label}.root.txt").read_bytes() for label in (PLANTS[0], SHUFFLE)]
    assert prefix_files[0] == prefix_files[1]
    domains = [read(root(label))["root_domains"] for label in (PLANTS[0], SHUFFLE)]
    assert domains[0] == domains[1]
    for label in (*PLANTS, SHUFFLE):
        data = read(root(label))
        assert data["status"] == "ROOT_COMPLETE" and data["root_consistent"]

    checks = [Job("check-toy", 240, (WORKER, "toy")),
              Job("check-wrong", 240, (WORKER, "wrong"))]
    checks += [Job(f"check-{label}", 210, (WORKER, "supplied", label)) for label in PLANTS]
    checks += [Job(f"export-{label}", 210, (WORKER, "export", label)) for label in PLANTS]
    second = run_jobs(checks, end, resume_checks=True)
    assert all(item["returncode"] == 0 and item["watchdog"] is None for item in second.values())
    supplied = {label: read(WORK / "outputs" / f"supplied-{label}.json") for label in PLANTS}
    exports = {label: read(WORK / f"{label}.export.json") for label in PLANTS}
    assert all(supplied[label]["counts"] == exports[label]["counts"] for label in PLANTS)
    assert awake() < end
    files = {label: dict(packet=pin(packet(label)), root=pin(root(label)),
                         answer=pin(answer(label)) if label in PLANTS else None) for label in (*PLANTS, SHUFFLE)}
    checkpoint("STAGE0", status="PASS", inputs=inputs, files=files, timing=first | second,
               wrong=read(WORK / "outputs/wrong.json"), toy=read(WORK / "outputs/toy.json"),
               supplied=supplied, shuffle_prefix_input_byte_equal=True, shuffle_root_domains_equal=True, exports=exports)


def predictions(jobs, timings):
    return {job.name: select(job.name, job.label, job.engine, timings[job.name],
                             read(job.pins) if job.pins is not None else ()) for job in jobs}


def stage1():
    end = deadline(1)
    archive = read(OUT / "STAGE0.json")["inputs"]["archived_P4"]
    jobs = [Job(f"baseline-{label}", 1200, (), EAGER, label) for label in PLANTS[:2]]
    if "E+P" not in archive:
        jobs.append(Job("baseline-P4", 1200, (), EAGER, "P4"))
    second_cap = 600 if "E+P" in archive and end - awake() >= 4260 else 300
    for label in PLANTS:
        cap = second_cap if label == "EN-B" else 600
        jobs.extend(Job(f"{label}-{backend}", cap, (), backend, label) for backend in BACKENDS)
    selected = predictions(jobs, run_jobs(jobs, end))
    if "E+P" in archive:
        selected["baseline-P4"] = select("baseline-P4", "P4", EAGER, archive["E+P_timing"])
    seal("STAGE1", selected)
    rows = {label: agreement([result for result in selected.values() if result[0]["label"] == label])
            for label in PLANTS}
    for label, item in rows.items():
        write(WORK / "inputs" / f"{label}.agreement.json", item)
        write(WORK / "inputs" / f"{label}.pins.json", item["pins"])
    checkpoint("AGREEMENT_SEAL", status="SEALED",
               certificates={label: item["certificates"] for label, item in rows.items()},
               agreement={label: pin(WORK / "inputs" / f"{label}.agreement.json") for label in PLANTS},
               pins={label: pin(WORK / "inputs" / f"{label}.pins.json") for label in PLANTS},
               picks=pin(OUT / "STAGE1_SEAL.json"))
    calibration = {label: calibrate(label, rows[label], read(answer(label))) for label in PLANTS}
    stats = {name: grade(result) for name, result in selected.items()}
    power = any(result["gate"] for result in calibration.values())
    assert awake() < end
    checkpoint("STAGE1", status="PASS_POWER" if power else "NO_TRANSFER_POWER",
               power=power, calibration=calibration, runs=stats, EN_B_backend_cap_seconds=second_cap)


def stage2():
    prior = read(OUT / "STAGE1.json")
    if not prior["power"]:
        checkpoint("STAGE2", status="GATED", reason="No root passed the preregistered row calibration.")
        return
    end = deadline(2)
    jobs = []
    for label in PLANTS:
        baseline = prior["runs"][f"baseline-{label}"]
        if baseline["hit"] or prior["calibration"][label]["gate"]:
            jobs.append(Job(f"pinned-{label}", 600 if baseline["hit"] else 1800, (),
                            EAGER, label, WORK / "inputs" / f"{label}.pins.json"))
    jobs.append(Job("pinned-shuffle", 900, (), EAGER, SHUFFLE, WORK / "inputs" / "EN-A.pins.json"))
    jobs.sort(key=lambda job: -job.cap)
    loads = [0, 0]
    for job in jobs:
        slot = loads.index(min(loads))
        loads[slot] += job.cap
    if awake() + max(loads) + 90 >= end:
        jobs = [job for job in jobs if job.label != "P4"]
    selected = predictions(jobs, run_jobs(jobs, end))
    seal("STAGE2", selected)
    stats = {name: grade(result) for name, result in selected.items()}
    included = {job.label for job in jobs}
    hits = [label for label in PLANTS if stats.get(f"pinned-{label}", {}).get("hit")]
    wrong = sum(row["wrong_pick"] for row in prior["runs"].values()) + sum(row["wrong_pick"] for row in stats.values())
    silent = stats["pinned-shuffle"]["shuffle_silent"]
    no_loss = {label: label in hits for label in PLANTS if prior["runs"][f"baseline-{label}"]["hit"]}
    passed = len(hits) >= 2 and not wrong and silent and all(no_loss.values())
    assert awake() < end
    checkpoint("STAGE2", status="CANDIDATE" if passed else "NO_TRANSFER_READING", runs=stats, hits=hits,
               prior_hits_no_loss=no_loss, wrong_picks=wrong, shuffle_silent=silent,
               unrun_roots=sorted(set(PLANTS) - included), candidate=passed)


def cleanup():
    deleted = []
    for folder in ("formulas", "tmp", "outputs"):
        for path in sorted((WORK / folder).iterdir()):
            if path.is_file():
                deleted.append(pin(path))
                path.unlink()
    for suffix in ("*.state.json", "*.export.json", "*.launch.json", "*.timing.json"):
        for path in sorted(WORK.glob(suffix)):
            deleted.append(pin(path))
            path.unlink()
    temporary = WORK / "inputs/P4.original.txt"
    if temporary.exists():
        deleted.append(pin(temporary))
        temporary.unlink()
    retained = [pin(path) for folder in ("inputs", "answers", "certificates")
                for path in sorted((WORK / folder).iterdir()) if path.is_file()]
    checkpoint("CLEANUP", status="DONE", deleted_files=len(deleted),
               deleted_bytes=sum(row["bytes"] for row in deleted), deleted=deleted, retained=retained)


if __name__ == "__main__":
    configure()
    published_plan()
    action = sys.argv[1]
    try:
        {"stage0": stage0, "stage1": stage1, "stage2": stage2, "cleanup": cleanup}[action]()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
