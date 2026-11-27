"""Freeze and evaluate one deterministic chronological-read score for synthetic W4."""

from collections import Counter
import csv
import json
from math import comb
from random import Random
import statistics
import sys

from bf1922_run import (BUILD, CD, ENGINE, OUT, PI, ROOT, WORK, audit, awake, begin, clock,
                        end_for, environment, execute, load_case, pin, read, receipt, shuffle_case,
                        support, verify, write)

PILOT_DECKS = ("FA-480", "FA-360")
PREFIXES = (0, 6, 13)
REPEATS = 200
PILOT_SEED = 1922
SHUFFLE_PREFIX = 13
SHUFFLE_OFFSET = 0
CAP_OPTIONS = (512, 1024, 2048, 4096)
CALIBRATION_REPEATS = 7
TARGET_SECONDS = 0.010
SOURCES = tuple(ROOT / f"scripts/bf1922_{name}" for name in ("run.py", "pilot.py", "score.cpp"))


def patch_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def build_engine(end):
    previous = read(PI / "pi1920_FREEZE.json")
    inner_path = ROOT / previous["instrumented_inner"]["path"]
    verify(previous["instrumented_inner"], inner_path)
    inner = patch_once(inner_path.read_text(), "    friend class PositionSearch;",
                       "    friend class PositionSearch;\n    friend class FrequencyPilot;")
    pool_path = ROOT / previous["source"][1]["path"]
    verify(previous["source"][1], pool_path)
    pool = patch_once(pool_path.read_text(), '#include "pi1920_inner.inc"',
                      '#include "bf1922_inner.inc"')
    pool = patch_once(pool, "private:\n    Puzzle puzzle;",
                      "private:\n    friend class FrequencyPilot;\n    Puzzle puzzle;")
    pool = patch_once(pool, "int main(int argc, char** argv)",
                      "int pi1920_standalone_main(int argc, char** argv)")
    (WORK / "bf1922_inner.inc").write_text(inner)
    (WORK / "bf1922_pool.inc").write_text(pool)
    execute(BUILD, end, timeout=90)


def pack(slots):
    return sum(slot << (7 * index) for index, slot in enumerate(
        list(slots) + [127] * (4 - len(slots))))


def unpack(value):
    return tuple(slot for index in range(4) if (slot := (value >> (index * 7)) & 127) != 127)


def puzzle(tag, shuffled=False):
    suffix = "_shuffle" if shuffled else ""
    return WORK / f"bf1922_{tag}{suffix}_free.txt"


def score_rows(name, puzzle_path, assignments, arc_limit, end):
    plan = WORK / f"bf1922_{name}_score.plan"
    result = WORK / f"bf1922_{name}_score.tsv"
    keys = WORK / f"bf1922_{name}_score.jsonl"
    with plan.open("w") as stream:
        print(len(assignments), file=stream)
        for index, assignment in enumerate(assignments):
            print(index, len(assignment), *(x for pair in sorted(assignment.items()) for x in pair),
                  file=stream)
    execute([ENGINE, "score", puzzle_path, plan, result, end, keys, arc_limit], end)
    with result.open() as stream:
        scores = [dict(index=int(row["index"]), reads=int(row["reads"]), anchors=int(row["anchors"]),
                       arcs=int(row["arcs"]), status=row["status"],
                       cpu_seconds=float(row["cpu_seconds"]), build_cpu_seconds=float(row["build_cpu_seconds"]))
                  for row in csv.DictReader(stream, delimiter="\t")]
    assert [row["index"] for row in scores] == list(range(len(assignments)))
    assert all(0 <= row["arcs"] <= arc_limit for row in scores)
    return scores, keys


