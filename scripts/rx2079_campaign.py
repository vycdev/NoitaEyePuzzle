"""Freeze and run the Separator crossover pilot and its conditional sealed panels."""

import argparse
from hashlib import sha256
from itertools import pairwise
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
import time

from br2061_grade import grade, literal
from dr2012_model import MIN_CORRECT, encrypt, legal, make_key, replay, shuffle_control, support, w4_control
from pl1988_model import Sheets
from pr2058_frames import generate
from rx2079_common import (BASELINE, BR, CAP, ERRORS, EXACT_CYCLES, FROZEN_BR, LENGTHS, N, NAMESPACE,
                           OUT, PROGRAM, ROOT, SITE_FREEZE, SIZES, SLICE, SPACE, SW, TAGS, TOP, WORK,
                           POPULATION, awake, begin, check, checkpoint, dev_pins, directory, git, load,
                           pin, read, scramble, seed, setup, verify, wire, write)
from rx2079_site import search as site_search, seed as site_seed, wire as site_wire
from sz1996_practice import digest
from ws1993_cases import separator_key

EXT_CAP = 900
SITE_SLICE = 6.5
SITE_TOP = 3
W4_FAILURE = "W4 exact-count control generator ran out of its fixed completion attempts"


def freeze(end):
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    site_plan = read(SW / "PROTOCOL.json")
    assert site_plan["extension"]["site_slice"] == SITE_SLICE
    assert site_plan["knobs"]["top_k"] == SITE_TOP
    assert git(end, "show", f"{SITE_FREEZE}:{(SW / 'PROTOCOL.json').relative_to(ROOT)}") == (
        SW / "PROTOCOL.json").read_text().strip()
    for name in ("sw2075_solver.py", "sw2075_setup.py", "sw2075_panel.py"):
        frozen = git(end, "show", f"{SITE_FREEZE}:scripts/{name}")
        assert frozen == (ROOT / "scripts" / name).read_text().strip()
    original = (ROOT / "scripts/sw2075_solver.py").read_text()
    adapter = (ROOT / "scripts/rx2079_site.py").read_text()
    assert original[original.index("@dataclass"):original.index("def launch(")].rstrip() in adapter

    inputs = site_plan["inputs"]
    pins = [*stage0["build"]["verified"], *stage0["build"]["products"], *stage0["build"]["tables"],
            *dev_pins().values(), inputs["framing"], *inputs["fragments"],
            *(book["raw"] for book in inputs["books"].values())]
    # Suppress already-used sources from both owner-allowlisted cohorts.
    for base, stages in ((BR, ("pilot",)), (SW, ("stage2", "stage3"))):
        for stage in stages:
            file = base / "generated" / stage / "fragments.json"
            if file.is_file():
                inputs["fragments"].append(pin(file))
                pins.append(pin(file))
    for row in pins:
        verify(row)
    scripts = ROOT / "scripts"
    inherited = {Path(module.__file__).resolve() for module in tuple(sys.modules.values())
                 if getattr(module, "__file__", None)}
    sources = sorted(set(scripts.glob("rx2079_*")) |
                     {path for path in inherited if path.parent == scripts} |
                     {ROOT / row["path"] for row in read(BR / "FREEZE.json")["sources"]})
    checkpoint("PROTOCOL", status="FROZEN", version="rx2079-v1", freeze_commit=None,
               baseline_commit=BASELINE, site_freeze=SITE_FREEZE, seed_namespace=NAMESPACE,
               seed_rule="SHA-256 of slash-delimited namespace and labels, first eight bytes little-endian",
               population=POPULATION, restart_slice_cpu_s=SLICE, cpu_s_per_sheet=CAP,
               native_top=TOP, workers=2, exact_cycle_limit=EXACT_CYCLES,
               selection="Eight initial independent K runs. Then choose two distinct population members "
                         "uniformly. Enumerate all proper mixtures through 10 cycles. For larger splits "
                         "test all one-cycle switches from each parent, then sweep the cycles once in "
                         "position order from each best switch, keeping strict reductions. Among "
                         "evaluated children use minimum (S, deck). If no proper mixture exists, return "
                         "to the supplied deck for that slice.",
               replacement="Fill vacant slots with distinct decks. Once full, replace the first "
                           "highest-S member only with a strictly lower-S nonduplicate. Keep earliest "
                           "best endpoint on score ties.",
               baseline="Independent 12 CPU s restarts of the frozen br2061-v1 K entry on the supplied "
                        "deck. Both arms share the seed stream; crossover uses a separate parent RNG.",
               pilot=dict(labels=list(dev_pins()), new_scrambled_cards=ERRORS,
                          supplied=["glyphs", "deck", "move", "site"], known_letters=0,
                          criterion="At least 4 of 6 literally exact texts and at least two more than "
                                    "the baseline. A full named key must independently re-encrypt all "
                                    "nine bodies. Report the 98% certificate rate separately."),
               gate=dict(name="P22", sizes=dict(zip(TAGS, SIZES, strict=True)),
                         scrambled_cards=ERRORS, minimum_correct=MIN_CORRECT, required=3,
                         controls="From the first parent supporting a synthetic W4 exact-histogram "
                                  "draw (four attempts per parent), use W4, its no-double glyph "
                                  "shuffle, and the same plaintext encrypted by an independent legal "
                                  "same-size key with a different move. Supply the parent's move, "
                                  "site and 64-scrambled reset for all three. Every control must "
                                  "remain without a legal full replay.",
                         success="At least 3 of 4 owner-certified reads with >=98% characters and "
                                 "each remaining difference in a legal exact nine-body re-encryption. "
                                 "All three controls remain keyless."),
               stage3=dict(total_cpu_s=2 * EXT_CAP, cpu_s_each=EXT_CAP, site_slice=SITE_SLICE,
                           top_k=SITE_TOP, rule="Two fresh sheets. Uniform start with site supplied. "
                           "64 wrong cards with site withheld, frozen A site sweep and ranked "
                           "finisher allocation with rx2079-v1 in place of K."),
               sealing="Commit packet and evaluator hashes before starting native workers. Solver "
                       "input files contain only packet fields. Seal all raw outputs before grading "
                       "any sheet, including Stage 3. Retain in separate stage-local folders.",
               sources=list(map(pin, sources)), runtime_pins=pins, inputs=inputs,
               tables=stage0["build"]["tables"], stage0=pin(OUT / "STAGE0.json"))


