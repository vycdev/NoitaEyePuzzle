"""Run the two-worker TIELADDER practice comparison with an awake-time budget."""
from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from functools import cache
from pathlib import Path
from unittest.mock import patch
import ctypes
import os
import shutil
import signal
import subprocess
import sys
import time

WORK = Path("generated/tl1559")
OUT = Path("results/tieladder_1559_20261121")
WORKER = Path("scripts/tl1559_worker.py")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
LANE3 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane3")
OLD = Path("results/tietrim360_1554_20261121")
CORE = Path("results/tiecore360_1549_20261121")
PLANTS = ("en0", "en1", "fi1", "fi0")
RUNGS = (360, 330, 300)
CAP, HARD, PREFLIGHT, RESERVE = 1200, 12600, 1800, 240
GIB = 1 << 30
S0 = "STAGE0"
PILOT = "STAGE1"


def environment():
    for name in ("tmp", "cache", "inputs", "answers", "ties", "assets", "archive", "outputs", "certificates"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    ignore = WORK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n")
    for variable in ("TMPDIR", "TMP", "TEMP"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    for variable in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[variable] = str((WORK / "cache").resolve())
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
                     "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
        os.environ[variable] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


environment()

import ag1539_grade as grading
from cn1420_run import resident
from cs1464_engine import prefix_packet
from fd1530_run import lengths
from nm1399_run import physical
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write
from tl1559_worker import groups_from, local_case
from ct1544_worker import matches

# Some frozen modules set their original experiment's cache paths on import.
environment()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


@cache
def start():
    return read(OUT / "START.json")["awake_clock"]


def remaining(end=None):
    return (start() + HARD if end is None else end) - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake()-start(), 3),
               remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


@dataclass(frozen=True)
class Job:
    name: str
    cap: int
    command: tuple
    timed_solver: bool = False


def worker(name, cap, *args, timed_solver=False):
    return Job(name, cap, (PYTHON, "-B", WORKER, *args), timed_solver)


class Child:
    def __init__(self, job, end):
        self.job = job
        free = shutil.disk_usage(WORK).free
        self.start = awake()
        if free < 6 * GIB or remaining(end) < job.cap + 1:
            raise RuntimeError(f"{job.name}: {free} free bytes and {remaining(end):.2f}s available")
        args = list(map(str, job.command))
        if job.timed_solver:
            args[-3:-1] = [str(self.start + job.cap - .8), str(self.start)]
        self.log = WORK / "outputs" / f"{job.name}.log"
        self.row = dict(command=args, launched_utc=utc(), awake_clock=self.start,
                        budget_seconds=job.cap, free_bytes_before=free)
        self.peak = 0
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)

    def poll(self):
        self.peak = max(self.peak, resident(self.proc.pid))
        waited, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        elapsed = awake() - self.start
        watchdog = None
        if not waited and (self.peak >= 4 * GIB or elapsed >= self.job.cap):
            watchdog = "memory" if self.peak >= 4 * GIB else "time"
            self.proc.kill()
            waited, status, usage = os.wait4(self.proc.pid, 0)
        if not waited:
            return None
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        peak = max(self.peak, usage.ru_maxrss)
        row = dict(self.row, awake_seconds=round(awake()-self.start, 6),
                   wall_seconds=round((datetime.now(timezone.utc) -
                                       datetime.fromisoformat(self.row["launched_utc"])).total_seconds(), 6),
                   watchdog="memory" if peak >= 4 * GIB else watchdog, peak_rss_bytes=peak,
                   returncode=self.proc.returncode, reaped=True,
                   cpu_seconds=usage.ru_utime + usage.ru_stime, log=pin(self.log))
        write(WORK / "outputs" / f"{self.job.name}.timing.json", row)
        return row

    def close(self):
        if self.proc.returncode is None:
            self.proc.kill()
            self.proc.wait()


def batch(jobs, end):
    assert 1 <= len(jobs) <= 2
    children, rows = {}, {}
    try:
        for job in jobs:
            children[job.name] = Child(job, end)
        while children:
            for label, child in list(children.items()):
                row = child.poll()
                if row is not None:
                    rows[label] = row
                    del children[label]
            if children:
                time.sleep(.20)
    finally:
        for child in children.values():
            child.close()
    return rows


