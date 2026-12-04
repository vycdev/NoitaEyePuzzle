"""Bound the least ordinary-profile penalty without computing a glyph chart."""

import json
import random
from collections import Counter
from itertools import combinations, permutations
from time import perf_counter

from alphabet_bound import PALETTES
from body_frontier import checked_shortage, two_reductions
import chart_capacity as proof
import replay
import trial


SEED = 20261203291
UPDATES = 32


def zero_graph(costs, rows, columns):
    return tuple(sum(1 << rank for rank, (value, col) in enumerate(zip(entries, columns)) if value == row + col)
                 for entries, row in zip(costs, rows))


def feasible_potentials(costs, rows, columns):
    return all(value >= row + col for entries, row in zip(costs, rows)
               for value, col in zip(entries, columns))


def dual_update(cost, rows, columns, deficient, neighbours):
    eligible = set(neighbours)
    shortage = len(deficient) - len(eligible)
    uncovered = tuple(col for col in range(len(columns)) if col not in eligible)
    new_slack = min(cost[row][col] - rows[row] - columns[col] for row in deficient for col in uncovered)
    assert new_slack > 0 and shortage > 0
    for row in deficient:
        rows[row] += new_slack
    for col in eligible:
        columns[col] -= new_slack
    return new_slack * shortage


def certify_cost(costs, physical):
    assert physical == costs
    transposed = tuple(zip(*costs))
    row_floors, col_residuals = two_reductions(costs)
    col_floors, row_residuals = two_reductions(transposed)
    if sum(col_floors) + sum(row_residuals) > sum(row_floors) + sum(col_residuals):
        rows, columns = list(row_residuals), list(col_floors)
    else:
        rows, columns = list(row_floors), list(col_residuals)
    start = sum(rows) + sum(columns)
    steps = []
    for _ in range(UPDATES):
        graph = zero_graph(costs, rows, columns)
        shortage = checked_shortage(graph, graph)
        if shortage is None:
            break
        side, deficient, neighbours = shortage
        if side == "glyph":
            gain = dual_update(costs, rows, columns, deficient, neighbours)
        else:
            gain = dual_update(transposed, columns, rows, deficient, neighbours)
        steps.append(gain)
    bound = sum(rows) + sum(columns)
    assert feasible_potentials(physical, rows, columns)
    assert bound == start + sum(steps)
    return {"initial_bound": start, "lower_bound": bound, "update_gains": steps,
            "row_potentials": rows, "column_potentials": columns}


def body_cost(body, stamps, palette):
    exposures = [Counter() for _ in range(83)]
    for glyph, stamp in zip(body, stamps):
        exposures[glyph][stamp] += 1
    translated = {stamp: {(rank + stamp) % 83 for rank in palette} for stamp in set(stamps)}
    return tuple(tuple(sum(n for stamp, n in cells.items() if rank not in translated[stamp])
                       for rank in range(83)) for cells in exposures)


def physical_cost(body, stamps, palette):
    transposed = [[0] * 83 for _ in range(83)]
    for glyph, stamp in zip(body, stamps):
        for rank, row in enumerate(transposed):
            row[glyph] += (rank - stamp) % 83 not in palette
    return tuple(zip(*transposed))


def pair_cost(first, second):
    return tuple(tuple(a + b for a, b in zip(left, right)) for left, right in zip(first, second))