def frozen(end, bind=False):
    path = OUT / "PROTOCOL.json"
    rel = path.relative_to(ROOT)
    plan = read(path)
    if bind:
        revision = git(end, "log", "-1", "--format=%H", "--", str(rel))
        assert plan["freeze_commit"] is None and revision
    else:
        revision = plan["freeze_commit"]
    original = json.loads(git(end, "show", f"{revision}:{rel}"))
    assert original == (plan | {"freeze_commit": None})
    for row in [*plan["sources"], *plan["runtime_pins"], plan["stage0"]]:
        verify(row)
    if bind:
        plan["freeze_commit"] = revision
        write(path, plan)
    return plan


def make_task(case, label, role, deck=None, supplied=None):
    key = case["key"] if supplied is None else supplied
    start = scramble(key["physical"], label) if deck is None else deck
    return dict(case=case, role=role, errors=ERRORS if role != "uniform" else N,
                deck=start, move=key["row"], site=key["sites"][SPACE],
                reader_seed=seed(label, "reader"))


def input_only(task):
    return dict(glyphs=task["case"]["glyphs"], **{k: task[k] for k in ("deck", "move", "site")})


def command_for(folder, payload, program, tables, end):
    check(end)
    folder.mkdir(parents=True, exist_ok=True)
    input_file, output, log = (folder / name for name in ("packet.in", "solver.out", "solver.log"))
    input_file.write_text(payload)
    with input_file.open("rb") as stdin, output.open("wb") as stdout, log.open("wb") as stderr:
        proc = subprocess.Popen([str(program), *(str(ROOT / r["path"]) for r in tables)],
                                stdin=stdin, stdout=stdout, stderr=stderr, cwd=folder)
    return proc, input_file, output, log


def endpoint_status(output):
    lines = output.read_text().splitlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("basin "))
    marker, *values = lines[at + 1].split()
    assert marker == "final"
    score, depth, capped = map(int, values)
    deck = list(map(int, lines[at + 2].split()[1:]))
    assert lines[at + 2].startswith("deck ") and sorted(deck) == list(range(N))
    return dict(score=score, depth=depth, capped=bool(capped)), deck, lines, at


