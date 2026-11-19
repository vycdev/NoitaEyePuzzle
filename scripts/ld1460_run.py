"""Execute the frozen 2x2 and structured-reader union with two child slots."""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import os
import signal
from shutil import copyfile, move
import subprocess
import sys
import time

from lb1394_common import READERS
from ld1460_build import DIAG, NULL, OPENED, ROOT_BIN
from ld1460_clause import prepare_root
from ld1460_common import (
    CAP, LIMIT, OUT, PACKETS, PYTHON, ROOT, WORK,
    awake, check_child, guard, launch_clause, launch_fg, load, pin, refuter, setup, verify_pin, write,
)
from ld1460_grade import pick

PROTOCOL = OUT / "PROTOCOL.json"
ERRATA = OUT / "CLI_CORRECTION.json"
RESERVE = 180
GRADE_CAP = 240


def published(receipt=PROTOCOL):
    path = str(receipt.relative_to(ROOT))
    local = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", path],
                                    cwd=ROOT, timeout=15).decode().strip()
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"],
                                     cwd=ROOT, timeout=30).decode().split()[0]
    for ref in (remote, "origin/main"):
        if subprocess.run(["git", "merge-base", "--is-ancestor", local, ref],
                          cwd=ROOT, timeout=15, capture_output=True).returncode == 0:
            version = subprocess.check_output(["git", "show", f"{local}:{path}"], cwd=ROOT, timeout=15)
            assert version == receipt.read_bytes()
            return local
    raise RuntimeError("No published LAYOUTDEC freeze found")


def verify_protocol(spec):
    stage0 = load(OUT / "STAGE0_PINS.json")
    updated = {p["path"]: p for p in load(ERRATA)["updates"]}
    for item in (*stage0["files"], *stage0["C1"], *spec["pins"], spec["family"],
                 spec["sampler"], spec["root"]["source"], spec["root"]["binary"]):
        verify_pin(updated.get(item["path"], item))
    for case in spec["cases"].values():
        for name in ("input", "runtime", "answer"):
            if name in case:
                verify_pin(case[name])


@dataclass
class Job:
    case: str
    engine: str
    layout: str
    readers: list
    phase: str = "start"
    seconds: int = CAP

    @property
    def directory(self):
        return WORK / "runs" / self.case / self.engine

    @property
    def cap(self):
        return {"start": 35 if self.engine == "clause" else self.seconds,
                "solve": self.seconds, "grade": GRADE_CAP}[self.phase]

    def start(self):
        directory = self.directory
        directory.mkdir(parents=True, exist_ok=True)
        runtime = WORK / "runtime" / f"{self.case}.txt"
        root = directory / "root.json"
        native = directory / "native.json"
        sites = directory / "readers.json"
        if self.phase == "grade":
            return guard.start_child([PYTHON, "-B", ROOT / "scripts/ld1460_grade.py",
                                      self.case, self.engine, native, sites, str(self.seconds),
                                      directory / "index.json"], directory / "grade", GRADE_CAP)
        if self.phase == "solve":
            return launch_clause(runtime, root, self.seconds, directory,
                                 None if tuple(self.readers) == READERS else self.readers)
        write(sites, self.readers)
        if self.engine == "fg":
            return launch_fg(self.case, self.readers, self.seconds, directory)
        prefix, layout = directory / "prefix.txt", directory / "readers.txt"
        prepare_root(runtime, self.readers, prefix)
        layout.write_text(" ".join(map(str, self.readers)) + "\n")
        return guard.start_child([ROOT_BIN, prefix, root, "root", layout], directory / "root_job", 35)

    def finish(self, timing):
        directory = self.directory
        native = directory / "native.json"
        if self.phase == "start" and self.engine == "clause":
            root = directory / "root.json"
            assert load(root)["status"] == "ROOT_COMPLETE", f"Clause root for {self.case}"
            self.phase = "solve"
            return None
        if self.phase != "grade":
            seals = [pin(file) for file in sorted(native.parent.glob("native*")) if file.is_file()]
            write(directory / "seal.json", seals)
            self.phase = "grade"
            return None
        index = directory / "index.json"
        graded = load(index)
        result = dict(graded["summary"], native=graded["native"], layout=self.layout,
                      solver=load(directory / "child.json"), grade_child=timing,
                      answer_blind=False, certificate_index=pin(index),
                      seals=load(directory / "seal.json"))
        if self.engine == "clause":
            result["root"] = dict(child=load(directory / "root_job/child.json"),
                                  root=pin(directory / "root.json"))
        return result


