"""Replay the saved zero bound with larger Hall cuts and no chart extraction."""

import json
import random
from itertools import permutations
from time import perf_counter

from alphabet_bound import PALETTES
import chart_capacity as proof
from larger_hall import hunt, independently_verify
import profile_cost as prior
import replay
import trial


SEED = 20261203292
STEPS = 8


def refine(matrix, physical, rows, columns):
    assert prior.feasible_potentials(physical, rows, columns)
    starting = sum(rows) + sum(columns)
    changes = []
    transposed = tuple(zip(*matrix))
    for _ in range(STEPS):
        graph = prior.zero_graph(matrix, rows, columns)
        check = prior.zero_graph(physical, rows, columns)
        assert graph == check
        witness = hunt(graph)
        independently_verify(witness, check)
        if witness["verdict"] == "unknown":
            break
        if witness["side"] == "glyph":
            increase = prior.dual_update(matrix, rows, columns, witness["vertices"], witness["eligible"])
        else:
            increase = prior.dual_update(transposed, columns, rows, witness["vertices"], witness["eligible"])
        changes.append({**witness, "increase": increase})
        assert prior.feasible_potentials(physical, rows, columns)
        assert sum(rows) + sum(columns) == starting + sum(change["increase"] for change in changes)
    return changes, witness, sum(rows) + sum(columns)


def calibration():
    rng = random.Random(SEED)
    orders = tuple(permutations(range(8)))
    for _ in range(16):
        restricted = set(rng.sample(range(8), 4))
        eligible = set(rng.sample(range(8), 3))
        matrix = tuple(tuple(rng.randint(1, 5) if col in restricted and row not in eligible else 0
                             for col in range(8)) for row in range(8))
        optimum = min(sum(matrix[glyph][rank] for glyph, rank in enumerate(order)) for order in orders)
        rows, columns = [0] * 8, [0] * 8
        cuts, _, lower = refine(matrix, matrix, rows, columns)
        assert len(cuts) == 1 and lower == optimum > 0
        _, exact = proof.algebra_check(prior.zero_graph(matrix, rows, columns), rng.getrandbits(64), dual_check=True)
        assert exact
    return 16


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibration()
    prior_path = trial.RESULT / "profile_cost.json"
    original = json.loads(prior_path.read_text(encoding="utf-8"))
    bulk_path = trial.ROOT / original["bulk"]["path"]
    assert trial.pin(bulk_path) == original["bulk"]
    bulk = json.loads(bulk_path.read_text(encoding="utf-8"))
    case = next(row for row in original["cases"] if row["profile_size"] == 41 and row["min_pair_bound"] == 0)
    setting = next(setting for setting in trial.PRIMARY if setting.label == case["setting"])
    assert setting.label == "UR-NSEW/+1"
    cached = next(row["bounds"] for row in bulk if row["setting"] == setting.label and row["profile_size"] == 41)
    palette = PALETTES[1]
    panels = trial.load_panels()
    symbols = tuple(panel[1] for panel in panels)
    glyphs = sorted({glyph for body in symbols for glyph in body})
    cipher = {name: tuple(glyphs.index(glyph) for glyph in body) for name, body in zip(trial.NAMES, symbols)}
    physical = {
        name: tuple(glyphs.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for name, (_, _, rows, layout, _) in zip(trial.NAMES, panels)
    }

    def counts(pair):
        main_matrix = [prior.body_cost(cipher[name], proof.site_stamps(cipher[name], setting), palette) for name in pair]
        replay_matrix = [prior.physical_cost(physical[name], proof.physical_stamps(physical[name], setting), palette)
                         for name in pair]
        matrix = prior.pair_cost(*main_matrix)
        independent = prior.pair_cost(*replay_matrix)
        assert matrix == independent
        return matrix, independent

    zero = [row for row in cached if row["lower_bound"] == 0]
    assert len(zero) == 1 and zero[0]["bodies"] == ["east1", "west2"]
    initial = zero[0]
    pair = initial["bodies"]
    matrix, independent = counts(pair)
    rows = initial["row_potentials"].copy()
    columns = initial["column_potentials"].copy()
    changes, terminal, refined = refine(matrix, independent, rows, columns)
    all_pairs = [{"bodies": row["bodies"], "bound": refined if row["bodies"] == pair else row["lower_bound"]}
                 for row in cached]
    minimum = min(row["bound"] for row in all_pairs)
    rng = random.Random(SEED)
    tested = []
    exact = False
    for row in all_pairs:
        if row["bound"] != minimum:
            continue
        scoped = row["bodies"]
        if scoped == pair:
            graph = prior.zero_graph(matrix, rows, columns)
        else:
            data = next(data for data in cached if data["bodies"] == scoped)
            cost, cost_replay = counts(scoped)
            assert prior.feasible_potentials(cost_replay, data["row_potentials"], data["column_potentials"])
            graph = prior.zero_graph(cost, data["row_potentials"], data["column_potentials"])
        seed = rng.getrandbits(64)
        determinants, exact = proof.algebra_check(graph, seed)
        tested.append({"bodies": scoped, "seed": seed, "residues": determinants})
        if exact:
            break
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 12 — Resolve the last zero 41-rank bound\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("profile_last_pair.py", "profile_cost.py", "larger_hall.py", "chart_capacity.py",
                         "alphabet_bound.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(prior_path), trial.pin(bulk_path)],
               "seed": SEED, "controls": controls, "profile_size": 41, "setting": setting.label,
               "pair": pair, "refined_pair_bound": refined, "remaining_minimum": minimum, "exact": exact,
               "row_potentials": rows, "column_potentials": columns, "cuts": changes,
               "last_search": terminal, "determinant_trials": tested}
    trial.dump(trial.RESULT / "profile_last_pair.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("seconds", "controls", "refined_pair_bound", "remaining_minimum", "exact")}))


if __name__ == "__main__":
    main()