def harvest(active, request):
    proc, inp, output, log = active
    pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
    if not pid:
        return None
    proc.returncode = os.waitstatus_to_exitcode(status)
    if proc.returncode:
        raise RuntimeError(f"{inp.parent.name} native reader returned {proc.returncode}: {log.read_text()}")
    cpu_s = usage.ru_utime + usage.ru_stime
    info, deck, lines, at = endpoint_status(output)
    graded_output = inp.parent / "endpoint.out"
    graded_output.write_text("\n".join(lines[at:]) + "\n")
    reader_end = next((line.split() for line in lines if line.startswith("rx-end ")), None)
    if reader_end is not None:
        assert not int(reader_end[2]), f"Awake cap reached for {inp.parent.name}"
        assert info["score"] == 0 or float(reader_end[1]) >= request["cap"] - 0.05
    row = dict(**info, returncode=0, cpu_s=round(cpu_s, 6), cap=request["cap"],
               arm=request["arm"], site=request["site"], input=pin(inp), raw_output=pin(output),
               output=pin(graded_output), log=pin(log))
    return row, deck


def single(folder, request, plan, end):
    program = PROGRAM if request["arm"] in ("X", "I") else FROZEN_BR
    result = yield command_for(folder, request["payload"], program, plan["tables"], end), request
    return result[0]


def site_trials(folder, packet, label, plan, end):
    steps = site_search(packet, EXT_CAP, SITE_SLICE, SITE_TOP)
    trial = next(steps)
    while True:
        applied = "X" if trial.arm == "K" else trial.arm
        raw = site_wire(packet, label, trial, end, TOP)
        reader_seed = site_seed(label, trial.site, trial.arm, "reader")
        payload = wire(packet | dict(site=trial.site, deck=trial.deck), applied, reader_seed,
                       trial.cap, end)
        assert raw == payload.removesuffix(f"{applied} {TOP}\n") + f"{trial.arm} {TOP}\n"
        request = dict(arm=applied, site=trial.site, cap=trial.cap, payload=payload)
        program = PROGRAM if applied == "X" else FROZEN_BR
        active = command_for(folder / f"{applied}-{trial.site:02d}", payload, program, plan["tables"], end)
        job, deck = yield active, request
        try:
            trial = steps.send((job | {"arm": trial.arm}, deck))
        except StopIteration as stop:
            result = stop.value
            assert result["cpu_s"] <= EXT_CAP
            return result


def workers(name, generators, end):
    pending = iter(generators.items())
    running, results = {}, {}
    try:
        while True:
            while len(running) < 2 and (entry := next(pending, None)) is not None:
                label, step = entry
                running[label] = step, next(step)
            if not running:
                break
            check(end)
            for label, (step, (active, request)) in tuple(running.items()):
                outcome = harvest(active, request)
                if outcome is None:
                    continue
                del running[label]
                try:
                    running[label] = step, step.send(outcome)
                except StopIteration as stop:
                    results[label] = stop.value
                    checkpoint(f"{name}_PROGRESS", status="RUNNING", jobs=results,
                               remaining=len(generators) - len(results))
            if running:
                time.sleep(0.8)
    except BaseException as exc:
        checkpoint(f"{name}_PROGRESS", status="INTERRUPTED", jobs=results,
                   pending=sorted(set(generators) - results.keys()), detail=repr(exc))
        raise
    finally:
        for _, ((proc, *_files), _) in running.values():
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    return results


def trajectory(job, truth):
    lines = (ROOT / verify(job["raw_output"])["path"]).read_text().splitlines()
    wrong = lambda deck: sum(a != b for a, b in zip(deck, truth, strict=True))
    fields = ("round", "phase", "cpu_s", "parent_a", "parent_b", "cycles", "evaluations",
              "pre_descent_score", "trial_score", "admitted", "population", "invariant_positions",
              "total_pairwise_distance", "population_pairs", "best_score", "slice_cpu_s")
    rows = []
    for i, line in enumerate(lines):
        if not line.startswith("trial "):
            continue
        values = line.split()[1:]
        row = dict(zip(fields, values, strict=True))
        for key in row.keys() - {"phase"}:
            row[key] = float(row[key]) if key.endswith("cpu_s") else int(row[key])
        marker, *deck = lines[i + 1].split()
        assert marker == "leader-deck"
        row["best_wrong"] = wrong(list(map(int, deck)))
        rows.append(row)
    initial, original_deck = lines[:2]
    assert original_deck.startswith("leader-deck ")
    return rows, dict(cpu_s=0, best_score=int(initial.split()[2]),
                      best_wrong=wrong(list(map(int, original_deck.split()[1:]))))