def calibrate():
    rng = random.Random(SEED)
    tight = 0
    for i in range(96):
        size = 6
        matrix = [[rng.randrange(6) for _ in range(size)] for _ in range(size)]
        if i % 2:
            for glyph, rank in enumerate(rng.sample(range(size), size)):
                matrix[glyph][rank] = 0
        matrix = tuple(map(tuple, matrix))
        optimum = min(sum(row[rank] for row, rank in zip(matrix, assignment)) for assignment in permutations(range(size)))
        bound = certify_cost(matrix, matrix)
        assert 0 <= bound["lower_bound"] <= optimum
        if i % 2:
            assert bound["lower_bound"] == optimum == 0
        graph = zero_graph(matrix, bound["row_potentials"], bound["column_potentials"])
        _, exact = proof.algebra_check(graph, rng.getrandbits(64), dual_check=True)
        assert not exact or bound["lower_bound"] == optimum
        tight += bound["lower_bound"] == optimum
    toy = ((0, 2, 2, 2), (0, 2, 2, 2), (2, 0, 0, 0), (2, 0, 0, 0))
    calibrated = certify_cost(toy, toy)
    assert calibrated["initial_bound"] == 0 and calibrated["lower_bound"] == 2
    supplied = 0
    for palette in PALETTES[1:3]:
        for setting in trial.PRIMARY:
            chart = rng.sample(range(83), 83)
            sequences = []
            for length in (99, 110):
                text = "".join(trial.ALPHABET[rank] for rank in rng.choices(sorted(palette), k=length))
                sequences.append(replay.encode(text, setting, trial.ALPHABET, chart, 124)[1:])
            primary = [body_cost(body, proof.site_stamps(body, setting), palette) for body in sequences]
            independent = [physical_cost(body, proof.physical_stamps(body, setting), palette) for body in sequences]
            matrix, physical = pair_cost(*primary), pair_cost(*independent)
            bound = certify_cost(matrix, physical)
            assert bound["lower_bound"] == 0
            assert all(matrix[glyph][chart.index(glyph)] == 0 for glyph in range(83))
            supplied += 1
    return {"tiny_permutation_optima": 96, "tiny_tight_bounds": tight,
            "two_glyph_shortage_control": 2, "supplied_chart_pairs": supplied}


def inspect_setting(setting, palette, bodies, physical, rng):
    primary = [body_cost(body, proof.site_stamps(body, setting), palette) for body in bodies]
    independent = [physical_cost(body, proof.physical_stamps(body, setting), palette) for body in physical]
    comparisons = []
    by_pair = []
    for left, right in combinations(range(len(bodies)), 2):
        matrix = pair_cost(primary[left], primary[right])
        check = pair_cost(independent[left], independent[right])
        bound = certify_cost(matrix, check)
        comparisons.append((left, right, bound, matrix))
        by_pair.append({"bodies": [trial.NAMES[left], trial.NAMES[right]],
                        "initial_bound": bound["initial_bound"], "lower_bound": bound["lower_bound"],
                        "updates": len(bound["update_gains"])})
    minimum = min(row["lower_bound"] for row in by_pair)
    determinant_trials = []
    best_found = False
    for left, right, bound, matrix in comparisons:
        if bound["lower_bound"] != minimum:
            continue
        seed = rng.getrandbits(64)
        graph = zero_graph(matrix, bound["row_potentials"], bound["column_potentials"])
        residues, best_found = proof.algebra_check(graph, seed)
        determinant_trials.append({"bodies": [trial.NAMES[left], trial.NAMES[right]],
                                   "seed": seed, "residues": residues})
        if best_found:
            break
    return {"setting": setting.label, "profile_size": len(palette), "min_pair_bound": minimum,
            "exact_minimum_certified": best_found, "determinant_trials": determinant_trials, "by_pair": by_pair}, [
                {"bodies": [trial.NAMES[left], trial.NAMES[right]], **bound}
                for left, right, bound, _ in comparisons
            ]


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    order = sorted({glyph for body in glyphs for glyph in body})
    indices = {glyph: index for index, glyph in enumerate(order)}
    bodies = tuple(tuple(indices[glyph] for glyph in body) for body in glyphs)
    physical = tuple(
        tuple(order.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    rng = random.Random(SEED)
    cases, certificates = [], []
    for palette in PALETTES[1:3]:
        for setting in trial.PRIMARY:
            case, duals = inspect_setting(setting, palette, bodies, physical, rng)
            cases.append(case)
            certificates.append({"setting": case["setting"], "profile_size": case["profile_size"], "bounds": duals})
    bulk = trial.dump(trial.BULK / "profile_duals.json", certificates)
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 10 — Price ordinary punctuation and digits under any bijective chart\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("profile_cost.py", "body_frontier.py", "chart_capacity.py", "alphabet_bound.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV)],
               "seed": SEED, "controls": controls, "cases": cases, "bulk": bulk}
    trial.dump(trial.RESULT / "profile_cost.json", receipt)
    print(json.dumps({"seconds": receipt["seconds"], "controls": controls,
                      "setting_minima": [(row["profile_size"], row["min_pair_bound"], row["exact_minimum_certified"])
                                         for row in cases]}))


if __name__ == "__main__":
    main()