def compare_pin(expected, path):
    return verify(dict(expected, path=str(path)))


def capture(source, dest, spec):
    # Read and hash only the local copy of each allowlisted predecessor artifact.
    shutil.copyfile(source, dest)
    return compare_pin(spec, dest)


def copy_inputs():
    cohort = read(OLD / "COHORT.json")
    stage2 = read(OLD / "STAGE2.json")
    stage3 = read(OLD / "STAGE3.json")
    core = read(CORE / "PINS.json")
    history = [*core["dependencies"], *(asset["local"] for asset in core["assets"]),
               *read(OLD / "PINS.json")["verified"]]
    historical = {}
    for record in history:
        name = record["path"]
        if (name.startswith("scripts/") or name.startswith("generated/tc1549/assets/")
                or name in (str(PYTHON), "results/guard38_1404_20261118/GUARD_THRESHOLDS.json")
                or name.startswith(str(PYTHON.parent.parent / "lib"))):
            assert name not in historical or record == historical[name], name
            historical[name] = record
    pins, assets = {}, {}
    for name, spec in historical.items():
        if name.startswith("generated/tc1549/assets/"):
            dest = WORK / "assets" / Path(name).name
            assets[dest.name] = capture(LANE3 / name, dest, spec)
        elif Path(name).is_file():
            pins[name] = verify(spec)
        else:
            raise FileNotFoundError(name)
    assert len(assets) == 4
    assert all(name in pins for name in ("scripts/tc1549_run.py", "scripts/tc1549_worker.py",
                                        "scripts/ct1544_worker.py", "scripts/ag1539_grade.py",
                                        "scripts/kn25_1493_eager.py", "scripts/pf1474_select.py"))
    exporter = WORK / "archive/root_export"
    exporter_pin = capture(Path(cohort["exporter"]["path"]), exporter, cohort["exporter"])
    exporter.chmod(0o700)
    copies, tie_pins = {}, {}
    for label in (*PLANTS, "en0-shuffle"):
        tag = label.removesuffix("-shuffle")
        spec = cohort["plants"][tag]
        source = stage2["shuffles" if label.endswith("-shuffle") else "plants"][tag]
        lookup = {"packet": spec["null_packet" if label.endswith("-shuffle") else "packet"],
                  "blind": source["raw"], "tie": source["trimmed_tie_file"]}
        dest = {"packet": WORK / "archive" / f"{label}.txt",
                "blind": WORK / "archive" / f"{label}.blind.json",
                "tie": WORK / "ties" / f"{label}.json"}
        if label in PLANTS:
            lookup.update(answer=spec["answer"], root=spec["root"], prefix=spec["prefix"],
                          snapshot=stage3["runs"][label]["solver_snapshot"])
            dest.update(answer=WORK / "answers" / f"{label}.json",
                        root=WORK / "inputs" / f"{label}-360.root.json",
                        prefix=WORK / "archive" / f"{label}.prefix.txt",
                        snapshot=WORK / "archive" / f"{label}.json")
        copies[label] = {field: capture(LANE3 / record["path"], dest[field], record)
                         for field, record in lookup.items()}
        if label in PLANTS:
            dest["answer"].chmod(0o600)
        tie_pins[label] = copies[label]["tie"]
        case = local_case(dest["packet"])
        tie = read(dest["tie"])
        blind = read(dest["blind"])
        assert tie["trim_k"] == 4 and tie["ciphertext_sha256"] == text_hash(case.ciphertext)
        assert tie["enumeration"] == blind["status"]["enumeration"]
    write(OUT / "PINS.json", dict(seed=1409, frozen=pins, assets=assets, packet_copies=copies,
                                 exporter=exporter_pin, ties=tie_pins))
    return cohort, stage2


def tied_letters(case, groups):
    implied = [0] * len(case.crib)
    conflicting = 0
    for group in groups:
        supplied = {case.crib[b][t] for b, t in group if case.crib[b][t] is not None}
        conflicting += len(supplied) > 1
        if len(supplied) == 1:
            for b, t in group:
                implied[b] += case.crib[b][t] is None
    return dict(total=sum(implied), per_message=implied, conflicting_classes=conflicting)


