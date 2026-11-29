"""Paths, pins, timings and solver packets for the step 2074 practice puzzles."""

from hashlib import sha256
import os
from pathlib import Path
from random import Random
import shutil
import subprocess
import time

from br2061_build import marked_replace, stable_reader_output
from br2061_grade import grade, literal
from dh2050_build import FLAGS
from dr2012_model import CELLS, LENGTHS, N, SPACE, replay, trace
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from sz1996_practice import digest

OUT = ROOT / "results/consensusrepair_2074_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
BR = ROOT / "results/basinreach_2061_20261129"
DA = ROOT / "results/deckanneal_2046_20261128"
PR = ROOT / "results/peelrepair_2058_20261129"
TOP = 24
NATIVE = BUILD / "cr2074-v1"
BASELINE = BUILD / "br2061-v1"
NAMESPACE = "step-2074/2026-11-29/cr2074-v1"
TAGS = ("en1", "en2", "fi1", "fi2")
SETTINGS = (4, 3, 15, 6)
PILOT_CAP = 600
SCREEN_CAP = 510
STAGE3_CAP = 800
W4_FAILURE = "W4 exact-count control generator ran out of its fixed completion attempts"


def setup():
    environment(WORK / "tmp")
    interruptible()


def directory(*parts):
    dest = WORK.joinpath(*parts)
    dest.mkdir(parents=True, exist_ok=True)
    return dest


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2074 measured awake cap")