def grade_endpoint(task, job, folder):
    lines = (ROOT / verify(job["raw_output"])["path"]).read_text().splitlines()
    start = next((line for line in lines if line.startswith("winner-start ")), None)
    solver_task = task | {"arm": job["arm"], "site": job["site"]}
    if start is not None:
        solver_task["deck"] = list(map(int, start.split()[1:]))
    solver_job = job | {"answer_sha256": digest(solver_task)}
    row, deck, certificate = grade(solver_task, solver_job)
    del row["cpu_split"]  # Native breakdown covers only the winning slice.
    row["initial_wrong"] = sum(a != b for a, b in zip(task["deck"], task["case"]["key"]["physical"],
                                                      strict=True))
    write(folder / "final.json", dict(final_deck=deck, certificate=certificate))
    series = None
    if start is not None:
        points, initial = trajectory(job, task["case"]["key"]["physical"])
        row["winner_start_score"] = row["initial_score"]
        row["initial_score"] = initial["best_score"]
        if task["case"].get("plain") is None:
            initial.pop("best_wrong")
            for point in points:
                point.pop("best_wrong")
            row.pop("initial_wrong")
        assert points and points[-1]["best_score"] == row["final_score"]
        mixed = [p for p in points if p["phase"] == "cross"]
        stats = dict(mixed=len(mixed), pre_descent_wins=sum(
            p["pre_descent_score"] < min(p["parent_a"], p["parent_b"]) for p in mixed),
            after_descent_wins=sum(p["trial_score"] < min(p["parent_a"], p["parent_b"]) for p in mixed),
            fallback=sum(p["phase"] == "fallback" for p in points), slices=len(points))
        populations = [p for p in points if p["population_pairs"]]
        if populations:
            stats["diversity"] = []
            for p in (populations[min(POPULATION - 2, len(populations) - 1)], populations[-1]):
                stats["diversity"].append({k: p[k] for k in ("round", "cpu_s", "invariant_positions",
                                                             "population")} | {
                    "mean_pairwise_distance": round(p["total_pairwise_distance"] / p["population_pairs"], 3)})
        write(folder / "trajectory.json", dict(initial=initial, rounds=points))
        series = pin(folder / "trajectory.json")
        row.update(stats)
    return row | dict(final_deck=pin(folder / "final.json"), trajectory=series)


def panel(name, tasks, plan, end, site_label=None, cap=CAP, **meta):
    eval_dir = directory(name.lower(), "evaluator")
    solver = directory(name.lower(), "solver")
    generators, commitments = {}, {}
    for label, task in tasks.items():
        folder = solver / label
        answer = eval_dir / f"{label}.json"
        write(answer, task)
        packet = input_only(task)
        arm = task.get("arm", "X")
        if label == site_label:
            packet.pop("site")
            folder.mkdir(parents=True, exist_ok=True)
            public = folder / "public.json"
            write(public, packet)
            packet_hash = pin(public)["sha256"]
            step = site_trials(folder, packet, label, plan, end)
        else:
            request = dict(arm=arm, site=packet["site"], cap=cap,
                           payload=wire(packet, arm, task["reader_seed"], cap, end))
            packet_hash = sha256(request["payload"].encode()).hexdigest()
            step = single(folder, request, plan, end)
        commitments[label] = dict(packet_sha256=packet_hash, answer=pin(answer),
                                  answer_sha256=digest(task))
        generators[label] = step
    checkpoint(f"{name}_INPUTS", status="COMMITTED_BEFORE_RUN",
               freeze_commit=plan["freeze_commit"], jobs=commitments, **meta)
    # Native worker commands carry only the input packet. The evaluator files
    # are first reopened for grading after the all-output seal below.
    jobs = workers(name, generators, end)
    for label, job in jobs.items():
        if label != site_label:
            assert job["input"]["sha256"] == commitments[label]["packet_sha256"]
        job["answer_sha256"] = commitments[label]["answer_sha256"]
    seal = checkpoint(f"{name}_SEAL", status="SEALED_BEFORE_GRADING", jobs=jobs)
    assert len(seal["jobs"]) == len(tasks)
    rows = {}
    for label, job in jobs.items():
        check(end)
        task = load(commitments[label]["answer"])
        assert digest(task) == job["answer_sha256"]
        folder = directory(name.lower(), "graded", label)
        chosen = job["selected"] if label == site_label else job
        if label == site_label:
            assert chosen is not None
        row = grade_endpoint(task, chosen, folder)
        if label == site_label:
            row.update(cpu_s=job["cpu_s"], selected_site=chosen["site"], true_site=task["site"],
                       legal_sites=job["legal_count"], true_site_rank=1 + job["rank"].index(task["site"]))
        rows[label] = row
    return rows


