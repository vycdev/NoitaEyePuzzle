"""Re-estimate the exact rare null with independent conditional sampling."""

import json
import random
from fractions import Fraction
from math import comb, log, prod, sqrt
from time import perf_counter

from endpoint_support import geometry
from pooled_geometry import mutable_cells
from reset_clocks import RESULTS, dump, read_inputs
from reset_followups import open_gaps

SEED = 800820
DRAW_COUNT = 20_000
ALPHA = 0.01


def marker_masks(body, moved, starts, vector, label):
    movable = set(moved)
    forced = {pos for pos in vector if pos in movable}
    barred = {
        cell for cell in moved
        if any(cell < start and cell > previous for start, previous in zip(starts, vector))
    }
    assert not forced & barred
    available = tuple(sorted(movable - forced - barred))
    marked = body_label_count(body, moved, label)
    remaining = marked - len(forced)
    assert 0 <= remaining <= len(available)
    weight = Fraction(comb(len(available), remaining), comb(len(moved), marked))
    return forced, available, remaining, weight


def body_label_count(body, moved, label):
    return sum(body[cell] == label for cell in moved)


def estimate(body, movable, marker, forced, selectable, remaining, rng):
    fill = [body[cell] for cell in movable if body[cell] != marker]
    indexes = sorted({cell for pos in movable for cell in (pos - 1, pos) if 0 <= cell < len(body) - 1})
    current = list(body)
    accepted = 0
    for _ in range(DRAW_COUNT):
        rng.shuffle(fill)
        indicated = forced | set(rng.sample(selectable, remaining))
        filling = iter(fill)
        for pos in movable:
            current[pos] = marker if pos in indicated else next(filling)
        accepted += all(current[cell] != current[cell + 1] for cell in indexes)
    return accepted


def main():
    start = perf_counter()
    evidence = json.loads((RESULTS / "pooled_exact.json").read_text())
    exact = evidence["exact_legal_pooled_null"]
    assert exact is not None
    label = evidence["relaxed_vectors_qualifying_marker"]
    rows, bodies, _, _ = read_inputs()
    _, endpoints, _ = geometry(rows)
    movable = mutable_cells(open_gaps(bodies, rows))
    rng = random.Random(SEED)

    configs = {name: (set(), movable[name], body_label_count(bodies[name], movable[name], label), Fraction(1))
               for name in sorted(endpoints)}
    for row in exact["age_vector_counts"]:
        name, vector = row["body"], tuple(row["positions"])
        configs[name, vector] = marker_masks(bodies[name], movable[name], endpoints[name], vector, label)
    estimates = {}
    epsilon = sqrt(log(2 * len(configs) / ALPHA) / (2 * DRAW_COUNT))
    for key, (forced, selectable, remaining, probability) in configs.items():
        name = key if isinstance(key, str) else key[0]
        accepted = estimate(bodies[name], movable[name], label, forced, selectable, remaining, rng)
        rate = accepted / DRAW_COUNT
        estimates[key] = (probability, (rate, max(0, rate - epsilon), min(1, rate + epsilon)), accepted)

    numer = [0.0, 0.0, 0.0]
    relaxed = Fraction(0)
    for winner in exact["distinct_winning_layouts"]:
        keys = [(name, tuple(vector)) for name, vector in winner["positions"].items()]
        weight = prod(estimates[key][0] for key in keys)
        relaxed += weight
        for index in range(3):
            numer[index] += float(weight) * prod(estimates[key][1][index] for key in keys)
    denom = [prod(estimates[name][1][index] for name in endpoints) for index in range(3)]
    p_estimate, lo, hi = numer[0] / denom[0], numer[1] / denom[2], numer[2] / denom[1]
    relaxed_receipt = json.loads((RESULTS / "endpoint_support.json").read_text())
    assert relaxed == Fraction(relaxed_receipt["pooled_relaxed_lower_any_qualifier"]["fraction"])
    actual = float(Fraction(exact["exact"]["fraction"]))
    assert lo <= actual <= hi

    procedure = {
        "seed": SEED,
        "draws_per_setting": DRAW_COUNT,
        "settings": len(configs),
        "simultaneous_hoeffding_epsilon_per_setting": epsilon,
        "pooled_probability_point": p_estimate,
        "pooled_probability_interval_99": [lo, hi],
        "exact_probability": actual,
        "accepted": [
            {"setting": key, "draws": accepted, "relaxed_weight": str(probability), "rate": rates[0]}
            for key, (probability, rates, accepted) in estimates.items()
        ],
        "elapsed_seconds": perf_counter() - start,
    }
    dump("pooled_probability_replay.json", procedure)
    print({key: value for key, value in procedure.items() if key != "accepted"})


if __name__ == "__main__":
    main()
