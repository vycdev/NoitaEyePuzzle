"""Bound exact solves, retain their artifacts and check RUP over a second base."""

import gzip
import hashlib
import json
import math
import resource
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from threading import Event, Thread
from time import perf_counter, process_time

from onehot import GEN, RESULTS, ROOT, clause_set, decode, encode, independent_base, replay
from decision import model_holds
from framing import digest, read, save
from pysat.solvers import Glucose42

CHECKER = GEN / "rup_watch"
CPU = RESULTS / "cpu.json"
SEARCH_ALLOWANCE = 2100
TOTAL_ALLOWANCE = 2700
tempfile.tempdir = str(GEN)


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + usage.ru_stime + usage.ru_utime


class Meter:
    def __init__(self, path=CPU):
        self.path = path
        self.usage = read(path) if path.exists() else {"search": 0.0, "audit": 0.0}

    def add_external(self, name, seconds, category):
        key = "external_audits" if category == "audit" else "external_searches"
        extra = self.usage.setdefault(key, {})
        if name in extra and extra[name] != seconds:
            raise ValueError(f"external {category} accounting changed: {name}")
        extra[name] = seconds
        save(self.path, self.usage)

    def add_external_audit(self, name, seconds):
        self.add_external(name, seconds, "audit")

    def left(self, category):
        search = self.usage["search"] + sum(self.usage.get("external_searches", {}).values())
        audit = self.usage["audit"] + sum(self.usage.get("external_audits", {}).values())
        available = TOTAL_ALLOWANCE - search - audit
        if category == "search":
            return min(available, SEARCH_ALLOWANCE - search)
        return available

    @contextmanager
    def charge(self, category):
        start = cpu()
        try:
            yield
        finally:
            self.usage[category] += cpu() - start
            save(self.path, self.usage)


def body(clauses):
    return "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses).encode()


def sha_formula(clauses):
    return hashlib.sha256(body(clauses)).hexdigest()


def metadata(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)}


def compile_checker():
    source = ROOT / "scripts/work/W359/rup_watch.cpp"
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", str(source), "-o", str(CHECKER)],
                   check=True)


def native_check(clauses, top, proof_path, stem, limit, keep=False, retain=False):
    """Run the previously qualified watcher on the independently built formula."""
    if limit < 1:
        return {"status": "UNKNOWN", "reason": "proof budget"}
    start = cpu()
    base = GEN / f"{stem}.cnf"
    raw = GEN / f"{stem}.rup"
    base.write_bytes(f"p cnf {top} {len(clauses)}\n".encode() + body(clauses))
    with gzip.open(proof_path, "rb") as packed, raw.open("wb") as target:
        if retain:
            target.writelines(line for line in packed if not line.lstrip().startswith(b"d"))
        else:
            shutil.copyfileobj(packed, target)
    allowance = limit - (cpu() - start)
    if allowance < 1:
        raw.unlink()
        if not keep:
            base.unlink()
        return {"status": "UNKNOWN", "reason": "proof setup budget"}

    def limit_child():
        seconds = math.floor(allowance)
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds))

    try:
        try:
            run = subprocess.run([CHECKER, base, raw], text=True, capture_output=True,
                                 preexec_fn=limit_child, timeout=600)
        except subprocess.TimeoutExpired:
            return {"status": "UNKNOWN", "reason": "proof wall watchdog", "cpu_seconds": cpu() - start}
        spent = cpu() - start
        row = {"status": "UNKNOWN", "cpu_seconds": spent, "returncode": run.returncode}
        if run.returncode == 0 and spent <= limit:
            row.update(status="UNSAT", **json.loads(run.stdout))
        else:
            row["reason"] = run.stderr.strip() or "proof budget"
        if keep:
            row["replay_formula"] = metadata(base)
        return row
    finally:
        raw.unlink()
        if not keep:
            base.unlink()


def write_proof(stem, lines):
    path = GEN / f"{stem}.rup.gz"
    path.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode(), compresslevel=3, mtime=0))
    return path


def solve(clauses, deadline):
    stop = Event()
    with Glucose42(bootstrap_with=clauses, with_proof=True) as solver:
        def watch():
            while not stop.wait(0.02):
                if process_time() >= deadline:
                    solver.interrupt()
                    break

        watchdog = Thread(target=watch, daemon=True)
        watchdog.start()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            stop.set()
            watchdog.join()
        stats = solver.accum_stats()
        if status is None or process_time() > deadline:
            return None, None, stats
        if status:
            return True, solver.get_model(), stats
        return False, solver.get_proof() or ["0"], stats


def query(main, physical, stem, search_limit, meter, labels=None, proof_limit=70, *,
          encoder=encode, rebuild=independent_base, decoder=decode, retain=False):
    """Return a checked SAT/UNSAT decision or an explicit cap receipt."""
    start = perf_counter()
    before = cpu()
    assert main == physical
    settings = () if labels is None else (labels,)
    with meter.charge("search"):
        if meter.left("search") < 1:
            return {"status": "UNKNOWN", "reason": "aggregate search budget"}
        deadline = process_time() + min(search_limit, meter.left("search") - 0.5)
        clauses, top, flags, states = encoder(main, *settings)
        row = {"status": "UNKNOWN", "variables": top, "clauses": len(clauses),
               "formula_sha256": sha_formula(clauses), "triplets": sum(map(len, main.values())),
               "rows": len(main), "search_cap": search_limit}
        if process_time() >= deadline:
            solved, artifact, stats = None, None, {}
        else:
            solved, artifact, stats = solve(clauses, deadline)
        row.update(search_cpu_seconds=cpu() - before, stats=stats)
    if solved is None:
        row["reason"] = "search budget"
    else:
        with meter.charge("audit"):
            check_start = cpu()
            other, other_top = rebuild(physical, *settings)
            if top != other_top or clause_set(clauses) != clause_set(other):
                raise ValueError(f"independent clause base differs at {stem}")
            row["independent_base_checked"] = True
            if solved:
                model_holds(clauses, artifact)
                witness = decoder(artifact, flags, states)
                row["profiles"] = replay(physical, witness["chart"], witness["states"], *settings)
                path = GEN / f"{stem}.witness.json"
                save(path, witness)
                row.update(status="SAT", witness=metadata(path))
            else:
                proof = write_proof(stem, artifact)
                row["proof"] = metadata(proof)
                remainder = meter.left("audit") - (cpu() - check_start) - 0.3
                row["replay"] = native_check(other, top, proof, stem, min(proof_limit, remainder),
                                             keep=stem.startswith("eye_"), retain=retain)
                row["status"] = row["replay"]["status"]
                if row["status"] == "UNKNOWN":
                    row["reason"] = row["replay"]["reason"]
            row["audit_cpu_seconds"] = cpu() - check_start
    row.update(cpu_seconds=cpu() - before, wall_seconds=perf_counter() - start)
    return row