def calibrate():
    end = end_for("STAGE0")
    assert read(receipt("STAGE0_REPLAYS"))["status"] == "PASS"
    build_engine(end)
    calibration = {}
    for limit in CAP_OPTIONS:
        scores = []
        for tag in PILOT_DECKS:
            rows, keys = score_rows(f"calibration_{tag}_{limit}", puzzle(tag),
                                    [{}] * CALIBRATION_REPEATS, limit, end)
            assert not keys.stat().st_size
            outcomes = {(row["reads"], row["anchors"], row["arcs"], row["status"]) for row in rows}
            assert len(outcomes) == 1
            scores.extend(rows)
        calibration[limit] = dict(median_cpu_seconds=statistics.median(row["cpu_seconds"] for row in scores),
                                  calls=scores)
    arc_limit = min(calibration, key=lambda limit: (
        abs(calibration[limit]["median_cpu_seconds"] - TARGET_SECONDS), limit))
    freeze = clock("PILOT_FREEZE", status="FROZEN", solver="cd1917-v1 with pi1920-v1 arc stop",
                   sources=[pin(path) for path in SOURCES], native=pin(ENGINE), build=BUILD,
                   generated_includes=[pin(WORK / f"bf1922_{part}.inc") for part in ("inner", "pool")],
                   intake=pin(receipt("STAGE0_REPLAYS")), score="Maximum chronological unique reads. "
                   "Anchors, statuses and CPU recorded separately, without score tie breaks.",
                   arc_limit=arc_limit, calibration=calibration, prefixes=PREFIXES, next_rows=3,
                   seed=PILOT_SEED, wrong_sets_per_pool=REPEATS,
                   pool="Frozen pi1920-v1 unconditioned root pool with fixed row 0. "
                   "Uniform without replacement excluding the planted set. "
                   "Route and legal panels sampled independently.",
                   shuffle="Identical 401 assignments on the archived glyph shuffle, "
                   "at k=13 on the first next row in frequency order, one cell per deck.",
                   rank="1 + number of wrong scores >= the planted score. "
                   "Top 5% is worst tie rank <=10/201, with the route panel primary. "
                   "Legal and pooled ranks are diagnostics.",
                   gate="At least four of six route cells at k>=6 pass on each plant, "
                   "and neither matched shuffled route cell passes.")
    assert awake() < end
    clock("STAGE0", status="PASS", freeze=pin(receipt("PILOT_FREEZE")), arc_limit=arc_limit,
          calibration_median_cpu_seconds=calibration[arc_limit]["median_cpu_seconds"],
          total_solver_cpu_seconds=sum(row["cpu_seconds"] for x in calibration.values() for row in x["calls"]),
          engine=freeze["native"])


def route_samples(tag, cells, end):
    plan = WORK / f"bf1922_{tag}_route_pool.plan"
    result = WORK / f"bf1922_{tag}_route_pool.tsv"
    with plan.open("w") as stream:
        print(len(cells), file=stream)
        for index, cell in enumerate(cells):
            print(index, cell["row"], cell["true"], REPEATS, cell["seed"], file=stream)
    execute([ENGINE, "pool", puzzle(tag), plan, result, end], end)
    archive = read(PI / "pi1920_plant_FA-480_DECISION.json")
    archived_sizes = archive["engine"]["candidate_counts"]
    with result.open() as stream:
        header = next(stream).split()
        assert header == ["index", "row", "pool_size", "true_present", "candidates"]
        for index, (line, cell) in enumerate(zip(stream, cells, strict=True)):
            ordinal, row, size, present, *drawn = map(int, line.split())
            assert ordinal == index and row == cell["row"]
            assert present == 1 and len(set(drawn)) == REPEATS and cell["true"] not in drawn
            if tag == "FA-480":
                assert size == archived_sizes[row]
            cell.update(route_size=size, route=drawn)
    return pin(result)


def legal_samples(n, planted, seed):
    rng = Random(seed)
    widths = (0, 2, 3, 4)
    weights = tuple(comb(n, width) for width in widths)
    size = sum(weights)
    draws = {}
    while len(draws) < REPEATS:
        draw = rng.randrange(size)
        for width, weight in zip(widths, weights, strict=True):
            if draw < weight:
                value = pack(sorted(rng.sample(range(n), width)))
                break
            draw -= weight
        if value != planted:
            draws[value] = None
    return list(draws), size


def make_cells(tag, seed_base, end):
    packet, truth, _ = load_case(tag)
    inputs = read(receipt("STAGE0_REPLAYS"))["plant_inputs"][tag]
    frequency = inputs["frequency_order"]
    planted = [pack(support(row)) for row in truth["T"]]
    cells = []
    for k in PREFIXES:
        for offset in range(3):
            row = frequency[k + offset]
            seed = seed_base + len(cells) * 2
            legal, legal_size = legal_samples(packet["n"], planted[row], seed + 1)
            cells.append(dict(k=k, offset=offset, row=row, true=planted[row], seed=seed,
                              prefix={r: planted[r] for r in frequency[:k]},
                              legal=legal, legal_size=legal_size))
    pool_pin = route_samples(tag, cells, end)
    return cells, pool_pin


def panel_rank(true_score, competitors):
    higher = sum(score > true_score for score in competitors)
    tied = competitors.count(true_score)
    rank = 1 + higher + tied
    count = 1 + len(competitors)
    return dict(higher=higher, tied=tied, best_rank=1 + higher, worst_rank=rank,
                count=count, top_five_percent=20 * rank <= count)


def grade_witnesses(packet, truth, keys, scores, assignments, shuffled):
    grades = []
    with keys.open() as stream:
        for line in stream:
            index, raw = line.split("\t", 1)
            index = int(index)
            key = json.loads(raw)
            assert key["q"] == truth["q"]
            assert all(pack(support(key["T"][row])) == value for row, value in assignments[index].items())
            physical = audit(packet, key)
            assert physical["messages"] == 9 and physical["letters"] == 1027
            correct = sum(got == want for result, known in zip(key["plaintext"], truth["plaintext"], strict=True)
                          for got, want in zip(result, known, strict=True))
            grades.append(dict(index=index, plant_letters_correct=None if shuffled else correct,
                               replay_messages=physical["messages"], replay_letters=physical["letters"]))
    assert [row["index"] for row in grades] == [row["index"] for row in scores if row["status"] == "KEY"]
    return grades


