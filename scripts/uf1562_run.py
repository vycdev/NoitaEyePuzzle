"""Run the opened UNTIEDFLOOR puzzle panel with two bounded children."""
from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
import ctypes
import os
import shutil
import signal
import subprocess
import sys
import time

WORK = Path("generated/uf1562")
OUT = Path("results/untiedfloor_1562_20261121")
PRIOR = Path("results/tieladder_1559_20261121")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
WORKER = Path("scripts/uf1562_worker.py")
PLANTS = ("en0", "en1", "fi1", "fi0")
SHUFFLE = "en0-shuffle"
RUNGS = (300, 270, 240, 210)
SOURCE_WEIGHTS = (37, 39, 45, 38, 52, 47, 45, 45, 43)
BASE_PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
GIB = 1 << 30
CAP, HARD, RESERVE = 1200, 12600, 240


def environment():
    for directory in ("inputs", "outputs", "certificates", "tmp", "cache"):
        (WORK / directory).mkdir(parents=True, exist_ok=True)
    os.environ.update({key: str((WORK / "tmp").resolve()) for key in ("TMPDIR", "TMP", "TEMP")})
    os.environ.update({key: str((WORK / "cache").resolve()) for key in
                       ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH")})
    one_thread = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                  "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")
    os.environ.update({key: "1" for key in one_thread})
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


environment()

import ag1539_grade as grading
from cn1420_run import resident
from cs1464_engine import prefix_packet
from nm1399_run import physical
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write
from uf1562_worker import ASSETS, LIMIT, practice_case

environment()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


START = read(OUT / "START.json")["start_awake_clock"]
DEADLINE = START + HARD
RUN_END = DEADLINE - RESERVE


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(awake()-START, 3),
               remaining_seconds=round(DEADLINE-awake(), 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


@dataclass(frozen=True)
class Job:
    name: str
    cap: int
    command: tuple
    timed_search: bool = False


def worker(name, cap, action, *args):
    return Job(name, cap, (PYTHON, "-B", WORKER, action, *args), action == "solve")


class Child:
    def __init__(self, job, partner):
        self.job = job
        free = shutil.disk_usage(WORK).free
        self.start = awake()
        if free < 6 * GIB or self.start + job.cap + 1 > RUN_END:
            raise RuntimeError(f"{job.name}: {free} free bytes and {RUN_END-self.start:.2f}s available")
        args = list(map(str, job.command))
        if job.timed_search:
            # Give the frozen solver time to close its final snapshot before reaping.
            args.extend((str(self.start + job.cap - .8), str(self.start)))
        self.log = WORK / "outputs" / f"{job.name}.log"
        self.row = dict(command=args, launched_utc=utc(), awake_clock=self.start,
                        budget_seconds=job.cap, free_bytes_before=free, concurrent_partner=partner)
        self.peak = 0
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)

    def poll(self):
        self.peak = max(self.peak, resident(self.proc.pid))
        waited, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        watchdog = None
        if not waited and (self.peak >= 4 * GIB or awake() - self.start >= self.job.cap):
            watchdog = "memory" if self.peak >= 4 * GIB else "time"
            self.proc.kill()
            waited, status, usage = os.wait4(self.proc.pid, 0)
        if not waited:
            return None
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        peak = max(self.peak, usage.ru_maxrss)
        return dict(self.row, awake_seconds=round(awake()-self.start, 6), peak_rss_bytes=peak,
                    watchdog="memory" if peak >= 4 * GIB else watchdog,
                    cpu_seconds=usage.ru_utime + usage.ru_stime, returncode=self.proc.returncode,
                    reaped=True, log=pin(self.log))

    def close(self):
        if self.proc.returncode is None:
            self.proc.kill()
            self.proc.wait()


def batch(jobs):
    assert 1 <= len(jobs) <= 2
    children, rows = {}, {}
    try:
        for job in jobs:
            partner = next((other.name for other in jobs if other != job), None)
            children[job.name] = Child(job, partner)
        while children:
            for name, child in list(children.items()):
                row = child.poll()
                if row is not None:
                    rows[name] = row
                    del children[name]
                    write(WORK / "outputs" / f"{name}.timing.json", row)
            if children:
                time.sleep(.25)
    finally:
        for child in children.values():
            child.close()
    return rows


def require_clean(rows):
    for name, row in rows.items():
        if row["returncode"] != 0 or row["watchdog"] is not None:
            raise RuntimeError(f"{name} failed ({row['watchdog']}): {Path(row['log']['path']).read_text()}")


def lengths(total):
    # 1559 uses the original 391-letter weights before rounding each rung.
    shares = [divmod(weight * total, sum(SOURCE_WEIGHTS)) for weight in SOURCE_WEIGHTS]
    allocated = [whole for whole, _ in shares]
    order = sorted(range(len(shares)), key=lambda i: (-shares[i][1], i))
    for i in order[:total-sum(allocated)]:
        allocated[i] += 1
    return allocated


def cell_path(cell, suffix):
    return WORK / "inputs" / f"{cell}{suffix}"


def prepare():
    prior_pins = read(PRIOR / "PINS.json")
    prior_packets = read(PRIOR / "INPUTS.json")["packets"]
    assert prior_pins["seed"] == 1409 and LIMIT == 400
    assert lengths(360) == list(BASE_PREFIXES)
    link = WORK / "assets"
    if not link.is_symlink():
        link.symlink_to(ASSETS.resolve(), target_is_directory=True)
    assert link.resolve() == ASSETS.resolve()
    originals = {}
    for label in (*PLANTS, SHUFFLE):
        fields = ("packet",) if label == SHUFFLE else ("packet", "answer")
        originals[label] = {field: verify(prior_pins["packet_copies"][label][field]) for field in fields}
    assets = {name: verify(row) for name, row in prior_pins["assets"].items()}
    frozen = [verify(row) for row in prior_pins["frozen"].values()]
    exporter = verify(prior_pins["exporter"])
    sizes = {rung: lengths(rung) for rung in RUNGS}
    assert all(sum(counts) == rung for rung, counts in sizes.items())
    inputs, root_jobs = {}, []
    bases = {label: practice_case(row["packet"]["path"]) for label, row in originals.items()}
    original, shuffle = bases["en0"], bases[SHUFFLE]
    assert shuffle.crib == original.crib and shuffle.moves == original.moves
    for base, null, size in zip(original.ciphertext, shuffle.ciphertext, BASE_PREFIXES, strict=True):
        assert base[:size] == null[:size] and base != null and Counter(base) == Counter(null)
        assert all(a != b for a, b in zip(null, null[1:]))
    for label, source in bases.items():
        assert [line.index(None) for line in source.crib] == list(BASE_PREFIXES)
        for rung, prefix_lengths in sizes.items():
            cell = f"{label}-{rung}"
            crib = [line[:size] + [None]*(len(line)-size)
                    for line, size in zip(source.crib, prefix_lengths, strict=True)]
            case = replace(source, crib=crib)
            packet, prefix = cell_path(cell, ".txt"), cell_path(cell, ".prefix.txt")
            root = cell_path(f"{'en0' if label == SHUFFLE else label}-{rung}", ".root.json")
            if rung == 300:
                historical = prior_packets[cell]
                assert historical["supplied"] == prefix_lengths
                assert case == practice_case(verify(historical["packet"])["path"])
                root = Path(verify(historical["root"])["path"])
            elif label in PLANTS:
                root_jobs.append(Job(cell+"-root", 95, (exporter["path"], prefix, root, "root")))
            native_input(case, packet, CAP)
            prefix_packet(case, prefix, 90)
            assert practice_case(packet) == case
            if label == SHUFFLE:
                assert prefix.read_bytes() == cell_path(f"en0-{rung}", ".prefix.txt").read_bytes()
            inputs[cell] = dict(packet=pin(packet), prefix=pin(prefix), root_path=str(root))
    timings = {}
    for i in range(0, len(root_jobs), 2):
        rows = batch(root_jobs[i:i+2])
        require_clean(rows)
        timings.update(rows)
    for spec in inputs.values():
        root = Path(spec.pop("root_path"))
        value = read(root)
        assert value["status"] == "ROOT_COMPLETE" and value["root_consistent"]
        spec["root"] = pin(root)
    write(OUT / "INPUTS.json", dict(prefix_lengths=sizes, originals=originals, assets=assets,
                                    frozen=frozen, inputs=inputs, exporter=exporter, root_jobs=timings,
                                    shuffle_preserves_original_prefixes=BASE_PREFIXES))
    return inputs, originals


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        inputs, originals = prepare()
        jobs = []
        for rung in RUNGS:
            for label in PLANTS:
                cell = f"{label}-{rung}"
                spec = inputs[cell]
                jobs.append(worker(cell+"-check", 150, "check", spec["packet"]["path"],
                                   spec["root"]["path"], originals[label]["answer"]["path"],
                                   "yes" if label == "en0" and rung == 300 else "no",
                                   WORK / "outputs" / f"{cell}-check.json"))
        jobs.append(worker("toy", 90, "toy", WORK / "outputs/toy.json"))
        prior_formula = read(PRIOR / "STAGE0.json")["checks"]["fi1-300-untied-check"]["formula"]
        checks = {}
        for i in range(0, len(jobs), 2):
            rows = batch(jobs[i:i+2])
            require_clean(rows)
            for name, timing in rows.items():
                value = read(WORK / "outputs" / f"{name}.json")
                if name == "fi1-300-check":
                    assert value["formula"] == prior_formula, "1559 FI1-300 formula differs"
                checks[name] = dict(value, timing=timing)
        checkpoint("STAGE0", status="PASS", checks=checks, exact_roundtrip_messages=9,
                   fi1_300_ordered_hash_match=prior_formula["ordered_clauses_sha256"],
                   fi1_300_phase_hash_match=prior_formula["phases_sha256"])
    except Exception as exc:
        checkpoint("STAGE0", status="FAILED", reason=str(exc))
        raise


def certify_pick(case, truth, key):
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    expected = [x for row in truth["plaintext"] for x in row]
    actual = [x for row in key["plaintext"] for x in row]
    differences = [i for i, (a, b) in enumerate(zip(expected, actual, strict=True)) if a != b]
    return dict(residual_positions=differences, certified_equivalent=True, exact_messages=9)


def grade(job, timing, cfg):
    label, rung = job.name.rsplit("-", 1)
    spec = cfg["inputs"][job.name]
    packet = Path(spec["packet"]["path"])
    snapshot_path = WORK / "outputs" / f"{job.name}.json"
    snapshot = read(snapshot_path) if snapshot_path.exists() else {}
    assert "copy_ties" not in snapshot.get("initial_families", {})
    grading.WORK, grading.OUT, grading.SHUFFLE = WORK, OUT, SHUFFLE
    with (patch.object(grading, "load_case", practice_case),
          patch.object(grading, "packet", lambda _: packet),
          patch.object(grading, "answer", lambda tag: cfg["originals"][tag]["answer"]["path"])):
        chosen = grading.select(job.name, label, grading.EAGER, timing)
        stats, pool, pick = chosen
        write(OUT / f"{job.name.upper()}_SEAL.json", stats)
        result = grading.grade(chosen)
    if label == SHUFFLE:
        result["shuffle_silent"] = bool(snapshot and result["shuffle_silent"])
        planted = None
    else:
        truth = read(cfg["originals"][label]["answer"]["path"])
        planted = any(row["text_sha256"] == text_hash(truth["plaintext"]) for row in pool)
        if pick is not None:
            receipt = certify_pick(practice_case(packet), truth, pick["witness"])
            assert result["C1_correct"] == 1027 - len(receipt["residual_positions"])
            result.update(receipt)
    if not result["evaluable"]:
        miss = "UNASSESSED"
    elif label == SHUFFLE or result["hit"]:
        miss = None
    else:
        miss = "MUDDLE" if pool else "WALL"
    return checkpoint(job.name.upper(), **dict(result, rung=int(rung), miss=miss,
                      planted_text_present=planted, source="1562", snapshot_present=bool(snapshot),
                      solver_conflicts=snapshot.get("sat", {}).get("conflicts")))


def run_pair(cfg, *cells):
    jobs = []
    for cell in cells:
        spec = cfg["inputs"][cell]
        packet, root = [verify(spec[key])["path"] for key in ("packet", "root")]
        jobs.append(worker(cell, CAP, "solve", packet, root, WORK / "outputs" / f"{cell}.json"))
    timings = batch(jobs)
    return {job.name: grade(job, timings[job.name], cfg) for job in jobs}


def archived_finnish(cfg):
    history = {}
    for label in ("fi1", "fi0"):
        receipt = PRIOR / f"{label.upper()}-300-UNTIED.json"
        row = read(receipt)
        path = verify(row["certificate_file"])["path"]
        pool = list(grading.complete_lines(Path(path)))
        assert len(pool) == row["certificates"] and row["tie_clauses"] == 0 and row["hit"]
        truth = read(cfg["originals"][label]["answer"]["path"])
        planted_hash = text_hash(truth["plaintext"])
        pick, = [record["witness"] for record in pool if record["text_sha256"] == row["C1_pick_sha256"]]
        assert text_hash(pick["plaintext"]) == row["C1_pick_sha256"]
        cell = f"{label}-300"
        case = practice_case(cfg["inputs"][cell]["packet"]["path"])
        result = certify_pick(case, truth, pick)
        assert len(result["residual_positions"]) == 1027 - row["C1_correct"]
        history[cell] = dict(label=label, rung=300, source="1559", receipt=pin(receipt),
                             first_certificate_seconds=row["first_certificate_seconds"],
                             certificates=row["certificates"], certificate_file=row["certificate_file"],
                             planted_text_present=any(x["text_sha256"] == planted_hash for x in pool),
                             C1_correct=row["C1_correct"], C1_pick_sha256=row["C1_pick_sha256"],
                             best_correct=row["best_correct"], hit=True, wrong_pick=False,
                             timing=dict(row["timing"], concurrent_partner=f"{label}-300-tied (1559)"),
                             status=row["status"], miss=None, **result)
    write(OUT / "HISTORICAL_300.json", history)
    return history


def available(batches):
    return RUN_END - awake() >= batches * (CAP + 15) + 5 and shutil.disk_usage(WORK).free >= 6 * GIB


def reads(runs, rung):
    return sum(row["hit"] for row in runs.values() if row["rung"] == rung and row["label"] in PLANTS)


def finish(runs, skipped, shuffle=None):
    verdicts = {}
    for rung in RUNGS:
        rows = [row for row in runs.values() if row["rung"] == rung and row["label"] in PLANTS]
        if not rows:
            continue
        recovered = sum(row["hit"] for row in rows)
        wrong = sum(row["wrong_pick"] for row in rows)
        missing = {kind: [row["label"] for row in rows if row["miss"] == kind]
                   for kind in ("WALL", "MUDDLE", "UNASSESSED")}
        silent = shuffle["shuffle_silent"] if shuffle else None
        if recovered >= 3 and wrong == 0 and silent and len(rows) == 4 and not missing["UNASSESSED"]:
            verdict = "FLOOR-KEEPS"
        elif wrong > 0 or recovered + (4-len(rows)) < 3 or silent is False:
            verdict = "FLOOR-STOPS"
        else:
            verdict = "UNVERIFIED"
        verdicts[rung] = dict(verdict=verdict, reads=recovered, observed=len(rows), wrong_picks=wrong,
                              misses=missing, unrun=[p for p in PLANTS if f"{p}-{rung}" not in runs])
    lowest = min((r for r, row in verdicts.items() if row["verdict"] == "FLOOR-KEEPS"), default=None)
    checkpoint("SUMMARY", status="COMPLETE", runs=sorted(runs), verdicts=verdicts, skipped=skipped,
               shuffle=shuffle["rung"] if shuffle else None,
               shuffle_silent=shuffle["shuffle_silent"] if shuffle else None, proposed_rung=lowest)


def run():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    cfg = read(OUT / "INPUTS.json")
    checkpoint("STAGE1_START", status="RUNNING")
    runs = run_pair(cfg, "en0-300", "en0-270")
    pilot = runs["en0-300"]["hit"]
    checkpoint("STAGE1", status="PASS" if pilot else "STOP_LOAD", runs=list(runs),
               pilot_correct=runs["en0-300"]["C1_correct"])
    if not pilot:
        finish(runs, {f"stage{n}": "Pilot failed to read EN0 at 300 under current load" for n in (2, 3, 4, 5)})
        return

    runs.update(archived_finnish(cfg))
    skipped = {}
    checkpoint("STAGE2_START", status="RUNNING")
    jobs = (("fi1-270", "fi0-270"), ("en1-270", "en1-300"))
    for cells in jobs:
        if available(2):
            if cells[0] == "en1-270" and not available(4):
                cells = ("en1-270",)
                skipped["en1-300"] = "Time reserve for the 240 panel and shuffle after dropping 210"
            runs.update(run_pair(cfg, *cells))
        else:
            skipped.update({cell: "Time or disk floor, preserving the shuffle" for cell in cells})
    checkpoint("STAGE2", status="COMPLETE" if not skipped else "PARTIAL",
               reads=reads(runs, 270), runs=[cell for pair in jobs for cell in pair if cell in runs],
               skipped=skipped)

    for number, rung in ((3, 240), (4, 210)):
        prior_reads = reads(runs, rung+30)
        checkpoint(f"STAGE{number}_START", status="CHECK", previous_reads=prior_reads)
        if prior_reads < 2:
            skipped[str(rung)] = f"Requires two reads at {rung+30}; observed {prior_reads}"
            status = "GATED"
        elif not available(3):
            skipped[str(rung)] = "Time or disk floor, preserving the shuffle"
            status = "SKIPPED"
        else:
            runs.update(run_pair(cfg, f"en0-{rung}", f"en1-{rung}"))
            runs.update(run_pair(cfg, f"fi1-{rung}", f"fi0-{rung}"))
            status = "COMPLETE"
        checkpoint(f"STAGE{number}", status=status, reads=reads(runs, rung), reason=skipped.get(str(rung)))

    lowest = min(row["rung"] for row in runs.values() if row["hit"])
    checkpoint("STAGE5_START", status="CHECK", shuffle_rung=lowest)
    shuffle = None
    if available(1):
        shuffle, = run_pair(cfg, f"{SHUFFLE}-{lowest}").values()
    else:
        skipped["shuffle"] = "Time or disk floor before launch"
    checkpoint("STAGE5", status="COMPLETE" if shuffle else "SKIPPED", shuffle_rung=lowest,
               shuffle_silent=shuffle["shuffle_silent"] if shuffle else None)
    finish(runs, skipped, shuffle)


def interrupt(signum, _frame):
    raise KeyboardInterrupt(f"Interrupted by signal {signum}")


if __name__ == "__main__":
    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(signum, interrupt)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    command = sys.argv[1] if len(sys.argv) > 1 else "all"
    if command in ("stage0", "all"):
        stage0()
    if command in ("run", "all"):
        run()