def gen_packets(cohort, old):
    rung_sizes = {rung: lengths(rung) for rung in RUNGS}
    assert rung_sizes[360] == cohort["prefixes"]
    receipts, roots = {}, []
    for label in (*PLANTS, "en0-shuffle"):
        archived = local_case(WORK / "archive" / f"{label}.txt")
        assert [row.index(None) for row in archived.crib] == rung_sizes[360]
        tie = WORK / "ties" / f"{label}.json"
        groups = groups_from(tie)
        for rung, sizes in rung_sizes.items():
            crib = [row[:k] + [None]*(len(row)-k) for row, k in zip(archived.crib, sizes, strict=True)]
            assert all(None not in row[:k] for row, k in zip(archived.crib, sizes, strict=True))
            case = replace(archived, crib=crib)
            cell = f"{label}-{rung}"
            packet, prefix, root = (WORK / "inputs" / f"{cell}{ext}"
                                     for ext in (".txt", ".prefix.txt", ".root.json"))
            native_input(case, packet, CAP)
            prefix_packet(case, prefix, 90)
            assert local_case(packet) == case
            implied = tied_letters(case, groups)
            if rung == 360:
                source = old["shuffles" if label.endswith("-shuffle") else "plants"][label.removesuffix("-shuffle")]
                assert implied["total"] == source["implied"]
                if label in PLANTS:
                    old_prefix = WORK / "archive" / f"{label}.prefix.txt"
                    assert local_case(old_prefix) == local_case(prefix)
            if label.endswith("-shuffle"):
                matched = WORK / "inputs" / f"en0-{rung}"
                original = local_case(matched.with_suffix(".txt"))
                assert all(Counter(a) == Counter(b) and a != b
                           for a, b in zip(original.ciphertext, case.ciphertext, strict=True))
                assert all(a != b for body in case.ciphertext for a, b in zip(body, body[1:]))
                assert prefix.read_bytes() == matched.with_suffix(".prefix.txt").read_bytes()
                root = matched.with_suffix(".root.json")
            elif rung != 360:
                roots.append(Job(cell + "-root", 95, (WORK / "archive/root_export", prefix, root, "root")))
            receipts[cell] = dict(packet=pin(packet), prefix=pin(prefix), root_path=str(root),
                                  tie=pin(tie), supplied=sizes, implied=implied)
    return receipts, roots


def stage0():
    end = start() + PREFLIGHT
    checkpoint("STAGE0_START", status="RUNNING", stage_deadline_remaining_seconds=remaining(end))
    try:
        if not (OUT / "INPUTS.json").exists():
            cohort, historical = copy_inputs()
            packets, roots = gen_packets(cohort, historical)
            root_times = {}
            for i in range(0, len(roots), 2):
                timings = batch(roots[i:i+2], end)
                root_times.update(timings)
                assert all(t["returncode"] == 0 and t["watchdog"] is None for t in timings.values()), timings
            for receipt in packets.values():
                root = read(receipt["root_path"])
                assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
                receipt["root"] = pin(Path(receipt.pop("root_path")))
            write(OUT / "INPUTS.json", dict(packets=packets, root_timings=root_times))
        jobs = []
        for rung in RUNGS:
            for label in PLANTS:
                for arm in ("tied", "untied"):
                    name = f"{label}-{rung}-{arm}-check"
                    jobs.append(worker(name, 150, "check", label, rung, arm,
                                       WORK / "outputs" / f"{name}.json"))
        checks = {}
        outstanding = []
        for job in jobs:
            past = WORK / "outputs" / f"{job.name}.timing.json"
            if past.exists():
                timing = read(past)
                if timing["returncode"] == 0 and timing["watchdog"] is None:
                    checks[job.name] = dict(read(WORK / "outputs" / f"{job.name}.json"), timing=timing)
                    continue
                assert timing["watchdog"] == "time" and timing["budget_seconds"] < job.cap, timing
                write(OUT / f"{job.name.upper()}_INITIAL_CAP.json", timing)
            outstanding.append(job)
        for i in range(0, len(outstanding), 2):
            timings = batch(outstanding[i:i+2], end)
            for name, timing in timings.items():
                if timing["returncode"] != 0 or timing["watchdog"] is not None:
                    log = Path(timing["log"]["path"]).read_text()
                    raise RuntimeError(f"{name}: {timing}\n{log}")
                checks[name] = dict(read(WORK / "outputs" / f"{name}.json"), timing=timing)
            write(WORK / "outputs/preflight-progress.json", checks)
        checkpoint(S0, status="PASS", checks=checks, known_key_roundtrip_messages=9)
    except Exception as exc:
        checkpoint(S0, status="FAILED", reason=str(exc))
        raise


