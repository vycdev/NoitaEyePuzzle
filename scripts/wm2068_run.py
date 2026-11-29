"""Run and seal the window-seeded Separator practice search."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import ctypes as ct
from itertools import accumulate, chain
from pathlib import Path
from random import Random
from statistics import median

from wm2068_build import (BUILD, END, FLAGS, MODELS, OUT, ROOT, WORK, awake, check, checkpoint,
                          command, environment, pin, read, verify, write)

from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, encrypt, legal, make_key, replay, trace
from md2062_model import Native, cpu, distance, literal, load_native, support
from wm2068_sheets import DEV_ROOT, random_move, seed

PILOT_CAP, FRESH_CAP = 600, 1200
SEED_CAP, STARTERS, REPAIR_SLICE = 60, 12, 12
MIN_WIDTH, MAX_WIDTH = 8, 16
WORKERS = 2
ints = ct.POINTER(ct.c_int)


def build():
    for file in ("seed", "repair"):
        command([*FLAGS, "-dynamiclib", "-I", str(BUILD), "-I", str(BUILD / "scripts"),
                 "-I", str(ROOT / "scripts"), f"scripts/wm2068_{file}.cpp",
                 "-o", str(BUILD / f"wm2068-{file}.dylib")])
    return [pin(BUILD / f"wm2068-{name}.dylib") for name in ("seed", "repair")]


def array(values):
    items = list(values)
    return (ct.c_int * len(items))(*items)


def tie_hits(paths, ties):
    return sum(paths[a][t] == paths[b][u] for (a, t), (b, u) in ties)


class NativeWindow:
    def __init__(self, packet):
        glyphs, self.space, self.ties = (packet[k] for k in ("glyphs", "space", "ties"))
        assert list(map(len, glyphs)) == LENGTHS
        bounds = [0, *accumulate(map(len, glyphs))]
        pairs = [bounds[b] + t for pair in self.ties for b, t in pair]
        self.bounds, self.glyphs, self.pairs = array(bounds), array(chain.from_iterable(glyphs)), array(pairs)
        self.seed = ct.CDLL(str(BUILD / "wm2068-seed.dylib")).wm_seed
        self.seed.argtypes = [ints] * 3 + [ct.c_int, ints, ct.c_int, ct.c_uint64, ct.c_double,
                                           ct.c_double, ints, ct.POINTER(ct.c_int64)]
        self.seed.restype = ct.c_int
        self.repair = ct.CDLL(str(BUILD / "wm2068-repair.dylib")).wm_repair
        self.repair.argtypes = [ints] * 4 + [ct.c_int, ct.c_uint64, ct.c_double, ct.c_double] + [ct.c_char_p] * 3
        self.repair.restype = ct.c_int

    def candidates(self, deck, solver_seed, end_cpu):
        stride = N + 3
        result = (ct.c_int * (stride * 6 * (MAX_WIDTH - MIN_WIDTH + 1)))()
        trials = ct.c_int64()
        found = self.seed(self.bounds, self.glyphs, array(deck), self.space, self.pairs, len(self.ties),
                          solver_seed, end_cpu, END, result, ct.byref(trials))
        candidates = []
        for off in range(0, found * stride, stride):
            hits, votes, width, *row = result[off:off + stride]
            assert width == len(support(row)) and MIN_WIDTH <= width <= MAX_WIDTH
            assert sorted(row) == list(range(N))
            candidates.append(dict(move=row, hits=hits, votes=votes))
        return candidates, trials.value

    def run_repair(self, deck, move, solver_seed, budget, path):
        models = [str(MODELS / f"{lang}.lm").encode() for lang in ("en", "fi")]
        status = self.repair(self.bounds, self.glyphs, array(deck), array(move), self.space,
                             solver_seed, budget, END, *models, str(path).encode())
        assert status == 0, path.read_text()
        return repair_output(path)


def repair_output(path):
    lines = path.read_text().splitlines()
    marker, initial, stop, *counts = lines[0].split()
    assert marker == "basin"
    marker, value, depth, capped = lines[1].split()
    assert marker == "final"
    marker, *deck = lines[2].split()
    assert marker == "deck"
    result = dict(initial=int(initial), score=int(value), depth=int(depth), capped=bool(int(capped)),
                  deck=list(map(int, deck)), stop=stop, kicks=int(counts[4]), candidate=None)
    rank = -float("inf")
    for i, line in enumerate(lines[3:], 3):
        if line.startswith("exact "):
            witness, cells, value = lines[i + 1].split()
            assert witness == "witness" and int(cells) == CELLS and float(value) > rank
            reset, sites, pull = [list(map(int, row.split())) for row in lines[i + 2:i + 5]]
            assert reset == result["deck"]
            result["candidate"] = make_key(reset, 1, sites, pull)
            rank = float(value)
    assert lines[-1].split()[0] == "cpu"
    return result


def certify(candidate, glyphs, ties):
    if candidate is None:
        return None
    plain = trace(candidate, glyphs)
    assert replay(candidate, plain, glyphs) == LENGTHS
    return dict(key=candidate, plain=plain, ties=tie_hits(plain, ties), replayed_bodies=9)


def move_step(native, deck, move, value, end_cpu):
    """One steepest edit after a complete neighborhood sweep."""
    scores = native.sweep(deck, move, False, end_cpu, END)
    if len(scores) < len(native.pairs):
        return move, value, len(scores)
    inverse = [0] * N
    width = len(support(move))
    for p, q in enumerate(move):
        inverse[q] = p
    pick = None
    for (a, b), score in zip(native.pairs, scores, strict=True):
        if not 0 <= score < value:
            continue
        x, y = inverse[a], inverse[b]
        next_width = width - (x != a) - (y != b) + (x != b) + (y != a)
        if MIN_WIDTH <= next_width <= MAX_WIDTH:
            value, pick = score, (x, y)
    if pick is None:
        return move, value, len(scores)
    moved = move.copy()
    x, y = pick
    moved[x], moved[y] = moved[y], moved[x]
    assert native.score(deck, moved) == value
    return moved, value, len(scores)


def solve(incoming, output, budget, known_move=None):
    """Worker receives an input packet only. The true-key baseline is the exception."""
    check()
    started = cpu()
    end_cpu = started + budget
    packet = read(incoming)
    glyphs, deck, space, ties, solver_seed = (packet[k] for k in ("glyphs", "deck", "space", "ties", "seed"))
    window = NativeWindow(packet)
    dll = load_native(BUILD / "em2064-v1.dylib")
    events = []
    certified = None
    played, exact_checks, repair_checks, completed = 0, 0, 0, 0
    seen = set()
    with Native(dll, glyphs, N, space) as native:
        if known_move is None:
            seeds, played = window.candidates(deck, solver_seed, min(started + SEED_CAP, end_cpu))
            for row in seeds:
                score, _, paths = literal(glyphs, deck, row["move"], space)
                assert row["hits"] == tie_hits(paths, ties)
                row["S"] = native.score(deck, row["move"])
                assert score == row["S"] >= 0
            seeds.sort(key=lambda row: (-row["hits"], row["S"], -row["votes"], row["move"]))
        else:
            value, _, paths = literal(glyphs, deck, known_move, space)
            assert value == 0
            seeds = [dict(move=known_move, hits=tie_hits(paths, ties), votes=0, S=value)]
        assert seeds
        seeding_time = cpu() - started
        active = [dict(deck=deck, move=row["move"], S=row["S"], starter=i, attempts=0)
                  for i, row in enumerate(seeds[:STARTERS])]
        best = min(active, key=lambda row: (row["S"], row["starter"]))
        first_legal = None
        stop = "time-cap"
        while active and cpu() < end_cpu - 0.007 and awake() < END:
            # Round-robin so a slow deck pass cannot monopolize the start menu.
            state = active.pop(0)
            start_id = state["starter"]
            d, m, value = state["deck"], state["move"], state["S"]
            if value > 0:
                m, value, scored = move_step(native, d, m, value, end_cpu)
                exact_checks += scored
            if (value == 0 and (tuple(d), tuple(m)) in seen) or cpu() >= end_cpu - 0.007:
                completed += 1
                continue
            step_budget = min(REPAIR_SLICE, end_cpu - cpu() - 0.006)
            if known_move is not None:
                step_budget = end_cpu - cpu() - 0.006
            if step_budget <= 0:
                break
            location = output.parent / f"{output.stem}-repair-{repair_checks:03d}.out"
            rng = seed(solver_seed, "frozen-K24", start_id, state["attempts"])
            repair = window.run_repair(d, m, rng, step_budget, location)
            repair_checks += 1
            repaired = native.score(repair["deck"], m)
            assert repaired >= 0
            if repaired <= value:
                d, value = repair["deck"], repaired
            next_state = dict(deck=d, move=m, S=value, starter=start_id, attempts=state["attempts"] + 1)
            if value < best["S"]:
                best = next_state
            event = dict(start=start_id, score=value, repair_score=repair["score"], kicks=repair["kicks"],
                         output=pin(location))
            events.append(event)
            if value != 0:
                active.append(next_state)
                continue
            seen.add((tuple(d), tuple(m)))
            completed += 1
            # S=0 can have legal anonymous text even when the naming search
            # times out. A hard copy check applies to both outputs.
            checked, bank, paths = literal(glyphs, d, m, space)
            assert checked == 0
            unnamed = [[bank.index(p) for p in body] for body in paths]
            physical = make_key(d, 1, bank, m)
            assert replay(physical, unnamed, glyphs) == LENGTHS
            hits = tie_hits(unnamed, ties)
            candidate = certify(repair["candidate"], glyphs, ties)
            if candidate is not None:
                assert candidate["ties"] == hits
            legal_output = dict(anonymous_key=physical, ties=hits, named=candidate)
            first_legal = first_legal or legal_output
            event["tie_hits_at_zero"] = hits
            if hits == len(ties):
                best, certified = next_state, legal_output
                stop = "score-zero-and-ties"
                break
        else:
            if not active:
                stop = "exhausted-starts"
    result = dict(cpu_s=round(cpu() - started, 6), seed_cpu_s=round(seeding_time, 6), stop=stop,
                  seeds=seeds, seed_trials=played, move_neighbors=exact_checks, repair_calls=repair_checks,
                  completed_starts=completed, events=events, best=best, certified=certified,
                  first_legal=first_legal)
    write(output, result)
    return pin(output)


def solve_panel(index, stage, cap):
    check()
    checkpoint(f"{stage}_START", status="RUNNING", jobs=len(index), cap_cpu_s=cap)
    established = {}
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        jobs = {}
        for name, spec in sorted(index.items()):
            path = ROOT / verify(spec["input"])["path"]
            dest = path.with_name(f"{name}.solved.json")
            assert not dest.exists(), dest
            jobs[pool.submit(solve, path, dest, cap)] = (name, spec)
        for future in as_completed(jobs):
            name, spec = jobs[future]
            sealed = future.result()
            established[name] = dict(input=spec["input"], output=sealed)
            checkpoint(f"{stage}_PROGRESS", status="RUNNING", sealed=established)
            print(name, read(ROOT / sealed["path"])["stop"], flush=True)
    return checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", sealed=established)["sealed"]


def equivalent(row, stored, reference):
    key = make_key(stored, 1, reference["key"]["sites"], row)
    return legal(key) and encrypt(key, reference["plain"]) == reference["glyphs"]


def grade(spec, answer, item, role, tag):
    output = read(ROOT / verify(item["output"])["path"])
    data = read(ROOT / verify(item["input"])["path"])
    truth = answer["key"]
    move, deck = truth["row"], truth["physical"]
    best = output["best"]
    start = output["seeds"][0]
    initial = distance(start["move"], move)
    exact_seed = equivalent(start["move"], deck, answer)
    final = distance(best["move"], move)
    exact_final = equivalent(best["move"], deck, answer)
    random = Random(seed(DEV_ROOT, tag, "null-move-distances"))
    size = len(support(start["move"]))
    samples = [distance(random_move(random, size, data["space"]), move) for _ in range(199)]
    named = output["certified"]["named"] if output["certified"] else None
    correct, differences = None, None
    if named is not None and role in ("A", "B", "P12", "baseline", "extension"):
        assert replay(truth, answer["plain"], data["glyphs"]) == LENGTHS
        assert replay(named["key"], named["plain"], data["glyphs"]) == LENGTHS
        differences = [[b, t] for b, (a, row) in enumerate(zip(named["plain"], answer["plain"], strict=True))
                       for t, (x, y) in enumerate(zip(a, row, strict=True)) if x != y]
        correct = CELLS - len(differences)
    planted_score, _, planted_paths = literal(data["glyphs"], data["deck"], move, data["space"])
    assert planted_score >= 0
    return dict(role=role, support=size, planted_support=answer["size"], cap_s=spec.get("cap"),
                seed_distance=0 if exact_seed else initial, seed_raw_distance=initial,
                seed_ties=start["hits"], seed_S=start["S"], random_median=median(samples),
                random_rank=(1 + sum(x <= initial for x in samples)) / (1 + len(samples)),
                random_baseline_size=len(samples), final_support=len(support(best["move"])),
                final_distance=0 if exact_final else final, final_raw_distance=final,
                final_S=best["S"], final_wrong=sum(a != b for a, b in zip(best["deck"], deck, strict=True)),
                final_start=best["starter"], final_start_distance=distance(output["seeds"][best["starter"]]["move"], move),
                planted_move_S_at_supplied_deck=planted_score,
                planted_move_ties_at_supplied_deck=tie_hits(planted_paths, data["ties"]),
                complete_key=output["certified"] is not None, any_physical_key=output["first_legal"] is not None,
                named_text=named is not None, correct=correct, certified_differences=differences,
                read=correct is not None and correct >= MIN_CORRECT, stop=output["stop"],
                seed_cpu_s=output["seed_cpu_s"], cpu_s=output["cpu_s"], seed_trials=output["seed_trials"],
                repair_calls=output["repair_calls"], move_neighbors=output["move_neighbors"])


def pilot():
    intake = read(OUT / "STAGE0.json")
    assert intake["status"] == "PASS"
    build_pins = build()
    checkpoint("STAGE1_PLAN", status="FIXED", binaries=build_pins, workers=WORKERS,
               caps=dict(pilot=PILOT_CAP, seed=SEED_CAP, repair_slice=REPAIR_SLICE),
               starts=STARTERS, support=[MIN_WIDTH, MAX_WIDTH],
               threshold_A="descriptive", threshold_B=5,
               controls="No exact named text and seed transposition distance at least the median of 199 same-size random moves.",
               sources=[pin(ROOT / "scripts" / f"wm2068_{name}") for name in
                        ("build.py", "sheets.py", "seed.cpp", "repair.cpp", "run.py")])
    cases = intake["dev_inputs"]
    seal = solve_panel(cases, "STAGE1", PILOT_CAP)
    rows = {}
    for tag, item in seal.items():
        spec = cases[tag]
        rows[tag] = grade(spec | dict(cap=PILOT_CAP), read(ROOT / verify(spec["answer"])["path"]),
                          item, spec["role"], tag)
    counts = {rung: sum(row["read"] for row in rows.values() if row["role"] == rung) for rung in ("A", "B")}
    control_pass = all(row["seed_distance"] >= row["random_median"] and not row["named_text"]
                       for row in rows.values() if row["role"] in ("shift", "W4"))
    return checkpoint("STAGE1", status="PASS" if counts["B"] >= 5 and control_pass else "FAIL",
                      reads=counts, control_pass=control_pass, rows=rows,
                      cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6))


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot",))
    parser.parse_args()
    pilot()
