"""Run and seal the step 2006 language-free Separator16 deck pilot."""

import argparse
from hashlib import sha256
from math import ceil
import os
from pathlib import Path
import shutil
from subprocess import Popen, run
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/deckchain_2006_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

from dc2006_model import (BOOKS, CELLS, N, PracticeDraws, book_sources, distance, geometry,
                          objective, proof_checks, seed)
from sz1996_practice import BOOK_PROTOCOL, GEOMETRY

BUILD = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
SRC = ROOT / "scripts/dc2006_v1.cpp"
EXE = WORK / "dc2006-v1"
START = read(OUT / "START.json")
HARD_DEADLINE = START["start_awake"] + START["hard_awake_seconds"]
DEADLINE = HARD_DEADLINE - 180
PLANTS = ("en1", "en2", "fi1", "fi2")
CONTROLS = {"en-shuffle": ("en1", "shuffle"), "fi-W4": ("fi1", "W4")}
TAGS = (*PLANTS, *CONTROLS)
ORACLES = tuple(f"{lang}{i}" for lang in ("en", "fi") for i in range(1, 5))
ORACLE_CPU = (18, 8)
PILOT_CPU = 299.5  # Leave room for input, clock checks and the final stdout flush.
READER_CPU = 899.5
READER_BAR = ceil(.98 * CELLS)


def check_clock():
    if awake() >= DEADLINE:
        raise TimeoutError("3.5-hour awake deadline with 180 seconds for closeout")