def packet(cell):
    return Path(read(OUT / "INPUTS.json")["packets"][cell]["packet"]["path"])


def search_job(label, rung, arm):
    cell, name = f"{label}-{rung}", f"{label}-{rung}-{arm}"
    spec = read(OUT / "INPUTS.json")["packets"][cell]
    paths = [verify(spec[k])["path"] for k in ("packet", "root")]
    tie = verify(spec["tie"])["path"] if arm == "tied" else "-"
    return worker(name, CAP, "solve", *paths, WORK / "outputs" / f"{name}.json",
                  0, 0, tie, timed_solver=True)


def grade_job(job, timing):
    label, rung, arm = job.name.rsplit("-", 2)
    cell = f"{label}-{rung}"
    packet_path = packet(cell)
    groups = groups_from(WORK / "ties" / f"{label}.json") if arm == "tied" else []
    raw_path = WORK / "outputs" / f"{job.name}.json"
    snapshot = read(raw_path) if raw_path.exists() else {}
    grading.WORK, grading.OUT, grading.SHUFFLE = WORK, OUT, "en0-shuffle"
    with (patch.object(grading, "load_case", local_case),
          patch.object(grading, "packet", lambda _: packet_path),
          patch.object(grading, "answer", lambda name: WORK / "answers" / f"{name}.json")):
        selected = grading.select(job.name, label, grading.EAGER, timing)
        stats, pool, chosen = selected
        assert all(matches(row["witness"]["plaintext"], groups) for row in pool)
        write(OUT / f"{job.name.upper()}_SEAL.json", stats)
        result = grading.grade(selected)
        if chosen is not None:
            case = local_case(packet_path)
            key = chosen["witness"]
            physical(case.packet(), key, key["plaintext"], case.names, case.moves)
            result["exact_messages"] = 9
            if label != grading.SHUFFLE:
                truth = read(WORK / "answers" / f"{label}.json")
                physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
                differences = [i for i, (a, b) in enumerate(zip(
                    (x for row in truth["plaintext"] for x in row), chosen["flat"], strict=True)) if a != b]
                assert result["C1_correct"] == 1027-len(differences)
                result.update(residual_positions=differences, certified_equivalent=True)
        if label == grading.SHUFFLE:
            result["shuffle_silent"] = bool(snapshot and result["shuffle_silent"])
    result.update(rung=int(rung), arm=arm, solver_conflicts=snapshot.get("sat", {}).get("conflicts"),
                  initial_cnf=snapshot.get("initial_cnf"), root_fixed=snapshot.get("root_fixed"),
                  tie_clauses=snapshot.get("initial_families", {}).get("copy_ties", {}).get("clauses", 0))
    return checkpoint(job.name.upper(), **result)


def run_pair(*cells):
    jobs = [search_job(*cell) for cell in cells]
    timings = batch(jobs, start() + HARD - RESERVE)
    return {job.name: grade_job(job, timings[job.name]) for job in jobs}


def counted_read(row):
    return row["hit"] and row["label"] in ("en0", "fi1", "fi0")


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    runs = run_pair(("en0", 360, "tied"), ("en0", 330, "tied"))
    outcome = "PASS" if runs["en0-360-tied"]["hit"] else "STOP"
    checkpoint(PILOT, status=outcome, runs=runs)


def available(batches=1):
    return remaining() >= batches * (CAP+20) + RESERVE and shutil.disk_usage(WORK).free >= 6*GIB