def begin(stage, reserve=75):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(stage + "_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def command(argv, end, cwd=ROOT, **kwargs):
    check(end)
    free_disk()
    return subprocess.run(argv, cwd=cwd, check=True, timeout=min(90, end - awake()), **kwargs)


def git(end, *args):
    return command(["git", *args], end, capture_output=True, text=True).stdout


def from_pin(row):
    return read(ROOT / verify(row)["path"])


def models():
    return [ROOT / row["path"] for row in read(OUT / "STAGE0.json")["models"]]


def seed(*labels):
    label = "/".join(map(str, (NAMESPACE, *labels)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def scramble(truth, errors, *labels):
    rng = Random(seed(*labels, "scramble"))
    wrong = rng.sample(range(N), errors)
    source = wrong[:]
    while any(a == b for a, b in zip(wrong, source, strict=True)):
        rng.shuffle(source)
    deck = truth[:]
    for pos, src in zip(wrong, source, strict=True):
        deck[pos] = truth[src]
    assert wrong_count(deck, truth) == errors
    return deck


def wrong_count(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def task(case, arm, role, errors, deck, label, site=None, supplied=None):
    key = supplied if supplied is not None else case["key"]
    return dict(case=case, arm=arm, role=role, errors=errors, deck=deck,
                site=key["sites"][SPACE] if site is None else site, move=key["row"],
                reader_seed=seed(label, "reader"))


def wire(row, cap, end, settings=SETTINGS):
    glyphs, deck = row["case"]["glyphs"], row["deck"]
    assert list(map(len, glyphs)) == LENGTHS and sorted(deck) == list(range(N))
    parts = [[2, 1, row["reader_seed"], cap, end], deck, *([len(body), *body] for body in glyphs),
             [row["site"], 0], row["move"], [row["arm"], TOP]]
    if row["arm"] != "K":
        parts.append(settings)
    return "\n".join(" ".join(map(str, part)) for part in parts) + "\n"


def replace_deadline(blob, end, arm=None):
    lines = blob.splitlines()
    header = lines[0].split()
    header[4] = str(end)
    lines[0] = " ".join(header)
    if arm is not None:
        lines[-1] = f"{arm} {TOP}"
        lines.append("1 1 15 6")
    return "\n".join(lines) + "\n"


def build(end, baseline):
    for spec in baseline["sources"]:
        verify(spec)
    da = read(DA / "FREEZE.json")["build"]
    compiler = command(["clang++", "--version"], end, capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == da["compiler"]
    mirror = directory("rebuild")
    archived = mirror / da["binary"]["path"]
    archived.parent.mkdir(parents=True, exist_ok=True)
    (mirror / "scripts").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "scripts/da2046_v1.cpp", mirror / "scripts/da2046_v1.cpp")
    command(da["command"], end, cwd=mirror)
    exact = [verify(da["binary"], archived)]
    directory("build")
    pins = {Path(spec["path"]).name: spec for spec in baseline["inputs"]}
    for name in ("br2061_reader.cpp", "nd2059_fixed_scorer.hpp"):
        shutil.copyfile(ROOT / verify(pins[name])["path"], BUILD / name)
        exact.append(verify(pins[name], BUILD / name))
    commands = []
    flags = [*FLAGS, "-I", str(BUILD)]
    reader = BUILD / "br2061_reader.cpp"
    commands.append([*flags, str(reader), "-o", str(BASELINE)])
    command(commands[-1], end)
    exact.append(verify(baseline["program"], BASELINE))
    fixed = BUILD / "nd2059-score.dylib"
    nd = read(ROOT / "results/nearrepair_2059_20261129/STAGE0.json")
    original = next(row for row in nd["builds"]["task_builds"] if Path(row["path"]).name == fixed.name)
    assert original["sha256"] == pins[fixed.name]["sha256"]
    commands.append([*flags, "-dynamiclib", "-install_name", str(ROOT / original["path"]),
                     str(ROOT / "scripts/nd2059_score_api.cpp"), "-o", str(fixed)])
    command(commands[-1], end)
    exact.append(verify(pins[fixed.name], fixed))
    source = marked_replace(reader.read_text(), '#include "br2061_entry.hpp"',
                            '#include "br2061_entry.hpp"\n#include "cr2074_entry.hpp"')
    source = marked_replace(source, "#include <limits>", "#include <limits>\n#include <sstream>")
    source = marked_replace(source, "br_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                            "if (std::string_view(\"CTVHB\").find(arm) != std::string_view::npos)\n"
                            "                cr2074::packet_run(packet, key, seed, start, budget, deadline, arm, limit);\n"
                            "            else br_packet(packet, key, seed, start, budget, deadline, arm, limit);")
    entry = BUILD / "cr2074_reader.cpp"
    entry.write_text(source)
    commands.append([*flags, str(entry), "-o", str(NATIVE)])
    command(commands[-1], end)
    return dict(compiler=compiler, verified=exact, build=list(map(pin, (entry, NATIVE))),
                commands=[da["command"], *commands])


def solve(jobs, end):
    """Run at most two single-threaded native readers and reap just those readers."""
    running, results = {}, {}
    pending = iter(jobs.items())
    tables = list(map(str, models()))
    try:
        while True:
            for name, (proc, paths) in list(running.items()):
                pid, status, use = os.wait4(proc.pid, os.WNOHANG)
                if not pid:
                    continue
                proc.returncode = os.waitstatus_to_exitcode(status)
                del running[name]
                if proc.returncode:
                    check(end)
                    raise RuntimeError(f"{name} process failed: {paths['log'].read_text()}")
                results[name] = dict(returncode=proc.returncode, cpu_s=round(use.ru_utime + use.ru_stime, 6),
                                     **{kind: pin(path) for kind, path in paths.items()})
                print("reaped", name, results[name]["cpu_s"], flush=True)
            while len(running) < 2:
                item = next(pending, None)
                if item is None:
                    break
                name, (inp, binary) = item
                check(end)
                free_disk()
                paths = dict(input=inp, output=inp.with_suffix(".out"), log=inp.with_suffix(".log"))
                with inp.open("rb") as stdin, paths["output"].open("wb") as stdout, paths["log"].open("wb") as stderr:
                    proc = subprocess.Popen([str(binary), *tables], cwd=inp.parent,
                                            stdin=stdin, stdout=stdout, stderr=stderr)
                running[name] = proc, paths
            if not running:
                return results
            check(end + 5)
            time.sleep(.20)
    finally:
        for proc, _ in running.values():
            proc.kill()
            proc.wait()


def panel(stage, tasks, cap, end):
    solver, evaluator = (directory(stage.lower(), name) for name in ("solver", "evaluator"))
    inputs, jobs = {}, {}
    for name, row in tasks.items():
        ans, inp = evaluator / f"{name}.json", solver / f"{name}.in"
        write(ans, row)
        inp.write_text(wire(row, cap, end))
        inputs[name] = dict(answer=pin(ans), input=pin(inp))
        jobs[name] = inp, BASELINE if row["arm"] == "K" else NATIVE
    # Evaluator files are outside the solver working directory. The native
    # program has no answer reader and gets only the puzzle packet on stdin.
    checkpoint(stage + "_INPUTS", status="COMMITTED_BEFORE_RUN", inputs=inputs)
    results = solve(jobs, end)
    for name, result in results.items():
        assert result["input"] == inputs[name]["input"]
    checkpoint(stage + "_SEAL", status="SEALED_BEFORE_GRADING", outputs=results)
    return inputs, results


def output(job):
    return (ROOT / verify(job["output"])["path"]).read_text().splitlines()


def grading(stage, name, row, job):
    lines = output(job)
    site = next((int(line.split()[1]) for line in lines if line.startswith("chosen-site ")), row["site"])
    first = next(i for i, line in enumerate(lines) if line.startswith("basin "))
    selected = directory(stage.lower(), "grades") / f"{name}.selected"
    selected.write_text("\n".join(lines[first:]) + "\n")
    descent_start = row["deck"]
    trial_lines = lines[:first]
    if row["arm"] in ("B", "V"):
        screen = next(i for i, line in enumerate(lines) if line.startswith(f"site-score {site} "))
        descent_start = list(map(int, lines[screen + 1].split()[1:]))
        tested = lines.index(f"site-trial {site}")
        finished = next(i for i in range(tested + 1, first) if lines[i].startswith(f"site-final {site} "))
        trial_lines = lines[tested + 1:finished]
    if row["arm"] != "T":
        best_restarts = [line for line in trial_lines if line.startswith("best-deck ")]
        if best_restarts:
            descent_start = list(map(int, best_restarts[-1].split()[1:]))
    spec = row | dict(site=site, deck=descent_start)
    report, deck, certificate = grade(spec, job | dict(output=pin(selected), answer_sha256=digest(spec)))
    if certificate:
        assert replay(certificate["key"], certificate["plain"], row["case"]["glyphs"]) == LENGTHS
    graded = directory(stage.lower(), "grades") / f"{name}.json"
    write(graded, dict(final_deck=deck, certificate=certificate))
    report.update(site=site, final_deck=pin(graded))
    if row["case"].get("plain") is not None:
        truth = row["case"]["key"]["physical"]
        report["initial_wrong"] = wrong_count(row["deck"], truth)
        report["round_wrong"] = [wrong_count(list(map(int, line.split()[1:])), truth)
                                 for line in trial_lines if line.startswith("leader-deck ")]
        report["round_best_wrong"] = [wrong_count(list(map(int, line.split()[1:])), truth)
                                      for line in trial_lines if line.startswith("best-deck ")]
        report["restart_wrong"] = [wrong_count(list(map(int, line.split()[1:])), truth)
                                    for line in trial_lines if line.startswith("restart-deck ")]
    return report