def run_jobs(jobs, results, progress, on_result=None):
    pending = deque(jobs)
    active = {}
    deferred = []
    try:
        while pending or active:
            while pending and len(active) < 2:
                job = pending.popleft()
                required = job.cap + RESERVE
                if job.phase == "start" and job.engine == "clause":
                    required += CAP
                if job.phase != "grade":
                    required += 35 if job.engine == "clause" else GRADE_CAP
                if guard.elapsed() + required > LIMIT:
                    deferred.append(dict(case=job.case, engine=job.engine, phase=job.phase,
                                         seconds_left=LIMIT - guard.elapsed(), seconds_required=required))
                    continue
                item = job.start()
                active[item[0].pid] = [job, item, 0]
            for pid, (job, item, peak) in list(active.items()):
                process, directory, started, launch = item
                running = process.poll() is None
                sample = (guard.rss(pid) or 0) if running else 0
                active[pid][2] = max(peak, sample)
                if running and sample < 4*guard.GIB and awake() - started < launch["cap_seconds"]:
                    continue
                timing = guard.wait_children([item])[directory]
                timing["sampled_peak_rss"] = max(peak, timing["sampled_peak_rss"])
                write(directory / "child.json", timing)
                del active[pid]
                try:
                    check_child(timing)
                    item_result = job.finish(timing)
                except (AssertionError, FileNotFoundError, RuntimeError) as error:
                    item_result = dict(error=str(error), phase=job.phase, child=timing, passes=False)
                if item_result is None:
                    pending.appendleft(job)
                    continue
                results.setdefault(job.case, {})[job.engine] = item_result
                write(progress, results)
                print(job.case, job.engine, item_result.get("C1", "ERROR"), item_result.get("correct"), flush=True)
                if on_result:
                    pending.extendleft(reversed(on_result(job, item_result)))
            if active:
                time.sleep(.25)
    finally:
        for _, item, _ in active.values():
            process = item[0]
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            process.wait()
    return deferred


def job_for(case, engine, layout, layouts):
    return Job(case, engine, layout, layouts[layout]["readers"])


def factorial(spec, layouts, commit):
    progress = OUT / "STAGE2_PROGRESS.json"
    results = load(progress) if progress.exists() else {}
    guard.checkpoint("STAGE2_START", published_freeze=commit)
    cases = {k: v for k, v in spec["cases"].items() if v["kind"] == "factorial"}

    def required_clause(case, result):
        return case.endswith("family_replant") or not result["passes"]

    def follow(job, result):
        if job.engine == "fg" and required_clause(job.case, result):
            return [job_for(job.case, "clause", job.layout, layouts)]
        return []

    order = [f"{s}_{placement}_{draw}" for placement, draw in
             (("family", "replant"), ("family", "gate"), ("floor", "replant"), ("floor", "gate"))
             for s in DIAG]
    jobs = []
    for case in order:
        recent = results.get(case, {})
        engine = "fg"
        if "fg" in recent:
            if not required_clause(case, recent["fg"]) or "clause" in recent:
                continue
            engine = "clause"
        jobs.append(job_for(case, engine, cases[case]["layout"], layouts))
    deferred = run_jobs(jobs, results, progress, follow)
    errors = [f"{case}/{engine}" for case, arms in results.items()
              for engine, result in arms.items() if "error" in result]
    guard.checkpoint("STAGE2", status="TIME_LIMIT" if deferred else "ERRORS" if errors else "COMPLETE",
                     errors=errors,
                     deferred=deferred, cases=results)



def repair_factorial(spec, layouts, correction):
    path = OUT / "STAGE2.json"
    stage = load(path)
    if not stage["errors"]:
        return
    initial = OUT / "STAGE2_INITIAL.json"
    if not initial.exists():
        copyfile(path, initial)
    guard.checkpoint("STAGE2_REPAIR_START", published_correction=correction)
    cases = stage["cases"]
    jobs = []
    for case, arms in cases.items():
        layout = spec["cases"][case]["layout"]
        for engine, result in arms.items():
            if "error" not in result:
                continue
            job = job_for(case, engine, layout, layouts)
            directory = job.directory
            if result["phase"] == "grade":
                log = directory / "grade/log"
                if "str' object has no attribute 'read_text" not in log.read_text():
                    continue
                move(directory / "grade", directory / "grade_initial")
                job.phase = "grade"
            elif engine == "clause" and result["phase"] == "solve":
                log = directory / "log"
                if "too many values to unpack" not in log.read_text():
                    continue
                failed = directory / "cli_initial"
                failed.mkdir()
                for name in ("child.json", "launch.json", "log"):
                    move(directory / name, failed / name)
                assert result["child"]["awake_seconds"] < 1
                job.phase, job.seconds = "solve", CAP - 1
            else:
                continue
            jobs.append(job)
    if not jobs:
        return
    deferred = stage["deferred"] + run_jobs(jobs, cases, OUT / "STAGE2_PROGRESS.json")
    errors = [f"{case}/{engine}" for case, arms in cases.items()
              for engine, result in arms.items() if "error" in result]
    guard.checkpoint("STAGE2", status="TIME_LIMIT" if deferred else "ERRORS" if errors else "COMPLETE",
                     errors=errors, deferred=deferred, cases=cases, corrected=pin(initial),
                     published_correction=correction)