def evaluate(tag, cells, limit, end, writer, shuffled=False):
    name = f"{tag}_shuffle" if shuffled else tag
    packet, truth, _ = load_case(tag)
    if shuffled:
        spec = read(receipt("STAGE0_REPLAYS"))["plant_inputs"][tag]["shuffle"]["packet"]
        verify(spec)
        packet = read(ROOT / spec["path"])
    trials = []
    for cell in cells:
        for panel in ("true", "route", "legal"):
            candidates = [cell["true"]] if panel == "true" else cell[panel]
            for candidate in candidates:
                trials.append((cell, panel, candidate))
    assignments = [cell["prefix"] | {cell["row"]: candidate} for cell, _, candidate in trials]
    scores, keys = score_rows(name, puzzle(tag, shuffled), assignments, limit, end)
    metrics = ("reads", "anchors", "arcs", "status", "cpu_seconds", "build_cpu_seconds")
    by_cell = {}
    for (cell, panel, candidate), score in zip(trials, scores, strict=True):
        label = (cell["k"], cell["row"])
        by_cell.setdefault(label, {}).setdefault(panel, []).append(score["reads"])
        writer.writerow([name, cell["k"], cell["row"], panel, score["index"],
                         ",".join(map(str, unpack(candidate))), *(score[field] for field in metrics)])
    summaries = []
    for cell in cells:
        values = by_cell[cell["k"], cell["row"]]
        true_score, = values["true"]
        panels = {panel: panel_rank(true_score, competitors) for panel, competitors in
                  (("route", values["route"]), ("legal", values["legal"]),
                   ("combined", values["route"] + values["legal"]))}
        summaries.append(dict(k=cell["k"], row=cell["row"], true_positions=unpack(cell["true"]),
                              prefix_rows=list(cell["prefix"]), true_score=true_score, ranks=panels,
                              route_pool_size=cell["route_size"], legal_pool_size=cell["legal_size"],
                              route_score_histogram=dict(Counter(values["route"])),
                              legal_score_histogram=dict(Counter(values["legal"]))))
    grades = grade_witnesses(packet, truth, keys, scores, assignments, shuffled)
    return dict(cells=summaries, calls=len(scores), total_arcs=sum(row["arcs"] for row in scores),
                cpu_seconds=sum(row["cpu_seconds"] for row in scores),
                median_cpu_seconds=statistics.median(row["cpu_seconds"] for row in scores),
                build_cpu_seconds=sum(row["build_cpu_seconds"] for row in scores),
                statuses=dict(Counter(row["status"] for row in scores)), witnesses=grades,
                witness_file=pin(keys))


def pilot():
    end = begin("STAGE1", 2400)
    config = read(receipt("PILOT_FREEZE"))
    assert read(receipt("STAGE0"))["status"] == "PASS" and config["status"] == "FROZEN"
    for item in (*config["sources"], *config["generated_includes"], config["native"], config["intake"]):
        verify(item)
    table = OUT / "bf1922_PILOT_SCORES.tsv"
    outcomes = {}
    with table.open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("case", "k", "row", "panel", "call_index", "positions", "reads",
                         "anchors", "arcs", "status", "cpu_seconds", "build_cpu_seconds"))
        for index, tag in enumerate(PILOT_DECKS):
            cells, pool_pin = make_cells(tag, PILOT_SEED + index * 1000, end)
            plant = evaluate(tag, cells, config["arc_limit"], end, writer)
            chosen = [cell for cell in cells if (cell["k"], cell["offset"]) ==
                      (SHUFFLE_PREFIX, SHUFFLE_OFFSET)]
            shuffle = evaluate(tag, chosen, config["arc_limit"], end, writer, shuffled=True)
            passes = sum(row["ranks"]["route"]["top_five_percent"] for row in plant["cells"] if row["k"] >= 6)
            shuffle_passes = sum(row["ranks"]["route"]["top_five_percent"] for row in shuffle["cells"])
            outcomes[tag] = dict(plant=plant, shuffle=shuffle, primary_top5=passes, primary_total=6,
                                 shuffle_top5=shuffle_passes, route_draws=pool_pin)
            stream.flush()
            clock(f"STAGE1_{tag}", status="CHECKPOINT", **outcomes[tag])
    passes = all(case["primary_top5"] >= 4 and case["shuffle_top5"] == 0 for case in outcomes.values())
    assert awake() < end
    clock("STAGE1", status="ADMIT" if passes else "HOLD", cases=outcomes, table=pin(table),
          calls=sum(case[arm]["calls"] for case in outcomes.values() for arm in ("plant", "shuffle")),
          total_solver_cpu_seconds=sum(case[arm]["cpu_seconds"] for case in outcomes.values()
                                       for arm in ("plant", "shuffle")))


if __name__ == "__main__":
    environment(WORK / "bf1922_tmp")
    {"calibrate": calibrate, "pilot": pilot}[sys.argv[1]]()