def pilot(plan, end):
    tasks = {}
    for label, source in dev_pins().items():
        case = load(source)["case"]
        assert 8 <= support(case["key"]) <= 16
        task = make_task(case, f"pilot/{label}", "practice")
        for arm in ("X", "I"):
            tasks[f"{label}-{arm}"] = task | {"arm": arm}
    rows = panel("STAGE1", tasks, plan, end)
    arms = {}
    for arm in ("X", "I"):
        group = [row for name, row in rows.items() if name.endswith(f"-{arm}")]
        arms[arm] = dict(exact=sum(r["exact_text"] for r in group),
                         certified_98=sum(r["exact_read"] for r in group),
                         cpu_s=round(sum(r["cpu_s"] for r in group), 6), sheets=len(group))
    passed = arms["X"]["exact"] >= 4 and arms["X"]["exact"] - arms["I"]["exact"] >= 2
    cross = [row for row in rows.values() if row["arm"] == "X"]
    return checkpoint("STAGE1", status="PASS" if passed else "PILOT_FAIL", rows=rows,
                      arms=arms, cpu_s=round(sum(a["cpu_s"] for a in arms.values()), 6),
                      crossover=dict(mixed=sum(r["mixed"] for r in cross),
                                     pre_descent_wins=sum(r["pre_descent_wins"] for r in cross),
                                     after_descent_wins=sum(r["after_descent_wins"] for r in cross),
                                     fallback=sum(r["fallback"] for r in cross)))


def pool_for(plan, additional=()):
    inputs = plan["inputs"]
    frame = load(inputs["framing"])
    known = set(frame["known_fragments"]) | set(additional)
    for spec in inputs["fragments"]:
        known.update(load(spec))
    return Sheets(frame["frame"], known)


def draw(pool, plan, tag, size, label, end):
    case = generate(pool, plan["inputs"]["books"][tag], ROOT, f"{NAMESPACE}/{label}/{tag}",
                    size, lambda: check(end))
    key = case["key"]
    assert support(key) == size and all(a != b for body in case["glyphs"] for a, b in pairwise(body))
    assert replay(key, case["plain"], case["glyphs"]) == LENGTHS
    assert literal(case["glyphs"], key["physical"], key["row"], key["sites"][SPACE])[0] == 0
    return case


def controls(tasks, end):
    misses = []
    for label, parent_task in tasks.items():
        parent = parent_task["case"]
        for attempt in range(4):
            try:
                w4 = w4_control(parent, seed("P22", "W4", label, attempt), lambda: check(end))
                break
            except RuntimeError as exc:
                if str(exc) != W4_FAILURE:
                    raise
                misses.append([label, attempt])
        else:
            continue
        break
    else:
        raise RuntimeError("The frozen W4 attempts exhausted across all four parents")
    key = parent["key"]
    shuffled = shuffle_control(parent, seed("P22", label, "shuffle"))
    for attempt in range(128):
        check(end)
        deck, rows, bank = separator_key(seed("P22", "random-key", attempt, "bank"),
                                         seed("P22", "random-key", attempt, "move"), support(key))
        candidate = make_key(deck, 1, bank, rows[SPACE])
        if legal(candidate) and candidate["row"] != key["row"]:
            glyphs = encrypt(candidate, parent["plain"])
            assert glyphs != parent["glyphs"] and replay(candidate, parent["plain"], glyphs) == LENGTHS
            assert all(a != b for body in glyphs for a, b in pairwise(body))
            break
    else:
        raise RuntimeError("Independent control key draws exhausted")
    random_key = dict(glyphs=glyphs, key=key, generation_key=candidate, generation_attempt=attempt)
    for tag, case in (("W4", w4), ("shuffle", shuffled), ("random-key", random_key)):
        tasks[tag] = make_task(case, f"P22/{tag}", tag, parent_task["deck"], key)
    return label, misses


