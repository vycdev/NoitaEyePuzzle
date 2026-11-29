"""Sealed, synthetic deck-hole ladder for the step-2012 Separator reader."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/deckholes_2050_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = ROOT / "results/deckready_2012_20261128"
ARCHIVE = ROOT.parent / "NoitaEyePuzzle-lane2" / OLD.relative_to(ROOT)
MODEL_PATHS = [WORK / (x + ".lm") for x in ("en", "fi")]
TAGS = ("en1", "en2", "fi1", "fi2")
RUNGS = (8, 16, 32, 64)
SEED_ROOT = "2026-11-29/noita-practice/step-2050/dh2050-v1/4f46d80a"
CLOSEOUT = 120
WORKERS = 2
MAX_WORD = 20

sys.dont_write_bytecode = True
environment(WORK / "tmp")

from dh2050_build import FLAGS, build
from dr2012_model import (
    BLANK, CELLS, LENGTHS, MIN_CORRECT, MIN_SIZE, N, SPACE, corpus, draw, legal,
    make_key, replay, shuffle_control, support, trace, w4_control,
)
from pl1988_model import Sheets
from sz1996_practice import GEOMETRY, digest


def start():
    return read(OUT / "START.json")["start_awake"]


def deadline(stage):
    time_limit = 1800 if stage == 0 else 10800 - CLOSEOUT
    return start() + time_limit


def check(stage):
    if awake() >= deadline(stage):
        raise TimeoutError(f"Stage {stage} reached its measured awake deadline")


def checkpoint(name, **row):
    data = dict(utc=utc(), awake_s=round(awake() - start(), 3), **row)
    write(OUT / f"{name}.json", data)
    print(name, data.get("status", ""), data["awake_s"], flush=True)
    return data


def derive(label):
    return int.from_bytes(sha256(f"{SEED_ROOT}/{label}".encode()).digest()[:8], "big")


def copy_archive(item, dest):
    source = ARCHIVE / Path(item["path"]).relative_to(OLD.relative_to(ROOT))
    verify(item, source)
    shutil.copyfile(source, dest)
    return verify(item, dest)


def load_assets():
    archive = read(OLD / "FREEZE.json")
    workbooks = WORK / "books"
    workbooks.mkdir(exist_ok=True)
    books = {}
    for lang in ("en", "fi"):
        tag = lang + "1"
        spec = archive["books"][tag]
        dest = workbooks / f'pg{spec["id"]}.txt'
        source = ARCHIVE / "generated/books" / dest.name
        verify(spec["raw"], source)
        shutil.copyfile(source, dest)
        books[lang] = dict(spec=spec, local=verify(spec["raw"], dest))
    models = [copy_archive(archive["models"][lang], dest)
              for lang, dest in zip(("en", "fi"), MODEL_PATHS, strict=True)]
    return dict(books=books, models=models)


def commands(name):
    return [str(BUILD / name), *map(str, MODEL_PATHS)]


def wire(glyphs, reset, advance, budget, seed, end, mode=1, key=None):
    rows = [[mode, advance, seed, budget, end], reset]
    rows.extend([len(row), *row] for row in glyphs)
    if key is not None:
        rows.extend([key["sites"], key["row"]])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def unpack(output, advance):
    lines = iter(output.splitlines())
    kind, num, *sites = next(lines).split()
    assert kind == "spaces" and int(num) == len(sites)
    stat = {"prelude_spaces": list(map(int, sites)), "witnesses": 0, "covered_cells": 0}
    exact = []
    for line in lines:
        kind, *values = line.split()
        if kind == "search":
            cpu, *counters, cap = values
            stat.update(zip(("proposals", "evaluations", "accepted", "epochs", "exact_evaluations"),
                            map(int, counters), strict=True))
            stat.update(cpu_s=float(cpu), awake_cap=cap == "1")
        elif kind == "widths":
            stat["coverage_by_move_size"] = {k: int(v) for k, v in enumerate(values, MIN_SIZE)
                                             if int(v) >= 0}
        elif kind == "holes":
            keys = ("holes", "covered_cells", "projected_holes_bound", "exact_replay_depth",
                    "holes_bound_at_deepest", "max_holes_bound", "replay_probes", "limited_probes",
                    "hole_binding_branches", "exact_cells_visited", "prelude_branches")
            stat.update(zip(keys, map(int, values[:-2]), strict=True))
            stat.update(binding_cpu_s=float(values[-2]), projection_cpu_s=float(values[-1]))
        elif kind in ("exact", "coverage"):
            if kind == "exact":
                when, model, width = values
                marker, coverage, score = next(lines).split()
                assert marker == "witness" and int(coverage) == CELLS
            else:
                coverage, score = values
            fields = [list(map(int, next(lines).split())) for _ in range(3)]
            key = make_key(fields[0], advance, fields[1], fields[2])
            if kind == "exact":
                exact.append(dict(key=key, time=float(when), model=int(model),
                                  width=int(width), score=float(score)))
            else:
                stat["covered_cells"] = int(coverage)
        else:
            raise ValueError(f"Unknown reader output {kind}")
    stat["witnesses"] = len(exact)
    assert "cpu_s" in stat
    return stat, exact


def timeless(output):
    lines = []
    for line in output.splitlines(keepends=True):
        fields = line.split(" ", 2)
        if fields[0] in ("exact", "search"):
            line = f"{fields[0]} <cpu> {fields[2]}"
        lines.append(line)
    return "".join(lines)


def archive_check():
    check(0)
    target = WORK / "archive"
    target.mkdir(exist_ok=True)
    archived_row = read(OLD / "STAGE3.json")["rows"]["en1"]
    truth_path = target / "en1.json"
    copy_archive(archived_row["answer"], truth_path)
    case = read(truth_path)
    archived_output = target / "recorded.out"
    copy_archive(read(OLD / "STAGE3_SEAL.json")["cases"]["en1"]["output"], archived_output)
    key, glyphs = case["key"], case["glyphs"]
    archived_seed = read(OLD / "STAGE3_PACKETS.json")["cases"]["en1"]["search_seed"]
    test_runs = []
    for name, mode in (("co2012-v1", 0), ("dh2050-v1", 1)):
        check(0)
        packet = wire(glyphs, key["physical"], key["advance"], 1200, archived_seed,
                      deadline(0), mode)
        proc = subprocess.run(commands(name), input=packet, capture_output=True, text=True,
                              check=True, timeout=max(1, deadline(0) - awake()))
        (target / f"{name}.out").write_text(proc.stdout)
        stat, exact = unpack(proc.stdout, key["advance"])
        assert exact and stat["covered_cells"] == CELLS
        chosen = exact[-1]["key"]
        plain = trace(chosen, glyphs)
        assert plain == case["plain"]
        replay(chosen, plain, glyphs)
        known = wire(glyphs, chosen["physical"], chosen["advance"], 0, 0, 0, -1, chosen)
        decoded = subprocess.run(commands(name), input=known, text=True, capture_output=True,
                                 check=True, timeout=10).stdout
        head, data = decoded.splitlines()
        assert head.startswith("decode 1027 ") and list(map(int, data.split())) == sum(plain, [])
        decoded_path = target / f"{name}.decode"
        decoded_path.write_text(decoded)
        test_runs.append(dict(output=pin(target / f"{name}.out"), decode=pin(decoded_path),
                              cpu_s=stat["cpu_s"], recovered_size=support(chosen),
                              text_sha256=digest(plain), key_sha256=digest(chosen),
                              transcript=proc.stdout, decoded=decoded))
    assert test_runs[0]["decoded"] == test_runs[1]["decoded"]
    base, derived = [timeless(row.pop("transcript")) for row in test_runs]
    assert base == derived == timeless(archived_output.read_text())
    for row in test_runs:
        del row["decoded"]
    return dict(archive="step 2012 fresh EN1", match_chars=CELLS, replayed_bodies=9,
                decoded_bytes_equal=True, blind_transcripts_equal_except_cpu_fields=True,
                archived_answer=pin(truth_path), historical_output=pin(archived_output),
                runs=test_runs)


def stage0(rebuild):
    check(0)
    checkpoint("STAGE0_START", status="RUNNING")
    assets = load_assets()
    if rebuild:
        build(BUILD)
    verify(read(OLD / "FREEZE.json")["executable"], BUILD / "co2012-v1")
    known = archive_check()
    check(0)
    toy = subprocess.check_output([str(BUILD / "dh2050-toy")], text=True,
                                  timeout=max(1, deadline(0) - awake()))
    toy_rows = [dict(zip(("deck", "trial", "holes", "corruption", "brute_keys", "legal_keys"),
                         map(int, line.split()), strict=True)) for line in toy.splitlines()]
    assert len(toy_rows) == 12
    checkpoint("STAGE0", status="PASS", assets=assets, archive=known, toys=toy_rows,
               toy_keys_checked=sum(row["brute_keys"] for row in toy_rows),
               toy_legal_keys=sum(row["legal_keys"] for row in toy_rows))


def dependencies():
    """Pin the repository-local Python imports reachable from this runner."""
    import ast

    pending = [Path(__file__)]
    seen = set()
    while pending:
        path = pending.pop().resolve()
        if path in seen:
            continue
        seen.add(path)
        for node in ast.walk(ast.parse(path.read_text())):
            names = ([node.module] if isinstance(node, ast.ImportFrom) and node.module
                     else [a.name for a in node.names] if isinstance(node, ast.Import) else [])
            for name in names:
                child = ROOT / "scripts" / (name.split(".")[0] + ".py")
                if child.is_file():
                    pending.append(child)
    return sorted(seen)


def freeze():
    check(1)
    checked = read(OUT / "STAGE0.json")
    assert checked["status"] == "PASS"
    native_sources = ("dr2012_v1.cpp", "dh2050_reader.patch", "dh2050_replay.hpp",
                      "dh2050_search.hpp", "dh2050_toy.cpp")
    cohort = {}
    for stage in (1, 2):
        label = f"stage{stage}"
        cohort[label] = {}
        for tag in TAGS:
            stem = f"{label}/{tag}"
            cohort[label][tag] = dict(
                draw=f"{SEED_ROOT}/{stem}", size=derive(stem + "/size"),
                holes=derive(stem + "/holes"),
                w4=derive(stem + "/w4"), shuffle=derive(stem + "/shuffle"),
                wrong=derive(stem + "/wrong"),
                work={str(h): {role: derive(f"{stem}/{h}/{role}/worker")
                               for role in ("plant", "W4", "shuffle", "wrong")}
                      for h in RUNGS},
            )
    checkpoint("FREEZE", status="FROZEN", step=2050, reader="dh2050-v1", known_letters=0,
               family="Separator16 geometry with shared unit advance and variable space-move width",
               synthetic_only=True, generator="dr2012_model.draw with unchanged physical frames and "
               "unit-advance coordinate conversion, rejection if double spaces or a nonspace run "
               "exceeds 20 characters, 128 tries with frozen labels, fixed size for all attempts",
               inputs=[pin(ROOT / GEOMETRY), pin(OLD / "STAGE3.json"),
                       pin(OUT / "STAGE0.json"), *checked["assets"]["models"]],
               books=checked["assets"]["books"],
               source_pins=[pin(p) for p in [*dependencies(),
                                             *(ROOT / "scripts" / p for p in native_sources)]],
               tools=dict(build=FLAGS,
                          clang=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                          python=sys.version.split()[0]),
               builds=[pin(BUILD / n) for n in ("co2012-v1", "dh2050-v1", "dh2050-toy", "dh2050_v1.cpp")],
               framing=dict(lengths=LENGTHS, cells=CELLS, advance=1, cards=N, separated_readers=BLANK,
                            zero_doubles=True, deck_reset_per_body=True),
               supplied=["nine glyph bodies", "partial starting deck", "known unit advance",
                         "process budget", "awake deadline", "search seed", "both step-2012 language tables"],
               withheld=["full deck", "move size", "space site", "reader bank", "names",
                         "language", "text", "book"],
               seed_root=SEED_ROOT, cohort=cohort,
               draws=dict(widths=[2, 11], width_law="Uniform integer per sheet, independent of card holes",
                          hole_law="Random.sample(range(83), 83) prefixes, nested per sheet",
                          books="Step 2012 Jane Eyre and Sydänmailta held-outs, exclude exact windows "
                                "from its fresh panel and all draws attempted in this run"),
               search=dict(widths=[2, 35], co2012_schedule=True, prelude_bindings=16384,
                           small_move_bindings=192, anneal_probe_bindings=192, epoch_tail_bindings=2048,
                           anneal_probe_floor=935, periodic_probes=512,
                           projection="Only provisional lazy assignments influence move ranking. "
                                      "Exact replay independently searches each selected proposal "
                                      "with shared all-different assignments and a separated bank.",
                           selection="Last improving full replay witness by the two step-2012 n-gram tables"),
               gate_p=dict(rungs=list(RUNGS), budget_cpu_s=600, minimum_reads_same_rung=3, minimum_holes=16,
                           stop_ladder="Stop only after a CPU-capped search without any complete legal key "
                                       "or an overall awake cutoff. Preserve the output before moving on.",
                           control_rung="Largest rung with any qualifying selected read, otherwise 16",
                           controls=dict(
                               W4="en1, en2, fi1, fi2 in order until pinned W4 generation succeeds",
                               shuffle="fi1 matched counts, opening tree, zero doubles",
                               wrong="en2 and fi2 each swap four distinct known positions in two pairs",
                               maximum_with_legal_key=0)),
               gate_g=dict(minimum_reads=3, budget_cpu_s=1200,
                           rung="Largest Gate P common rung with at least three qualifying reads",
                           W4="en1, en2, fi1, fi2 in order until generation succeeds",
                           shuffle="fi1 matched counts, opening tree, zero doubles",
                           maximum_with_legal_key=0),
               grading=dict(correct_min=MIN_CORRECT, min_fraction=0.98, any_legal_control_fails=True,
                            every_complete_witness_checked="physical and coordinate replay all 9 bodies "
                            "and preserve supplied deck slots",
                            residual_certification="both recovered and planted text replay to the same "
                            "glyphs under legal keys with identical supplied slots",
                            opening_gold="A qualifying read means the selected output meets all criteria"),
               solver_isolation="Native worker gets just the wire and two model paths. Answers stay in "
                                "controller memory until solver outputs are sealed.",
               worker_limit=WORKERS, global_awake_s=10800)


def verify_freeze():
    path = OUT / "FREEZE.json"
    recorded = subprocess.check_output(["git", "show", "HEAD:" + str(path.relative_to(ROOT))])
    assert recorded == path.read_bytes(), "Commit the exact freeze before drawing scored sheets"
    frozen = read(path)
    for item in (*frozen["builds"], *frozen["inputs"], *frozen["source_pins"],
                 *(x["local"] for x in frozen["books"].values())):
        verify(item)
    return frozen


def word_legal(text):
    return all(not any(a == b == SPACE for a, b in pairwise(body)) and
               all(is_space or sum(1 for _ in run) <= MAX_WORD
                   for is_space, run in groupby(body, key=lambda a: a == SPACE))
               for body in text)


def remember_fragments(factory, frozen, records):
    for source in records:
        for book in frozen["books"].values():
            spec = book["spec"]
            if source["book"] != spec["id"]:
                continue
            middle = corpus(ROOT / book["local"]["path"], spec["normalized_sha256"])
            for o in source["offsets"]:
                factory.known_fragments.add(sha256(bytes(middle[o:o + factory.width])).hexdigest())


def generate(stage, frozen):
    label = f"stage{stage}"
    plans = frozen["cohort"][label]
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], ())
    remember_fragments(factory, frozen, [read(OLD / "STAGE3.json")["rows"][tag]["source"] for tag in TAGS])
    if stage == 2:
        remember_fragments(factory, frozen, read(OUT / "STAGE1.json")["attempted_source_windows"])
    plants, attempts = {}, []
    for tag in TAGS:
        plan = plans[tag]
        book = frozen["books"][tag[:2]]
        size = Random(plan["size"]).randint(*frozen["draws"]["widths"])
        for attempt in range(128):
            check(stage)
            case = draw(factory, book["spec"], ROOT / book["local"]["path"],
                        f'{plan["draw"]}/word-legal/{attempt}', size, lambda: check(stage))
            attempts.append(case["source"])
            if word_legal(case["plain"]):
                break
        else:
            raise RuntimeError(f"Word-legal generator reached its frozen 128-attempt cap on {tag}")
        old = case["key"]
        reset = [old["physical"][i * old["advance"] % N] for i in range(N)]
        case["key"] = make_key(reset, 1, old["sites"], old["row"])
        replay(case["key"], case["plain"], case["glyphs"])
        case["source"]["word_rule_rejections"] = attempt
        plants[tag] = case
    controls = {}
    misses = []
    for tag in TAGS:
        try:
            controls["W4"] = (tag, w4_control(plants[tag], plans[tag]["w4"], lambda: check(stage)))
        except RuntimeError as exc:
            if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                raise
            misses.append(tag)
        else:
            break
    if "W4" not in controls:
        raise RuntimeError("All four frozen W4 exact-count generator candidates exhausted")
    controls["shuffle"] = ("fi1", shuffle_control(plants["fi1"], plans["fi1"]["shuffle"]))
    return plants, controls, attempts, misses


def partial_deck(case, plan, h, wrong=False):
    deck = case["key"]["physical"][:]
    draw_order = Random(plan["holes"]).sample(range(N), N)
    holes = sorted(draw_order[:h])
    for i in holes:
        deck[i] = -1
    swaps = []
    if wrong:
        known = [i for i, g in enumerate(deck) if g >= 0]
        a, b, c, d = Random(plan["wrong"]).sample(known, 4)
        for left, right in ((a, b), (c, d)):
            deck[left], deck[right] = deck[right], deck[left]
            swaps.append([left, right])
    return deck, holes, swaps


def budget_for(stage, frozen):
    return frozen["gate_p" if stage == 1 else "gate_g"]["budget_cpu_s"]


def packets(stage, frozen, cases, prefix):
    folder = WORK / f"stage{stage}" / "solver"
    folder.mkdir(parents=True, exist_ok=True)
    task_list = []
    for index, (name, tag, case, h, role) in enumerate(cases):
        plan = frozen["cohort"][f"stage{stage}"][tag]
        deck, holes, swaps = partial_deck(case, plan, h, wrong=role == "wrong")
        seed = plan["work"][str(h)][role]
        path = folder / f"{prefix}-{index:02}.in"
        path.write_text(wire(case["glyphs"], deck, 1, budget_for(stage, frozen), seed, deadline(stage)))
        task_list.append(dict(name=name, parent=tag, role=role, case=case, h=h,
                              deck=deck, holes=holes, swaps=swaps, seed=seed, path=path,
                              output=path.with_suffix(".out"), log=path.with_suffix(".log")))
    return task_list


def run_workers(stage, tasks):
    todo = iter(tasks)
    active = {}
    budget = max(1, deadline(stage) - awake())

    def launch():
        task = next(todo, None)
        if task is None or awake() >= deadline(stage):
            return
        with task["path"].open() as incoming, task["output"].open("x") as out, task["log"].open("x") as log:
            process = subprocess.Popen(commands("dh2050-v1"), stdin=incoming, stdout=out, stderr=log,
                                       cwd=task["path"].parent)
        active[process] = task

    try:
        for _ in range(WORKERS):
            launch()
        stop = time.monotonic() + budget + 5
        while active:
            if time.monotonic() >= stop and awake() >= deadline(stage) + 3:
                break
            for process, task in list(active.items()):
                code = process.poll()
                if code is None:
                    continue
                del active[process]
                if code:
                    raise RuntimeError(f'{task["name"]} exited {code}: {task["log"].read_text()[-1000:]}')
                stat, _ = unpack(task["output"].read_text(), 1)
                task["status"] = stat
                print(f'{task["name"]} h={task["h"]} {stat["cpu_s"]:.3f} CPU s, '
                      f'{stat["witnesses"]} witnesses, {stat["covered_cells"]} covered', flush=True)
                launch()
            if active:
                time.sleep(0.5)
    finally:
        for process in active:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def seal(stage, suffix, tasks):
    rows = {}
    for t in tasks:
        row = dict(input=pin(t["path"]), answer_sha256=digest(t["case"]),
                   holes=t["holes"], swaps=t["swaps"], seed=t["seed"], parent=t["parent"])
        if "status" in t:
            row.update(output=pin(t["output"]), progress=pin(t["log"]))
        rows[t["name"]] = row
    return checkpoint(f"STAGE{stage}_{suffix}_SEAL", status="SEALED_BEFORE_GRADING", cases=rows)


def grade(stage, tasks, sealed, frozen):
    evaluator = WORK / f"stage{stage}" / "evaluator"
    evaluator.mkdir(exist_ok=True)
    rows = {}
    for task in tasks:
        name = task["name"]
        case, deck, role = (task[k] for k in ("case", "deck", "role"))
        receipt = sealed["cases"][name]
        assert receipt["answer_sha256"] == digest(case)
        path = evaluator / f"{name}.json"
        write(path, case)
        row = rows[name] = dict(holes=task["h"], parent=task["parent"], role=role, hole_positions=task["holes"],
                                wrong_card_pairs=task["swaps"], answer=pin(path))
        if "status" not in task:
            row.update(outcome="UNRUN", legal_key=False, read=False)
            continue
        verify(receipt["output"])
        stat, exact = unpack(task["output"].read_text(), 1)
        assert stat["holes"] == task["h"]
        row.update(stat, legal_key=bool(exact), read=False, move_size_found=None,
                   capped=stat["cpu_s"] >= budget_for(stage, frozen) or stat["awake_cap"])
        if role == "plant":
            replay(case["key"], case["plain"], case["glyphs"])
            row.update(true_move_size=support(case["key"]), source=case["source"])
        if role in ("W4", "shuffle"):
            row["matched_counts_openings_zero_doubles"] = True
        previous_time, previous_score = 0, -float("inf")
        for candidate in exact:
            key = candidate["key"]
            assert legal(key) and key["advance"] == 1
            assert all(g == -1 or g == k for g, k in zip(deck, key["physical"], strict=True))
            assert previous_time <= candidate["time"] <= budget_for(stage, frozen)
            assert previous_score < candidate["score"] and candidate["width"] == support(key)
            previous_time, previous_score = candidate["time"], candidate["score"]
            text = trace(key, case["glyphs"])
            replay(key, text, case["glyphs"])
            row.update(move_size_found=support(key), replayed_bodies=9)
        if exact:
            selected = evaluator / f"{name}-selected.json"
            write(selected, dict(key=key, plaintext=text))
            row.update(selected=pin(selected), cpu_to_first_legal=exact[0]["time"])
            if role == "plant":
                differences = [[b, i, expected, got] for b, (a, z) in
                               enumerate(zip(case["plain"], text, strict=True))
                               for i, (expected, got) in enumerate(zip(a, z, strict=True)) if expected != got]
                correct = CELLS - len(differences)
                row.update(read=correct >= MIN_CORRECT, correct_chars=correct,
                           replay_equivalent_differences=differences)
        row["outcome"] = ("READ" if row["read"] else "LEGAL_KEY" if exact else
                          "CAPPED" if row["capped"] else "KEYLESS")
    return rows


def trial(stage):
    check(stage)
    frozen = verify_freeze()
    if stage == 2:
        passed = read(OUT / "STAGE1.json")
        assert passed["status"] == "PASS"
        rungs = [passed["largest_common_rung"]]
    else:
        rungs = frozen["gate_p"]["rungs"]
    checkpoint(f"STAGE{stage}_START", status="RUNNING", rungs=rungs,
               freeze=pin(OUT / "FREEZE.json"), budget_cpu_s=budget_for(stage, frozen))
    plants, controls, attempts, w4_misses = generate(stage, frozen)
    eligible = list(TAGS)
    all_tasks = []
    for h in rungs:
        if not eligible or awake() >= deadline(stage):
            break
        tasks = packets(stage, frozen, [(f"{tag}-h{h}", tag, plants[tag], h, "plant")
                                        for tag in eligible], f"h{h}")
        run_workers(stage, tasks)
        all_tasks.extend(tasks)
        eligible = [t["parent"] for t in tasks if "status" in t and (
            t["status"]["witnesses"] or (t["status"]["cpu_s"] < budget_for(stage, frozen)
                                        and not t["status"]["awake_cap"]))]
    plant_seal = seal(stage, "PLANTS", all_tasks)
    plant_rows = grade(stage, all_tasks, plant_seal, frozen)
    reads_by_h = Counter(row["holes"] for row in plant_rows.values() if row["read"])
    minimum_h = frozen["gate_p"]["minimum_holes"]
    largest_common = max((h for h in reads_by_h if h >= minimum_h and reads_by_h[h] >= 3), default=None)
    control_h = rungs[0] if stage == 2 else max(reads_by_h, default=16)
    todo = [(f"{role}-h{control_h}", tag, case, control_h, role)
            for role, (tag, case) in controls.items()]
    if stage == 1:
        todo.extend((f"{tag}-wrong-h{control_h}", tag, plants[tag], control_h, "wrong")
                    for tag in ("en2", "fi2"))
    control_tasks = packets(stage, frozen, todo, "control")
    run_workers(stage, control_tasks)
    control_seal = seal(stage, "CONTROLS", control_tasks)
    control_rows = grade(stage, control_tasks, control_seal, frozen)
    rows = plant_rows | control_rows
    complete = (bool(plant_rows) and
                all(row["outcome"] != "UNRUN" and not row.get("awake_cap") for row in rows.values())
                and len({row["parent"] for row in plant_rows.values()}) == len(TAGS)
                and (not eligible or any(row["holes"] == rungs[-1] for row in plant_rows.values())))
    legal_controls = sum(row["legal_key"] for row in control_rows.values())
    status = "INCOMPLETE" if not complete else "PASS" if largest_common and not legal_controls else "FAIL"
    checkpoint(f"STAGE{stage}", status=status, gate="P" if stage == 1 else "G", rows=rows,
               reads_by_h=dict(reads_by_h), largest_common_rung=largest_common, control_h=control_h,
               legal_controls=legal_controls, tested_controls=len(control_rows), w4_generator_misses=w4_misses,
               attempted_source_windows=attempts, cpu_s=sum(x.get("cpu_s", 0) for x in rows.values()),
               exact_binding_cpu_s=sum(x.get("binding_cpu_s", 0) for x in rows.values()),
               projection_cpu_s=sum(x.get("projection_cpu_s", 0) for x in rows.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["stage0", "freeze", "stage1", "stage2"])
    args = parser.parse_args()
    if args.stage == "stage0":
        stage0(True)
    elif args.stage == "freeze":
        freeze()
    else:
        trial(int(args.stage[-1]))


if __name__ == "__main__":
    main()