def ladder():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    plan = OUT / "PLAN.md"
    assert subprocess.check_output(["git", "show", f"origin/main:{plan}"]) == plan.read_bytes()
    runs = dict(read(OUT / f"{PILOT}.json")["runs"])
    skipped = {}
    checkpoint("STAGE2_START", status="RUNNING", plan=pin(plan))
    for label in ("fi1", "fi0"):
        if available():
            runs.update(run_pair((label, 330, "tied"), (label, 330, "untied")))
        else:
            skipped[f"{label}-330 pair"] = "Time or disk floor before launch"
    tied330 = sum(counted_read(row) for row in runs.values()
                  if row["rung"] == 330 and row["arm"] == "tied")
    checkpoint("STAGE4_EN1_CHECK", status="ASSESSED_BEFORE_FINAL_330_PAIR", tied330=tied330)
    en1 = available(5 if tied330 >= 2 else 2)
    if available():
        cells = [("en0", 330, "untied")]
        if en1:
            cells.append(("en1", 330, "tied"))
        runs.update(run_pair(*cells))
    if not en1:
        skipped["en1-330-tied"] = "Dropped first to reserve three possible 300 batches and the shuffle"
    if "en0-330-untied" not in runs:
        skipped["en0-330-untied"] = "Time or disk floor before launch"
    checkpoint("STAGE2", status="COMPLETE" if len([n for n in runs if "-330-" in n]) == 7 else "PARTIAL",
               tied_reads=tied330, run_names=sorted(runs), skipped=skipped)
    checkpoint("STAGE3_START", status="RUNNING" if tied330 >= 2 else "GATED", tied330=tied330)
    if tied330 >= 2:
        pending = ["en0", "fi1", "fi0"]
        while pending and available():
            if available(len(pending)):
                label = pending.pop(0)
                runs.update(run_pair((label, 300, "tied"), (label, 300, "untied")))
            else:
                solo, pending = pending[:2], pending[2:]
                runs.update(run_pair(*[(label, 300, "tied") for label in solo]))
                for label in solo:
                    skipped[f"{label}-300-untied"] = "Dropped to retain the tied trials within the cap"
        for label in pending:
            skipped[f"{label}-300 pair"] = "Time or disk floor before launch"
    else:
        skipped["300 rung"] = f"Requires 2 tied reads at 330; observed {tied330}"
    checkpoint("STAGE3", status=("GATED" if tied330 < 2 else
                                "COMPLETE" if sum("-300-" in n for n in runs) == 6 else "PARTIAL"),
               run_names=sorted(runs), skipped=skipped)

    lowest = min((row["rung"] for row in runs.values() if counted_read(row)), default=None)
    checkpoint("STAGE4_START", status="RUNNING", shuffle_rung=lowest)
    if lowest is not None and available():
        runs.update(run_pair(("en0-shuffle", lowest, "tied")))
    else:
        skipped["shuffle"] = "No readable rung or insufficient time or disk before launch"
    shuffle = next((row for row in runs.values() if row["label"] == "en0-shuffle"), {})
    checkpoint("STAGE4", status="COMPLETE" if shuffle and en1 else "PARTIAL",
               en1_run="en1-330-tied" in runs, shuffle=shuffle.get("shuffle_silent"), skipped=skipped)
    verdicts = {}
    for rung in (330, 300):
        selected = [r for r in runs.values() if r["rung"] == rung and r["label"] in PLANTS]
        tied = sum(counted_read(r) and r["arm"] == "tied" for r in selected)
        untied = sum(counted_read(r) and r["arm"] == "untied" for r in selected)
        wrong = sum(r["wrong_pick"] for r in selected)
        if rung == 300 and tied330 < 2:
            verdict = "GATED"
        elif not selected:
            verdict = "UNRUN"
        elif not wrong and tied >= 3 and shuffle.get("shuffle_silent"):
            verdict = "LADDER-KEEPS"
        elif not wrong and tied > untied and sum(r["arm"] == "untied" for r in selected) == 3:
            verdict = "LADDER-HELPS"
        else:
            verdict = "LADDER-STOPS"
        verdicts[rung] = dict(verdict=verdict, tied_reads=tied, untied_reads=untied, wrong_picks=wrong,
                              tied_observed=sum(r["arm"] == "tied" for r in selected),
                              untied_observed=sum(r["arm"] == "untied" for r in selected))
    checkpoint("SUMMARY", status="COMPLETE", runs=runs, verdicts=verdicts,
               shuffle_rung=lowest, shuffle_silent=shuffle.get("shuffle_silent"), skipped=skipped)


def interrupt(signum, _frame):
    raise KeyboardInterrupt(f"Interrupted by signal {signum}")


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)
    {"stage0": stage0, "pilot": pilot, "ladder": ladder}[sys.argv[1]]()
