"""Use row, column and Hall bounds without producing any chart assignment."""

import json
import random
import time
from itertools import combinations, permutations, product
from pathlib import Path

import alphabet_bound
import atlas_followup as diagnostic
import physical
import profile_bound
import trial


FIELD = trial.MODULUS
SEED = 20261203103
PROFILE = frozenset(trial.RANK[c] for c in profile_bound.PROFILES[-1])


def costs(bodies, offsets, table):
    rows = []
    for stamps in profile_bound.mask_buckets(bodies, offsets):
        counts = [len(stamps)] * FIELD
        for stamp in stamps:
            for rank in table[stamp]:
                counts[rank] -= 1
        rows.append(tuple(counts))
    return tuple(rows)


def physical_costs(bodies, offsets):
    events = [[] for _ in range(FIELD)]
    for body in bodies:
        for position, glyph in enumerate(body):
            events[glyph].append(position)
    return tuple(
        tuple(sum((rank - offsets[t]) % FIELD not in PROFILE for t in times) for rank in range(FIELD))
        for times in events
    )


def reductions(matrix):
    row_floors = tuple(map(min, matrix))
    row_residuals = tuple(tuple(value - floor for value in row) for row, floor in zip(matrix, row_floors))
    col_floors = tuple(map(min, zip(*row_residuals)))
    residuals = tuple(tuple(value - floor for value, floor in zip(row, col_floors)) for row in row_residuals)
    return sum(row_floors), sum(col_floors), residuals


def first_hall_shortage(choices):
    whole = set().union(*choices)
    if len(whole) < len(choices):
        return tuple(range(len(choices))), len(whole)
    for size in range(1, min(4, len(choices)) + 1):
        candidates = [i for i, neighbors in enumerate(choices) if len(neighbors) < size]
        for subset in combinations(candidates, size):
            union = set().union(*(choices[i] for i in subset))
            if len(union) < size:
                return subset, len(union)
    return None


def relax(matrix):
    glyph_bound, rank_bound, residual = reductions(matrix)
    witnesses = {}
    deficit = 0
    for side, rows in (("glyphs", residual), ("ranks", tuple(zip(*residual)))):
        domains = tuple(frozenset(i for i, value in enumerate(row) if value == 0) for row in rows)
        obstruction = first_hall_shortage(domains)
        if obstruction is not None:
            vertices, neighbor_count = obstruction
            shortage = len(vertices) - neighbor_count
            witnesses[side] = {"vertices": vertices, "neighbors": neighbor_count, "deficit": shortage}
            deficit = max(deficit, shortage)
    return {
        "glyph_bound": glyph_bound,
        "additional_rank_bound": rank_bound,
        "hall_bound": deficit,
        "lower_bound": glyph_bound + rank_bound + deficit,
        "witnesses": witnesses,
    }


def replay_witnesses(matrix, receipt):
    row_sum, col_sum, reduced = reductions(matrix)
    assert row_sum == receipt["glyph_bound"] and col_sum == receipt["additional_rank_bound"]
    for side, witness in receipt["witnesses"].items():
        group = witness["vertices"]
        if side == "glyphs":
            neighbors = {r for r in range(len(matrix)) if any(reduced[g][r] == 0 for g in group)}
        else:
            neighbors = {g for g in range(len(matrix)) if any(reduced[g][r] == 0 for r in group)}
        assert len(neighbors) == witness["neighbors"]
        assert len(group) - len(neighbors) == witness["deficit"] > 0


def clocks(setting, length):
    keyword, phase = setting
    if phase == "late":
        closed = tuple(
            (trial.key_rank(keyword, t) + trial.wheel(t, "late")) % FIELD for t in range(length)
        )
        stepped = tuple(
            (distance + trial.REPLAY_ALPHABET.index(keyword[t % len(keyword)])) % FIELD
            for t, distance in enumerate(physical.wheel_steps("late", length))
        )
        return closed, stepped
    return diagnostic.literal_masks(setting, length), diagnostic.stepped_masks(setting, length)


