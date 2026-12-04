"""Express the four new root contradictions as exact occupancy inequalities."""

from collections import Counter
from itertools import product

from projection import LENGTHS, MENU, finish, guard, limited, load, timed_sets
from replay import QuartetAccess

ORIGINAL_SCALE = 1_000_000


def occupancy_upper(row_weights, requested, group_size):
    """Bound a weighted count from valid rows and the exact binary box."""
    coefficients = [0] * (2 * group_size)
    rhs = 0
    for weight, columns, upper in row_weights:
        rhs += weight * upper
        for position, coefficient in columns.items():
            coefficients[position] += weight * coefficient
    box_minimum = sum(min(0, score - requested[col // group_size])
                      for col, score in enumerate(coefficients))
    return rhs - box_minimum


def check_arithmetic():
    constraints = [(1, {0: 1, 2: 1}, 1), (1, {1: 1, 3: 1}, 1)]
    requested = (1, 1)
    upper = occupancy_upper(constraints, requested, 2)
    truth = max(sum(bits) for bits in product((0, 1), repeat=4)
                if bits[0] + bits[2] <= 1 and bits[1] + bits[3] <= 1)
    if upper != truth or truth != 2:
        raise ValueError("Binary box occupancy calculation differs from exhaustive control")
    return {"binary_assignments": 16, "upper": upper}


def reduce_root(proof, checker, deadline):
    rows = []
    for weight, key in proof["cut"]["rows"]:
        if key[0] != "box":
            guard(deadline)
            coefficients, bound = checker.row(key, {})
            rows.append((weight, key, coefficients, bound))
    for scale in (*range(1, 129), ORIGINAL_SCALE):
        guard(deadline)
        size_weights = [0, 0]
        inequalities = []
        used = []
        for saved, key, coefficients, bound in rows:
            weight = (scale * saved + ORIGINAL_SCALE // 2) // ORIGINAL_SCALE
            if weight == 0:
                continue
            used.append([weight, key])
            if key[0] == "size":
                size_weights[key[1]] -= weight * key[2]
            else:
                inequalities.append((weight, coefficients, bound))
        if min(size_weights) <= 0:
            continue
        required = sum(weight * n for weight, n in zip(size_weights, LENGTHS, strict=True))
        upper = occupancy_upper(inequalities, size_weights, checker.n)
        if upper < required:
            return {"status": "EXACT", "scale": scale, "occupancy_weights": size_weights,
                    "required": required, "upper": upper, "rows": used,
                    "row_counts": dict(Counter(key[0] for _, key in used)),
                    "literal_conflicts": dict(checker.checked)}
    return {"status": "ORIGINAL_ROOT_ONLY"}


def main():
    start, wall, deadline = limited(180)
    times = timed_sets()
    labels = sorted(times)
    audit = load("audit")
    result = {"status": "UNKNOWN", "control": check_arithmetic(), "inequalities": []}
    try:
        for index, budgets in enumerate(MENU[:4]):
            source = load(f"split_{index}")["integer_replay"]
            if audit["replays"][index]["status"] != "INFEASIBLE_PROJECTION":
                raise ValueError("A root has not been independently replayed")
            result["inequalities"].append({
                "ceilings": [10, *budgets], "root_sha256": source["sha256"],
                **reduce_root(source["proof"], QuartetAccess(times, labels, budgets, deadline), deadline),
            })
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("occupancy", result, start, wall)


if __name__ == "__main__":
    main()
