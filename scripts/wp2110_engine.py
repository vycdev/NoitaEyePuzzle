"""One-worker Separator search and independently checked native LRAT."""

import os
import resource
import shutil
import signal
import subprocess
import time

from cp2106_engine import cpu, verify_key
from cp2106_model import Formula
from ft1578_runtime import awake, free_disk, pin, task_info, write
from wp2110_base import BUILD, remaining
from wp2110_model import CribTransport

ENGINE = "wp2110-v1"
SAT = BUILD / "cadical-rel-2.1.3/build/cadical"
CHECKER = BUILD / "lrat-trim"
MAX_TRACE = 12 << 30
MAX_KEEP = 24 << 20
MAX_MEMORY = 5 << 30


class Budget(Exception):
    pass


class NoSolver:
    def add_clause(self, clause):
        pass


def budget(stop, deadline, stage):
    if cpu() >= stop:
        raise Budget(stage + "_CPU_CAP")
    if awake() >= deadline or remaining() <= 180:
        raise Budget(stage + "_AWAKE_CAP")


def run_child(command, log, stop, deadline, stage, trace=None):
    free_disk()
    budget(stop, deadline, stage)
    initial = cpu()

    def restrict_size():
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_TRACE, MAX_TRACE))

    with log.open("wb") as stream:
        process = subprocess.Popen([str(a) for a in command], stdout=stream,
                                   stderr=subprocess.STDOUT, preexec_fn=restrict_size)
        peak = 0
        try:
            while process.poll() is None:
                rss, spent, _ = task_info(process.pid)
                peak = max(peak, rss)
                if peak >= MAX_MEMORY:
                    raise Budget(stage + "_MEMORY_CAP")
                if spent is not None and cpu() + spent >= stop:
                    raise Budget(stage + "_CPU_CAP")
                if trace is not None and trace.exists() and trace.stat().st_size >= MAX_TRACE:
                    raise Budget(stage + "_TRACE_CAP")
                if shutil.disk_usage(log.parent).free < 6 << 30:
                    raise Budget(stage + "_DISK_FLOOR")
                budget(stop, deadline, stage)
                time.sleep(0.25)
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
    if process.returncode in (-signal.SIGXFSZ, 128 + signal.SIGXFSZ):
        raise Budget(stage + "_TRACE_CAP")
    return process.returncode, cpu() - initial, peak


def sat_model(log):
    assignment = []
    with log.open() as stream:
        for line in stream:
            if line.startswith("v "):
                assignment.extend(int(word) for word in line[2:].split() if word != "0")
    if not assignment:
        raise ValueError("SAT solver returned no assignment")
    return assignment


def solve(case, directory, cap, deadline, *, keep=True, known_key=None):
    directory.mkdir(parents=True, exist_ok=True)
    start = cpu()
    stop = start + cap
    cnf = directory / "formula.cnf"
    trace = directory / "refutation.lrat"
    result = dict(status="OPEN", width=case["width"], cap_cpu_s=cap, engine=ENGINE,
                  rounds=[], extra_anchors=[])
    retained = False
    try:
        while True:
            before_build = cpu()
            with cnf.open("w", buffering=1 << 20) as stream:
                f = Formula(NoSolver(), stream)
                model = CribTransport(case, f, lambda: budget(stop, deadline, "BUILD"))
                for index in result["extra_anchors"]:
                    model.refine(index)
                if known_key is not None:
                    assert verify_key(case, known_key) and not model.clash
                    for slot, glyph in enumerate(known_key["q"]):
                        f.add([model.reset[glyph][slot]])
                    for dest, source in enumerate(known_key["separator_row"]):
                        f.add([model.forward[source][dest]])
                    for letter, site in enumerate(known_key["sites"]):
                        f.add([model.bank[site]])
                        if letter in model.sites:
                            f.add([model.sites[letter][site]])
                    for indices, body in zip(model.paths, known_key["plaintext"], strict=True):
                        for index, letter in zip(indices, body, strict=True):
                            f.add([model.hits[index][known_key["sites"][letter]]])
                f.finish()
            audit = dict(shape=model.shape(), build_cpu_s=cpu() - before_build)
            result["rounds"].append(audit)
            log = directory / "search.log"
            before_search = cpu()
            try:
                code, _, audit["search_peak_rss_bytes"] = run_child(
                    [SAT, "--lrat", "--binary", "--seed=0", cnf, trace],
                    log, stop, deadline, "SEARCH", trace)
            finally:
                audit["search_cpu_s"] = cpu() - before_search
                if trace.exists():
                    audit["trace_bytes"] = trace.stat().st_size
            if code == 10:
                witness, refinements = model.inspect(sat_model(log))
                trace.unlink(missing_ok=True)
                if witness is not None:
                    assert verify_key(case, witness)
                    path = directory / "witness.json"
                    write(path, witness)
                    result.update(status="WITNESS", witness=pin(path))
                    break
                result["extra_anchors"].extend(refinements)
                continue
            if code != 20:
                raise RuntimeError(f"CaDiCaL exit {code}: {log.read_text(errors='replace')[-700:]}")
            audit["solver_verdict"] = "UNSAT"
            check_log = directory / "check.log"
            before_check = cpu()
            try:
                check, _, audit["checker_peak_rss_bytes"] = run_child(
                    [CHECKER, "--forward", cnf, trace], check_log, stop, deadline, "CHECK")
            finally:
                audit["checker_cpu_s"] = cpu() - before_check
            if check not in (0, 20) or "s VERIFIED" not in check_log.read_text():
                raise RuntimeError(f"Independent LRAT check failed: {check_log.read_text()[-900:]}")
            budget(stop, deadline, "CHECK")
            certificate = dict(cnf=pin(cnf), lrat=pin(trace), checker_log=pin(check_log))
            budget(stop, deadline, "RECEIPT")
            if keep and trace.stat().st_size <= MAX_KEEP:
                retained = True
            result.update(status="KEYLESS", certificate=certificate, retained_trace=retained)
            break
    except Budget as err:
        result["reason"] = str(err)
    finally:
        result["cpu_s"] = round(cpu() - start, 6)
        cnf.unlink(missing_ok=True)
        if not retained:
            trace.unlink(missing_ok=True)
        write(directory / "receipt.json", result)
    return result