def plant_checks(table, length):
    rng = random.Random(SEED)
    planted_toy_counts = {"planted": 0, "arbitrary": 0, "arbitrary_exact_lower_bound": 0}
    for case in range(128):
        n = 6
        matrix = [[rng.randrange(4) for _ in range(n)] for _ in range(n)]
        if case % 2 == 0:
            chart = rng.sample(range(n), n)
            for i, rank in enumerate(chart):
                matrix[i][rank] = 0
            planted_toy_counts["planted"] += 1
        else:
            planted_toy_counts["arbitrary"] += 1
        achieved = relax(matrix)
        replay_witnesses(matrix, achieved)
        optimum = min(sum(matrix[g][rank] for g, rank in enumerate(chart)) for chart in permutations(range(n)))
        assert achieved["lower_bound"] <= optimum
        if case % 2 == 0:
            assert achieved["lower_bound"] == optimum == 0
        elif achieved["lower_bound"] == optimum:
            planted_toy_counts["arbitrary_exact_lower_bound"] += 1
    hall_example = ((0, 1, 1, 1), (0, 1, 1, 1), (1, 0, 0, 0), (1, 0, 0, 0))
    witness = relax(hall_example)
    assert witness["glyph_bound"] == witness["additional_rank_bound"] == 0 and witness["hall_bound"] == 1
    replay_witnesses(hall_example, witness)

    controls = 0
    additions = bytes(sorted(r for r in PROFILE if r >= 30))
    assert len(additions) == 36
    for _, source in alphabet_bound.control_sources().items():
        sample = (additions + source[0][len(additions):],) + source[1:]
        for setting in product(trial.KEYWORDS, (0, 31, None, "late")):
            closed, stepped = clocks(setting, length)
            chart = rng.sample(range(FIELD), FIELD)
            glyphs = alphabet_bound.emit(sample, chart, stepped)
            matrix = costs(glyphs, closed, table)
            assert matrix == physical_costs(glyphs, stepped)
            assert relax(matrix)["lower_bound"] == 0
            controls += 1
    return {"toys": planted_toy_counts, "hand_hall_example": witness, "full_size_positives": controls}


def main():
    start = trial.utc_now()
    tic = time.perf_counter()
    protocol = trial.NOTE.read_text().split("### Follow-up 6", 1)[1].split("## Limits", 1)[0].split(
        "#### Follow-up 6 results", 1
    )[0]
    bodies, parents, _, _ = diagnostic.inputs()
    length = max(map(len, bodies))
    previous = json.loads((trial.RESULT / "profile_bound.json").read_text())
    old_bounds = {row["setting"]: row["lower_bounds"][-1] for row in previous["eyes"]}
    table = profile_bound.translation_table(PROFILE)
    controls = plant_checks(table, length)
    findings = {}
    for setting in diagnostic.MASK_MENU + tuple(product(trial.KEYWORDS, ("late",))):
        label = diagnostic.setting_label(setting)
        closed, stepped = clocks(setting, length)
        matrix = costs(bodies, closed, table)
        independent = physical_costs(parents, stepped)
        assert matrix == independent
        receipt = relax(matrix)
        replay_witnesses(independent, receipt)
        if label in old_bounds:
            assert receipt["glyph_bound"] == old_bounds[label]
        findings[label] = receipt
    minimum = min(row["lower_bound"] for row in findings.values())
    audit = {
        "started_utc": start,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.perf_counter() - tic,
        "protocol_sha256": trial.digest(protocol.encode()),
        "script_sha256": trial.digest(Path(__file__).read_bytes()),
        "seed": SEED,
        "controls": controls,
        "minimum_bound": minimum,
        "findings": findings,
    }
    trial.dump(trial.RESULT / "chart_bound.json", audit)
    print(json.dumps({
        "elapsed_seconds": audit["elapsed_seconds"],
        "minimum_bound": minimum,
        "remaining_zero_masks": [label for label, row in findings.items() if row["lower_bound"] == 0],
        "bounds_for_previously_zero_masks": {
            label: row for label, row in findings.items() if row["glyph_bound"] == 0
        },
    }, indent=2))


if __name__ == "__main__":
    main()