def checkpoint(name, **data):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=utc(), awake_seconds=round(awake() - START["start_awake"], 3),
               free_disk_bytes=shutil.disk_usage(ROOT).free, **data)
    write(path, row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def stage_start(name, **data):
    check_clock()
    free_disk()
    return checkpoint(f"{name}_START", status="RUNNING", **data)


def invoke(command, **settings):
    check_clock()
    free_disk()
    return run(command, cwd=ROOT, check=True, timeout=60, **settings)


def git(*arguments):
    return invoke(["git", *arguments], capture_output=True).stdout


def native_jobs(jobs):
    """Launch only the listed native children, with at most two alive at once."""
    finished = {}
    for first in range(0, len(jobs), 2):
        active = {}
        try:
            for tag, command, packet, output, log in jobs[first:first + 2]:
                check_clock()
                available = free_disk()
                launched = awake()
                with packet.open() as stdin, output.open("x") as stdout, log.open("x") as stderr:
                    child = Popen(command, cwd=packet.parent, stdin=stdin, stdout=stdout, stderr=stderr)
                active[tag] = child, launched, available, log
            while active:
                check_clock()
                for tag, (child, launched, available, log) in list(active.items()):
                    pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                    if not pid:
                        continue
                    child.returncode = os.waitstatus_to_exitcode(status)
                    del active[tag]
                    if child.returncode:
                        raise RuntimeError(f"{tag}: exit {child.returncode} ({log.read_text()[-1000:]})")
                    finished[tag] = dict(cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                                         source_free_bytes=available, reaped=True,
                                         awake_seconds=round(awake() - launched, 6),
                                         max_rss_bytes=usage.ru_maxrss)
                    print(tag, "sealed native output", finished[tag]["cpu_seconds"], flush=True)
                if active:
                    time.sleep(.25)
        finally:
            for child, *_ in active.values():
                child.kill()
                child.wait()
    return finished


def wire(path, header, glyphs, *, before=(), after=()):
    fields = [header, *before, *([len(body), *body] for body in glyphs), *after]
    path.write_text("".join(" ".join(map(str, field)) + "\n" for field in fields))
    return path


def seeds(stage, tags, purpose):
    return {tag: seed(f"{stage}/{purpose}/{tag}") for tag in tags}


def native_inputs(folder, tag, glyphs, stage, budget, deck=None):
    mode = int(deck is not None)
    return wire(folder / f"{tag}.in", [mode, seed(f"{stage}/anneal/{tag}"), budget, DEADLINE], glyphs,
                after=[] if deck is None else [deck])


def native_result(path, glyphs, target=None):
    lines = path.read_text().splitlines()
    curve = []
    for line in lines[:-1]:
        label, spent, score, *values = line.split()
        assert label == ("best" if line == lines[-2] else "curve")
        deck = list(map(int, values))
        assert deck[0] == 0 and sorted(deck) == list(range(N))
        assert objective(glyphs, deck) == int(score)
        row = dict(cpu_seconds=float(spent), score=int(score))
        if target is not None:
            row.update(distance(deck, target))
        curve.append(row)
    assert all(a["score"] <= b["score"] for a, b in zip(curve, curve[1:]))
    label, proposals, accepted, block_moves, restarts = lines[-1].split()
    assert label == "work"
    return dict(**curve[-1], recovered_deck=deck, proposals=int(proposals), accepted=int(accepted),
                block_moves=int(block_moves), restarts=int(restarts), curve=curve)


def choose_reader(remote):
    candidates = (
        ("dr2003-v1", "baa324048", "dr2003_v1.cpp", "deckrepair_2003_20261128", 1),
        ("co2000-v1", "a4f91ba5a", "co2000_v1.cpp", "cipheronly_2000_20261128", 0),
    )
    import json
    for name, frozen, source, result_dir, mode in candidates:
        code_path = f"scripts/{source}"
        protocol_path = f"results/{result_dir}/PROTOCOL.json"
        git("cat-file", "-e", f"{frozen}^{{commit}}")
        local_code = git("show", f"{frozen}:{code_path}")
        local_protocol = git("show", f"{frozen}:{protocol_path}")
        listing = git("ls-tree", remote, "--", code_path, protocol_path).splitlines()
        if len(listing) != 2:
            continue
        if (git("show", f"{remote}:{code_path}") != local_code
                or git("show", f"{remote}:{protocol_path}") != local_protocol):
            continue
        protocol = json.loads(local_protocol)
        return dict(name=name, mode=mode, frozen_commit=git("rev-parse", frozen).decode().strip(),
                    origin_main_checked=remote, code_path=code_path, protocol_path=protocol_path,
                    code_sha256=sha256(local_code).hexdigest(),
                    protocol_sha256=sha256(local_protocol).hexdigest(),
                    executable_pin=protocol["executable"], build=protocol["build"])
    raise RuntimeError("No frozen reader source and protocol matched origin main")


def stage0():
    check_clock()
    started = time.process_time()
    checks = proof_checks()
    print("Gauge proof and transposition checks passed", flush=True)
    sources = book_sources(WORK / "sources")
    invoke([*BUILD, str(SRC), "-o", str(EXE)])
    draws = PracticeDraws("oracle", check_clock, sources)
    folder = WORK / "stage0"
    folder.mkdir()
    jobs, specimens = [], {}
    for tag in ORACLES:
        glyphs, answer, record = draws.plant(f"dc2006-v1/oracle/{tag}", tag[:2])
        true_deck = answer["unit_deck"]
        score_file = wire(folder / f"{tag}.score.in", [-1, 0, 0, DEADLINE], glyphs, after=[true_deck])
        with score_file.open() as stdin:
            output = invoke([str(EXE)], stdin=stdin, capture_output=True)
        true_score = objective(glyphs, true_deck)
        assert output.stdout.decode().split() == ["score", str(true_score)]
        specs = {}
        for arm, budget in zip(("random", "true-neighborhood"), ORACLE_CPU, strict=True):
            name = f"{tag}-{arm}"
            packet = native_inputs(folder, name, glyphs, "oracle", budget,
                                   None if arm == "random" else true_deck)
            output = folder / f"{name}.out"
            jobs.append((name, [str(EXE)], packet, output, folder / f"{name}.log"))
            specs[arm] = output
        specimens[tag] = specs, glyphs, true_score, answer, record
    native = native_jobs(jobs)
    rows = {}
    for tag, (specs, glyphs, true_score, answer, record) in specimens.items():
        arms = {}
        for arm, output in specs.items():
            result = native_result(output, glyphs, answer["unit_deck"])
            result.pop("curve")
            result.pop("recovered_deck")
            arms[arm] = dict(**result, output=pin(output), execution=native[f"{tag}-{arm}"])
        high = max(true_score, *(a["score"] for a in arms.values()))
        rows[tag] = dict(draw=record, arms=arms, true_score=true_score, best_tested_score=high,
                         truth_to_best_ratio=true_score / high)
    ok = all(row["truth_to_best_ratio"] >= .98 for row in rows.values())
    checkpoint("STAGE0", status="PASS" if ok else "OBJECTIVE_ORACLE_MISS",
               gauge=checks, cases=rows, oracle_rule="true score >= 98% of best score tested",
               oracle_cpu_seconds=sum(row["cpu_seconds"] for row in native.values()),
               objective="phase mass clipped at the mean mass across 27 reader sites",
               executable=pin(EXE), controller_cpu_seconds=round(time.process_time() - started, 6), sources=sources)
    git("fetch", "origin", "main")
    remote = git("rev-parse", "origin/main").decode().strip()
    reader = choose_reader(remote)
    files = {SRC, ROOT / "scripts/dc2006_reader.py", ROOT / "scripts/dc2006_model.py",
             Path(__file__).resolve(), ROOT / GEOMETRY, ROOT / BOOK_PROTOCOL}
    files |= {Path(m.__file__).resolve() for m in tuple(sys.modules.values())
              if getattr(m, "__file__", None) and Path(m.__file__).resolve().parent == ROOT / "scripts"}
    checkpoint("PROTOCOL", status="FROZEN", task="dc2006-v1", sources=sources,
               code_inputs=[pin(path) for path in sorted(files)], executable=pin(EXE), build=BUILD,
               training=None, synthetic_only=True, workers=2,
               objective=("Capped weighted phase coincidence across the nine glyph bodies. "
                          "Count each shared prefix node once. A cell at age t has integer weight "
                          "round(6+58*exp(-t/28)). Sum choose(min(bin_mass, cap), 2) across phases "
                          "and subtract each cell's choose(weight, 2). Cap is floor(total mass/27), "
                          "the mean if all mass landed evenly on the 27 legal reader sites. "
                          "The cap limits domination by one fitted phase. Weight decays with reset "
                          "age to discount space disturbances; all nodes count. No language input, "
                          "reader identities, known letters or space support guides annealing."),
               oracle_interpretation=("The model/replay and distance controls must pass. The "
                                      "known-deck score comparison is a diagnostic and is recorded "
                                      "even if below 98%; the prescribed blind pilot measures power."),
               annealing=("36 CPU-timed epochs, 24 random permutations and 12 perturbed incumbents, "
                          "28/32 swaps, 2/32 three-cycles, 2/32 pairs of disjoint cyclic blocks of "
                          "width 2–6. Median of 129 absolute random swap deltas sets epoch temperature; "
                          "geometric cooling from 2.5 to 0.0075 times that scale. Keep the earliest "
                          "highest score, anchor glyph zero at slot zero, emit the best every 5 CPU s."),
               gauge="All nonzero physical advances scale to unit. Minimize transpositions over all 83 rotations.",
               framing=geometry()["frame"]["lengths"], book_selections=BOOKS,
               pilot={tag: dict(draw_label=f"dc2006-v1/pilot/{tag}", anneal_seed=seed(f"pilot/anneal/{tag}"))
                      for tag in TAGS},
               controls=CONTROLS, oracle_cpu_budgets=ORACLE_CPU,
               stage1=dict(cpu_ceiling=300, native_wall_independent_budget=PILOT_CPU,
                           pass_rule="At least 3/4 plants each outscore both optimized controls and have distance <=16.",
                           stop_rule="Stop on any Stage 1 miss. Explicitly report if all distances are >=40 or controls close the score separation."),
               stage2=dict(cpu_ceiling=900, native_budget=READER_CPU, reader=reader,
                           seeds=seeds("reader", TAGS, "search"), known_letters=0, supplied_advance=1,
                           acceptance=f"Full legal replay of all nine bodies and >= {READER_BAR}/{CELLS} after a fixed-space bijection.",
                           pass_rule="At least 3/4 reads and 0/2 controls with any exact legal replay.",
                           frozen_owner_panel=False),
               reproduction="python -B scripts/dc2006_run.py oracle; push the freeze; "
                            "python -B scripts/dc2006_run.py pilot; python -B scripts/dc2006_run.py reader only on a pass.")


def assert_freeze():
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol["status"] == "FROZEN"
    for spec in [*protocol["code_inputs"], protocol["executable"],
                 *(item["pin"] for item in protocol["sources"].values())]:
        verify(spec)
    git("fetch", "origin", "main")
    tip = git("rev-parse", "origin/main").decode().strip()
    freeze = git("log", "-1", "--format=%H", "origin/main", "--",
                 str((OUT / "PROTOCOL.json").relative_to(ROOT))).decode().strip()
    remote_bytes = git("show", f"{freeze}:{(OUT / 'PROTOCOL.json').relative_to(ROOT)}")
    assert remote_bytes == (OUT / "PROTOCOL.json").read_bytes()
    return protocol, freeze, tip


def stage1():
    protocol, freeze, tip = assert_freeze()
    stage_start("STAGE1", freeze_commit=freeze, origin_main=tip)
    folder = WORK / "stage1"
    solver, evaluator = folder / "solver", folder / "evaluator"
    solver.mkdir(parents=True)
    evaluator.mkdir()
    draws = PracticeDraws("pilot", check_clock, protocol["sources"])
    cases = {}
    for tag in PLANTS:
        label = protocol["pilot"][tag]["draw_label"]
        glyphs, answer, record = draws.plant(label, tag[:2])
        cases[tag] = glyphs, record
        for control_tag, (parent, law) in CONTROLS.items():
            if parent == tag:
                control, details = draws.control(protocol["pilot"][control_tag]["draw_label"],
                                                 glyphs, answer, law)
                cases[control_tag] = control, dict(parent=parent, law=law, **details)
        write(evaluator / f"{tag}.json", answer)
    del answer, glyphs
    assert len({row["source_sha256"] for _, row in (cases[tag] for tag in PLANTS)}) == 4
    assert not ({row["source_sha256"] for _, row in (cases[tag] for tag in PLANTS)}
                & {row["draw"]["source_sha256"] for row in read(OUT / "STAGE0.json")["cases"].values()})
    jobs, packets, outputs = [], {}, {}
    for tag in TAGS:
        check_clock()
        glyphs, _ = cases[tag]
        packets[tag] = native_inputs(solver, tag, glyphs, "pilot", PILOT_CPU)
        outputs[tag] = solver / f"{tag}.out"
        jobs.append((tag, [str(EXE)], packets[tag], outputs[tag], solver / f"{tag}.log"))
    stats = native_jobs(jobs)
    assert all(item["cpu_seconds"] <= 300 for item in stats.values())
    seal = checkpoint("STAGE1_SEAL", status="SEALED", cases={
        tag: dict(packet=pin(packets[tag]), output=pin(outputs[tag]), **stats[tag]) for tag in TAGS})
    scored = {}
    for tag in TAGS:
        verify(seal["cases"][tag]["output"])
        glyphs, metadata = cases[tag]
        key = read(evaluator / f"{tag}.json") if tag in PLANTS else None
        selected = native_result(outputs[tag], glyphs, None if key is None else key["unit_deck"])
        if key is not None:
            selected["true_score"] = objective(glyphs, key["unit_deck"])
            selected["best_observed_transpositions"] = min(r["transpositions"] for r in selected["curve"])
        scored[tag] = dict(**selected, draw=metadata, process=stats[tag])
    best_control = max(scored[tag]["score"] for tag in CONTROLS)
    for tag in PLANTS:
        row = scored[tag]
        row["outscored_controls"] = row["score"] > best_control
        row["passes"] = row["outscored_controls"] and row["transpositions"] <= 16
    qualified = sum(scored[tag]["passes"] for tag in PLANTS)
    checkpoint("STAGE1", status="PASS" if qualified >= 3 else "POWER_STOP",
               qualified=qualified, best_control=best_control, cases=scored,
               any_below_40=any(scored[tag]["transpositions"] < 40 for tag in PLANTS),
               plant_scores_above_best_control=sum(scored[tag]["outscored_controls"] for tag in PLANTS),
               process_cpu_seconds=round(sum(s["cpu_seconds"] for s in stats.values()), 6))


def stage2():
    protocol, _, _ = assert_freeze()
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE2", status="GATED_OFF", reason="Stage 1 power rule failed",
                   attempted=0, plant_reads=None, control_replays=None, cpu_seconds=0,
                   eligible_reader=protocol["stage2"]["reader"], owner_panel="NOT_RUN")
        return
    stage_start("STAGE2", reader=protocol["stage2"]["reader"]["name"])
    from dc2006_reader import chained
    chained(protocol["stage2"], pilot, read(OUT / "STAGE1_SEAL.json"))


if __name__ == "__main__":
    interruptible()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("oracle", "pilot", "reader"))
    args = cli.parse_args()
    {"oracle": stage0, "pilot": stage1, "reader": stage2}[args.stage]()