def refute_case(case, spec, layouts):
    path = OUT / f"REFUTE_{case}.json"
    if path.exists():
        return load(path)
    scan = refuter.scan(case, "7/16", WORK / "refute" / case, list(layouts.values()))
    assert scan["known"] == 449
    if spec["cases"][case]["kind"] != "null":
        assert scan["true_layout"] == spec["cases"][case]["layout"]
    if scan["rows"]:
        statuses = {r["id"]: r["status"] for r in scan["rows"] if r["layer"] != "identity"}
        scan["root_status"] = statuses
    scan["details"] = pin(archive_refute(case, scan.pop("rows")))
    write(path, scan)
    return scan


def archive_refute(case, rows):
    path = WORK / "refute" / case / "scan.json"
    write(path, rows)
    return path


def panel(spec, layouts, commit):
    progress = OUT / "STAGE3_PROGRESS.json"
    results = load(progress) if progress.exists() else {}
    guard.checkpoint("STAGE3_START", published_freeze=commit)
    order = ["panel_en0", "panel_en1", "panel_fi0", NULL, "panel_fi1"]
    refutations, unions = {}, {}
    deferred = []
    jobs = []
    for case in order:
        if guard.elapsed() + RESERVE + 6*47 > LIMIT:
            deferred.append(dict(case=case, phase="refute", seconds_left=LIMIT - guard.elapsed()))
            continue
        scan = refute_case(case, spec, layouts)
        refutations[case] = scan
        if len(scan["survivors"]) != 1:
            continue
        layout, = scan["survivors"]
        engines = ("clause", "fg") if case == "panel_fi1" else ("fg", "clause")
        jobs.extend(job_for(case, engine, layout, layouts) for engine in engines
                    if engine not in results.get(case, {}))
    deferred.extend(run_jobs(jobs, results, progress))
    for case, displays in results.items():
        keys = [k for k in ("fg", "clause") if k in displays and "error" not in displays[k]]
        if not keys:
            continue
        index = [load(ROOT / displays[k]["certificate_index"]["path"]) for k in keys]
        union = pick(index, index[0]["threshold"])
        union["engines_scored"] = keys
        unions[case] = union
        write(OUT / f"UNION_{case}.json", union)
    plants = [f"panel_{case}" for case in OPENED]
    split = {engine: sum(results.get(case, {}).get(engine, {}).get("passes", False)
                         for case in plants) for engine in ("fg", "clause")}
    passing = [case for case in plants if unions.get(case, {}).get("passes")
               and len(unions[case]["engines_scored"]) == 2]
    control = unions.get(NULL)
    null_clean = (control["C1"] == "abstain" and control["floor_clear"] == 0 and
                  len(control["engines_scored"]) == 2) if control else None
    errors = [f"{case}/{engine}" for case, arms in results.items()
              for engine, result in arms.items() if "error" in result]
    guard.checkpoint("STAGE3", status="TIME_LIMIT" if deferred else "ERRORS" if errors else "COMPLETE",
                     errors=errors,
                     panel_passes=passing, engine_split=split, null_clean=null_clean,
                     success=len(passing) >= 3 and null_clean is True,
                     cases=results, refutations=refutations, unions=unions, deferred=deferred)


def main():
    setup()
    stage, = sys.argv[1:]
    commit = published()
    correction = published(ERRATA)
    spec = load(PROTOCOL)
    verify_protocol(spec)
    layouts = {row["id"]: row for row in load(ROOT / spec["family"]["path"])["29"]}
    if stage == "factorial":
        factorial(spec, layouts, commit)
    elif stage == "panel":
        repair_factorial(spec, layouts, correction)
        panel(spec, layouts, commit)
    else:
        raise ValueError(stage)


if __name__ == "__main__":
    main()
