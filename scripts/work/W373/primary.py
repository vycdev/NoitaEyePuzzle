"""Run the frozen W373 literal seam test and its whole-menu controls."""

import argparse
import json
from collections import Counter
from pathlib import Path
import random
from time import perf_counter

from framing import PANELS, ROOT, load
from inscription import MODES, evaluate, inspect, menu, source


OUT = ROOT / "results/work/W373/primary.json"
PERMUTATION_SEED = 20261203373
PLANT_SEED = 20261203374
DRAWS = 999


def reduce_counts(result):
    return tuple(sum(result[mode][pair][field] for mode in MODES for pair in "AB")
                 for field in ("compatible", "qualified", "unique_transfers"))


def run_menu(bodies, breaks, all_units, record=False):
    return {mode: {pair: evaluate(bodies, lines, menu(bodies, breaks, lines), mode, record)
                   for pair, lines in all_units[mode].items()} for mode in MODES}


def wrong_units(units):
    return {mode: {pair: (units[mode][pair][0], units[mode][other][1])
                   for pair, other in ("AB", "BA")} for mode in MODES}


def permute(units, rng):
    shuffled = {mode: {} for mode in MODES}
    for pair in "AB":
        for mode in MODES:
            candidate = [list(line) for line in units[mode][pair]]
            for line in candidate:
                rng.shuffle(line)
            shuffled[mode][pair] = tuple(map(tuple, candidate))
    return shuffled


def fill(length, rng):
    tape = []
    for _ in range(length):
        candidate = rng.randrange(83 if not tape else 82)
        tape.append(candidate + int(bool(tape) and candidate >= tape[-1]))
    return tape


def plant(bodies, breaks, lines, rng, disjoint=False):
    placements = menu(bodies, breaks, lines)
    first = rng.choice([p for p in placements if p.arm == "native"])
    second = rng.choice([p for p in placements if p.arm == "cell24" and p.panel != first.panel])
    planted = {panel: fill(len(bodies[panel]), rng) for panel in PANELS}
    plain = lines[0] + lines[1]
    names = tuple(dict.fromkeys(plain))
    charts = [dict(zip(names, rng.sample(range(83), len(names))))]
    unused = [glyph for glyph in range(83) if glyph not in charts[0].values()]
    if disjoint:
        charts.append(dict(zip(names, rng.sample(unused, len(names)))))
    for index, placement in enumerate((first, second)):
        chart = charts[index if disjoint else 0]
        planted[placement.panel][placement.start:placement.stop] = [chart[unit] for unit in plain]
    return {panel: tuple(tape) for panel, tape in planted.items()}, (first, second), charts


def plant_case(bodies, breaks, mode, lines, wrong, rng, disjoint=False):
    planted, placements, charts = plant(bodies, breaks, lines, rng, disjoint)
    full = evaluate(planted, lines, menu(planted, breaks, lines), mode, record=True)
    own = []
    for index, placement in enumerate(placements):
        tape = planted[placement.panel][placement.start:placement.stop]
        train_ok, forecasts, reached, conflict, recovered = inspect(lines, tape)
        assert train_ok and conflict is None and reached == len(forecasts)
        assert recovered == charts[index if disjoint else 0]
        stop = placement.seam + len(wrong[1])
        wrong_tape = planted[placement.panel][placement.start:stop]
        _, _, wrong_reached, wrong_conflict, _ = inspect(wrong, wrong_tape)
        own.append(dict(vars(placement), exact=True, tape=tape, forecasts=len(forecasts),
                        wrong_compatible=wrong_conflict is None, wrong_forecasts=wrong_reached,
                        wrong_conflict=wrong_conflict))
    present = any(pair == list(map(vars, placements)) for pair in full["transfers"])
    must_transfer = own[0]["forecasts"] >= (5 if mode == "letter" else 1) and not disjoint
    assert present == must_transfer
    return {"placements": own, "charts": charts, "transfer": present, "disjoint": disjoint}


def run(output):
    start = perf_counter()
    printed, units, metre = source()
    tables, breaks = load()
    bodies = {panel: tuple(cell.value for cell in table[1:]) for panel, table in tables.items()}
    assert all(tape[0] == 66 for tape in bodies.values())
    wrong = wrong_units(units)
    rng = random.Random(PLANT_SEED)
    plants = {mode: {pair: [plant_case(bodies, breaks, mode, units[mode][pair], wrong[mode][pair], rng)
                            for _ in range(6)] for pair in "AB"} for mode in MODES}
    repeated_word = (("keksi", "pinta", "kiven"), ("kiven", "viiva"))
    wrong_word = (repeated_word[0], ("kynän", "viiva"))
    word_control = plant_case(bodies, breaks, "word", repeated_word, wrong_word, rng)
    alias_control = plant_case(bodies, breaks, "letter", units["letter"]["A"], wrong["letter"]["A"], rng, True)
    observed = run_menu(bodies, breaks, units, True)
    wrong_observed = run_menu(bodies, breaks, wrong, True)
    rng = random.Random(PERMUTATION_SEED)
    hist = Counter()
    unchanged = 0
    rows = []
    for _ in range(DRAWS):
        shuffled = permute(units, rng)
        unchanged += shuffled == units
        counts = reduce_counts(run_menu(bodies, breaks, shuffled))
        hist[counts] += 1
        rows.append(counts)
    binary = reduce_counts(observed)[2] > 0
    at_least = sum(counts[2] > 0 or not binary for counts in rows)
    data = {
        "source": {"printed": printed, "units": units, "metre": metre},
        "framing": {panel: {"raw_length": len(tables[panel]), "body_length": len(bodies[panel]),
                            "body_seams": breaks[panel],
                            "adjacent_equalities": sum(x == y for x, y in zip(bodies[panel], bodies[panel][1:]))}
                    for panel in PANELS},
        "observed": observed, "wrong_continuations": wrong_observed,
        "plants": plants, "repeated_word_control": word_control, "disjoint_chart_control": alias_control,
        "null": {"seed": PERMUTATION_SEED, "n": DRAWS, "unchanged_joint": unchanged,
                 "joint_histogram": [list(counts) + [n] for counts, n in sorted(hist.items())],
                 "draw_counts": rows, "any_transfer": sum(counts[2] > 0 for counts in rows),
                 "observed_any": binary, "tail": [at_least + 1, DRAWS + 1]},
        "plant_seed": PLANT_SEED, "runtime_seconds": perf_counter() - start,
    }
    output.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"framing": data["framing"], "metre": metre, "null_histogram": data["null"]["joint_histogram"],
                      "observed": {mode: {pair: {key: value for key, value in item.items()
                                                 if key not in ("cases", "transfers")}
                                          for pair, item in observed[mode].items()} for mode in MODES},
                      "runtime_seconds": data["runtime_seconds"]}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    run(parser.parse_args().output)