def gate(plan, end):
    pool = pool_for(plan)
    tasks = {tag: make_task(draw(pool, plan, tag, size, "P22", end), f"P22/{tag}", "plant")
             for tag, size in zip(TAGS, SIZES, strict=True)}
    parent, misses = controls(tasks, end)
    fragments = directory("stage2") / "fragments.json"
    write(fragments, sorted(pool.known_fragments))
    rows = panel("STAGE2", tasks, plan, end, control_parent=parent, W4_misses=misses)
    reads = sum(rows[label]["exact_read"] for label in TAGS)
    exact = sum(rows[label]["exact_text"] for label in TAGS)
    legal_controls = sum(rows[label]["legal_key"] for label in ("W4", "shuffle", "random-key"))
    return checkpoint("STAGE2", status="PASS" if reads >= 3 and not legal_controls else "P22_FAIL",
                      reads=reads, exact=exact, legal_controls=legal_controls, rows=rows,
                      cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6), fragments=pin(fragments))


def extension(plan, end):
    if end - awake() < EXT_CAP + 30:
        return checkpoint("STAGE3", status="TIME_LIMIT", cpu_s=0,
                          detail="Under 930 awake seconds remained for two parallel 900-CPU-second trials.")
    pool = pool_for(plan, load(read(OUT / "STAGE2.json")["fragments"]))
    uniform = draw(pool, plan, "en1", 12, "stage3/uniform", end)
    site = draw(pool, plan, "fi1", 12, "stage3/site-withheld", end)
    start = Random(seed("stage3", "uniform", "deck")).sample(range(N), N)
    tasks = {"uniform": make_task(uniform, "stage3/uniform", "uniform", start),
             "site-withheld": make_task(site, "stage3/site-withheld", "site-withheld")}
    rows = panel("STAGE3", tasks, plan, end, site_label="site-withheld", cap=EXT_CAP)
    return checkpoint("STAGE3", status="REPORT_ONLY", rows=rows,
                      cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def retention():
    end = begin("RETENTION", reserve=15)
    check(end)
    local_tmp = WORK / "tmp"
    scratch = [p for p in local_tmp.rglob("*") if p.is_file()]
    removed = 0
    if sum(p.stat().st_size for p in scratch) > (1 << 30):
        for p in scratch:
            removed += p.stat().st_size
            p.unlink()
    files = [pin(p) for p in sorted(WORK.rglob("*")) if p.is_file() and local_tmp not in p.parents]
    checkpoint("RETAINED", status="COMPLETE", files=files, bytes=sum(p["bytes"] for p in files),
               removed_scratch_bytes=removed,
               retained="Rebuilt and frozen binaries, preflight packets, evaluator sheets, native "
                        "inputs and outputs, final decks, certificates and best-deck trajectories.",
               reproduce="With the pinned practice inputs and Apple clang, run python -B "
                         "scripts/rx2079_stage0.py; python -B scripts/rx2079_campaign.py freeze; "
                         "commit PROTOCOL.json and the source inputs; then run bind and stage1 "
                         "with that script. Stage2 and stage3 are prerequisite-gated.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "bind", "stage1", "stage2", "stage3", "retain"))
    option = parser.parse_args().stage
    setup()
    if option == "retain":
        retention()
        return
    end = begin(option.upper())
    try:
        if option == "freeze":
            freeze(end)
        elif option == "bind":
            frozen(end, bind=True)
        else:
            plan = frozen(end)
            if option == "stage1":
                pilot(plan, end)
                return
            assert read(OUT / "STAGE1.json")["status"] == "PASS"
            if option == "stage2":
                gate(plan, end)
            else:
                assert read(OUT / "STAGE2.json")["status"] in ("PASS", "P22_FAIL")
                extension(plan, end)
    except BaseException as exc:
        checkpoint(option.upper(), status="INCOMPLETE", detail=repr(exc))
        raise


if __name__ == "__main__":
    main()
