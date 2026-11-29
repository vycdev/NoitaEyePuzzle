"""Run, seal and grade the whole-message deck basin benchmark."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import os
from pathlib import Path
from random import Random
import subprocess
import sys
import time

from br2061_build import (BUILD, HISTORY, OUT, PR, PROGRAM, ROOT, WORK, WORKERS, awake, begin,
                         build, check, checkpoint, command, environment, models, pin, read,
                         toy, utc, verify, write)

environment(WORK / "tmp")

from br2061_grade import grade, literal, native_score, output_lines
from dr2012_model import LENGTHS, MIN_CORRECT, N, SPACE, shuffle_control, w4_control
from pl1988_model import Sheets
from pr2058_frames import generate
from sz1996_practice import digest

SEEDS = "step-2061/2026-11-29/br2061-v1"
CAP = 600
EXT_CAP = 1200
ARMS = ("L", "K")
RUNGS = (("scrambled", 24), ("paired", 48))
TAGS = ("en1", "en2", "fi1", "fi2")
SIZES = {"pilot": ((10, 13, 12, 14), (11, 14, 10, 12)),
         "stage2": ((11, 14, 10, 13), (14, 11, 13, 12))}
RETAINED_STALLS = ("paired-48-en1", "paired-48-fi1", "scramble-16-fi1")
W4_ATTEMPTS = 4
SWAPS = N * (N - 1) // 2
PR_PROTOCOL = read(PR / "PROTOCOL.json")


def seed(*parts):
    label = "/".join(map(str, (SEEDS, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def stage_path(stage, group):
    path = WORK / stage.lower() / group
    path.mkdir(parents=True, exist_ok=True)
    return path


def corruption(truth, label, role, errors):
    rng = Random(seed(label, role, "corruption"))
    deck = truth[:]
    if role == "random":
        return rng.sample(range(N), N)
    wrong = rng.sample(range(N), errors)
    if role == "paired":
        source = [wrong[i ^ 1] for i in range(errors)]
    else:
        assert role == "scrambled"
        source = wrong[:]
        while any(a == b for a, b in zip(wrong, source, strict=True)):
            rng.shuffle(source)
    for a, b in zip(wrong, source, strict=True):
        deck[a] = truth[b]
    assert sum(a != b for a, b in zip(deck, truth, strict=True)) == errors
    return deck


def spec(case, arm, label, role, errors, deck=None, site=None, supplied=None):
    key = case["key"] if supplied is None else supplied
    return dict(case=case, arm=arm, role=role, errors=errors, move=key["row"],
                site=key["sites"][SPACE] if site is None else site,
                deck=key["physical"] if deck is None else deck, reader_seed=seed(label, "reader"))


def wire(task, end, top, cap):
    glyphs, deck = task["case"]["glyphs"], task["deck"]
    assert list(map(len, glyphs)) == LENGTHS and sorted(deck) == list(range(N))
    parts = [[2, 1, task["reader_seed"], cap, end], deck, *([len(row), *row] for row in glyphs),
             [task["site"], 0], task["move"], [task["arm"], top]]
    return "\n".join(" ".join(map(str, row)) for row in parts) + "\n"


def retained():
    seal = read(HISTORY / "STAGE3_SEAL.json")["jobs"]
    manifest = {x["path"]: x for x in read(HISTORY / "RETAINED.json")["files"]}
    rows = {}
    for name in RETAINED_STALLS:
        path = HISTORY / f"generated/stage3/evaluator/{name}.json"
        ans = verify(manifest[str(path.relative_to(ROOT))])
        job = seal[name]
        file = read(path)
        assert digest(file["spec"]) == job["answer_sha256"]
        line, = [line for line in (ROOT / verify(job["output"])["path"]).read_text().splitlines()
                 if line.startswith("deck ")]
        deck = list(map(int, line.split()[1:]))
        assert deck == file["final_deck"]
        rows[name] = dict(case=file["spec"]["case"], deck=deck, answer=ans, sealed_output=job["output"])
    return rows


def old_control():
    path = HISTORY / "generated/stage2/evaluator/en1-e16.json"
    pin_ = next(r for r in read(HISTORY / "RETAINED.json")["files"] if ROOT / r["path"] == path)
    verify(pin_)
    row = read(path)["spec"]
    assert digest(row) == read(HISTORY / "STAGE2_SEAL.json")["jobs"]["en1-e16"]["answer_sha256"]
    return row["case"]


def true_score(case):
    key, glyphs = case["key"], case["glyphs"]
    physical, move, site = key["physical"], key["row"], key["sites"][SPACE]
    assert native_score(glyphs, physical, move, site) == literal(glyphs, physical, move, site)[0] == 0
    return 0


def ledger(end):
    patterns = r"basin reach|kick.and.descend|nearrepair|whole.message .*lookahead|DECKANNEAL"
    proc = subprocess.run(["rg", "-ni", patterns, "notes/IDEAS.md", "data/research-map.json"],
                          cwd=ROOT, capture_output=True, text=True, timeout=min(30, end - awake()))
    assert proc.returncode in (0, 1)
    return [line.split(":", 2)[:2] for line in proc.stdout.splitlines()]


def stage0(end):
    cached = read(WORK / "stage0_build_toy.json")
    if cached is None:
        start = os.times()
        info, toys = build(end), toy(end)
        finish = os.times()
        cached = dict(build=info, toys=toys, toy_cpu_s=round(
            finish.children_user + finish.children_system - start.children_user - start.children_system
            - info["cpu_s"], 3))
    # The price uses only the three prior stalls and an independent random start
    # drawn from their sheet, before any new development draw.
    old = retained()
    assert all(true_score(row["case"]) == 0 for row in old.values())
    control = old_control()
    assert true_score(control) == 0
    pricing_tasks = {name: spec(row["case"], "Q", name, "price", 0, row["deck"])
                     for name, row in old.items()}
    pricing_tasks["random"] = spec(control, "Q", "random", "price", 0,
                                   corruption(control["key"]["physical"], "price", "random", 0))
    prices = {}
    model_paths = list(map(str, models()))
    pricing_dir = stage_path("stage0", "prices")
    for top in (24, 22, 20, 18, 16):
        trials = {}
        for name, task in pricing_tasks.items():
            result = command([str(PROGRAM), *model_paths], end, input=wire(task, end, top, 20),
                             capture_output=True, text=True)
            kind, votes, look, trials_count, score, cap = result.stdout.split()
            assert kind == "price" and cap == "0"
            pairs = top * (top - 1) // 2
            assert int(trials_count) == pairs * (pairs - 1) // 2 + top * (top - 1) * (top - 2) // 3
            (pricing_dir / f"{top}-{name}.out").write_text(result.stdout)
            trials[name] = dict(vote_cpu_s=float(votes), lookahead_cpu_s=float(look), trials=int(trials_count),
                                minimum=int(score))
        prices[str(top)] = trials
        if max(row["vote_cpu_s"] + row["lookahead_cpu_s"] for row in trials.values()) <= 2.0:
            break
    else:
        raise ValueError("No priced lookahead met the Stage 0 CPU target")
    path = ROOT / "scripts/nd2059_descent.hpp"
    return checkpoint("STAGE0", status="PASS", **cached, top=top, price=prices, frozen_descent=pin(path),
                      planted_zero_checks=4, ledger_locations=ledger(end),
                      retained={name: {k: row[k] for k in ("answer", "sealed_output")}
                                for name, row in old.items()},
                      model_tables=list(map(pin, models())))


def solve(directory, packets, end):
    """Reap at most two owned single-threaded native workers and retain their usage."""
    jobs, running = {}, {}
    pending = iter(packets.items())
    omitted = []
    model_paths = list(map(str, models()))
    try:
        while True:
            for name, (proc, files) in list(running.items()):
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    del running[name]
                    jobs[name] = dict(returncode=proc.returncode,
                                      cpu_s=round(usage.ru_utime + usage.ru_stime, 6),
                                      **{tag: pin(path) for tag, path in files.items()})
                    print("reaped", directory.parent.name, name, jobs[name]["cpu_s"], flush=True)
            while len(running) < WORKERS:
                item = next(pending, None)
                if item is None:
                    break
                name, packet = item
                if awake() >= end:
                    omitted.append(name)
                    continue
                files = {kind: directory / f"{name}.{suffix}" for kind, suffix in
                         (("input", "in"), ("output", "out"), ("log", "log"))}
                files["input"].write_text(packet)
                with files["input"].open("rb") as stdin, files["output"].open("wb") as stdout, \
                        files["log"].open("wb") as stderr:
                    proc = subprocess.Popen([str(PROGRAM), *model_paths], cwd=directory,
                                            stdin=stdin, stdout=stdout, stderr=stderr)
                running[name] = proc, files
            if not running:
                return dict(sorted(jobs.items())), omitted
            check(end + 20)
            time.sleep(0.25)
    finally:
        for proc, _ in running.values():
            proc.kill()
            proc.wait()


def panel(stage, tasks, end, cap, top, extra=None):
    answers = stage_path(stage, "answers")
    packets = {}
    commitments = {}
    for name, task in tasks.items():
        path = answers / f"{name}.json"
        write(path, task)
        packet = wire(task, end, top, cap)
        packets[name] = packet
        commitments[name] = dict(packet_sha256=sha256(packet.encode()).hexdigest(),
                                 answer_sha256=digest(task), evaluator_input=pin(path))
    checkpoint(f"{stage}_INPUTS", status="COMMITTED_BEFORE_RUN", jobs=commitments, **(extra or {}))
    jobs, omitted = solve(stage_path(stage, "solver"), packets, end)
    for name, job in jobs.items():
        commit = commitments[name]
        assert job["input"]["sha256"] == commit["packet_sha256"]
        job["answer_sha256"] = commit["answer_sha256"]
    checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", jobs=jobs, omitted=omitted)

    rows = {}
    graded = stage_path(stage, "graded")
    for name, job in jobs.items():
        task = read(ROOT / verify(commitments[name]["evaluator_input"])["path"])
        row, deck, certificate = grade(task, job)
        row["full_run"] = not row["capped"] or job["cpu_s"] >= cap - 0.05
        write(graded / f"{name}.json", dict(final_deck=deck, certificate=certificate))
        rows[name] = row
    return rows, omitted


def summary(rows):
    rows = list(rows)
    return dict(n=len(rows), reads=sum(row["exact_read"] for row in rows),
                identical=sum(row["exact_text"] for row in rows), legal=sum(row["legal_key"] for row in rows),
                cpu_s=round(sum(row["cpu_s"] for row in rows), 6))


def factory(additional=()):
    framing = next(row for row in PR_PROTOCOL["inputs"] if row["path"].endswith("/framing.json"))
    ref = read(ROOT / verify(framing)["path"])
    known = set(ref["known_fragments"])
    # Include already-used source windows from the pinned 2058 and 2059 runs.
    for path in (PR / "generated/stage2/fragments.json",
                 *(HISTORY / f"generated/{stage}/fragments.json" for stage in ("stage1", "stage2", "stage3")),
                 *additional):
        fragments = read(path)
        if fragments is not None:
            known.update(fragments)
    return Sheets(ref["frame"], known)


def draw(pool, stage, label, tag, size, end):
    book = PR_PROTOCOL["books"][tag]
    verify(book["raw"])
    case = generate(pool, book, ROOT, f"{SEEDS}/{stage}/{label}/{tag}", size, lambda: check(end))
    true_score(case)
    return case


def source_manifest():
    paths = {Path(module.__file__).resolve() for module in tuple(sys.modules.values())
             if getattr(module, "__file__", None)}
    python = {path for path in paths if path.parent == ROOT / "scripts"}
    history = read(HISTORY / "PROTOCOL.json")
    native = {ROOT / r["path"] for section in ("task_sources", "inherited_sources") for r in history[section]
              if Path(r["path"]).suffix in (".h", ".hpp", ".cpp") and Path(r["path"]).parts[0] == "scripts"}
    native.update(ROOT / "scripts" / name for name in ("br2061_entry.hpp", "br2061_escape.hpp", "br2061_toy.cpp"))
    return [pin(path) for path in sorted(python | native)]


def plants(pool, stage, tasks, arms, end):
    cases = {}
    for (role, errors), sizes in zip(RUNGS, SIZES[stage], strict=True):
        for tag, size in zip(TAGS, sizes, strict=True):
            name = f"{role}-{errors}-{tag}"
            case = draw(pool, stage, name, tag, size, end)
            cases[name] = case
            deck = corruption(case["key"]["physical"], f"{stage}/{name}", role, errors)
            for arm in arms:
                label = f"{arm}-{name}" if len(arms) > 1 else name
                tasks[label] = spec(case, arm, f"{stage}/{name}", role, errors, deck)
    return cases


def metrics(rows):
    return {f"{role}-{errors}": summary(row for row in rows if (row["role"], row["errors"]) == (role, errors))
            for role, errors in RUNGS}


def pilot(end, top):
    tasks = {}
    pool = factory()
    cases = plants(pool, "pilot", tasks, ARMS, end)
    for name, row in retained().items():
        for arm in ARMS:
            task = spec(row["case"], arm, f"pilot/retained-{name}", "retained", 0, row["deck"])
            tasks[f"{arm}-retained-{name}"] = task
    fragments = WORK / "pilot/fragments.json"
    fragments.parent.mkdir(parents=True, exist_ok=True)
    write(fragments, sorted(pool.known_fragments))
    rows, omitted = panel("PILOT", tasks, end, CAP, top, dict(planted_zero_checks=len(cases)))
    arms = {}
    for arm in ARMS:
        own = [row for row in rows.values() if row["arm"] == arm]
        dev = [row for row in own if row["role"] != "retained"]
        arms[arm] = dict(rungs=metrics(dev), dev=summary(dev), all=summary(own),
                         retained=summary(row for row in own if row["role"] == "retained"))
    complete = not omitted and len(rows) == len(tasks) and all(r["full_run"] for r in rows.values())
    chosen = min(ARMS, key=lambda a: (-arms[a]["dev"]["reads"], arms[a]["dev"]["cpu_s"], a))
    passed = complete and arms[chosen]["dev"]["reads"] >= 5
    checkpoint("PILOT", status="PASS" if passed else "PILOT_FAIL" if complete else "AWAKE_CAP",
               selected=chosen if passed else None, arms=arms, rows=rows, omitted=omitted, top=top,
               selection="Count the eight new development reads first, then compare their total CPU; exact tie L.",
               cpu_s=summary(rows.values())["cpu_s"], fragments=pin(fragments),
               planted_zero_checks=len(cases), sources=source_manifest(), program=pin(PROGRAM))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "pilot"))
    args = parser.parse_args()
    stage = args.stage.upper()
    end = begin(stage)
    try:
        if args.stage == "stage0":
            stage0(end)
        else:
            receipt = read(OUT / "STAGE0.json")
            assert receipt["status"] == "PASS"
            for row in receipt["build"]["escape_builds"]:
                verify(row)
            pilot(end, receipt["top"])
    except Exception as exc:
        checkpoint(stage, status="INTERRUPTED" if isinstance(exc, TimeoutError) else "ERROR", detail=str(exc))
        raise


if __name__ == "__main__":
    main()
