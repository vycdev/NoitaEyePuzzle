"""Price every unrestricted column while solving a much smaller working menu."""

from argparse import ArgumentParser
from pathlib import Path
import sys
import hashlib
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp

from bags import ARMS, BULK, OUT, bounded, csv_bodies, groups_at, physical_bodies, read_json
from bags import write_json
sys.path.insert(0, str(Path(__file__).resolve().parent))
from structure import literal_forms, matrix_for

UNIT = 1_000_000


def codes(data):
    result = np.zeros(len(data), dtype=np.uint64)
    for position in range(data.shape[1]):
        result = (result << 8) | data[:, position]
    return result


def code_for(bag):
    row = bytes([len(bag), *bag, *([255] * (5 - len(bag)))])
    return int.from_bytes(row, "big")


def faster_costs(data, strict):
    values = codes(data)
    desired = np.asarray(sorted(code_for(bag) for bag in strict), dtype=np.uint64)
    idx = np.searchsorted(desired, values)
    cost = (desired[np.minimum(idx, len(desired) - 1)] != values).astype(np.int64)
    assert np.count_nonzero(cost == 0) == len(strict)
    return cost


def unpack(data, indices):
    return [tuple(map(int, data[i, 1:1 + data[i, 0]])) for i in indices]


def round_prices(data, costs, dual, k):
    weights = np.zeros(256, dtype=np.int64)
    weights[:83] = np.rint(dual[:83] * UNIT).astype(np.int64)
    residual = costs * UNIT
    for j in range(1, data.shape[1]):
        residual -= weights[data[:, j]]
    price = int(residual.min())
    total = int(weights.sum()) + k * price
    proof = {"weights": weights[:83].tolist(), "price": price, "slots": k,
             "scale": UNIT, "total": total, "lower_bound": (total + UNIT - 1) // UNIT}
    return proof, residual


def verify(data, costs, bound):
    padded = np.zeros(256, dtype=np.int64)
    padded[:83] = bound["weights"]
    cap = min(int((costs[i:i + 65536] * UNIT -
                   padded[data[i:i + 65536, 1:]].sum(axis=1)).min())
              for i in range(0, len(data), 65536))
    assert cap == bound["price"]
    total = int(sum(bound["weights"])) + bound["slots"] * cap
    assert total == bound["total"] and (total + UNIT - 1) // UNIT == bound["lower_bound"]


def sample_witness(arm, utc):
    start = time.process_time()
    strict = set(map(tuple, read_json(BULK / f"{arm}_csv_strict.json")))
    files = [BULK / f"native_{arm}_{route}_2.bin" for route in ("physical", "csv")]
    menus = [np.fromfile(path, dtype=np.uint8).reshape((-1, 6)) for path in files]
    data, replay = menus
    assert np.array_equal(data, replay)
    rng = np.random.default_rng(277950 + ARMS[arm])
    sample = data[rng.choice(len(data), size=24576, replace=False)]
    sampled = unpack(sample, range(len(sample)))
    alphabet = (1 << 83) - 1
    indexed = [[] for _ in range(83)]
    for bag in [*sampled, *sorted(strict)]:
        if len(bag) < 2:
            continue
        bits = sum(1 << a for a in bag)
        for label in bag:
            indexed[label].append((bits, bag))
    smallest = [(a,) for a in range(83)]
    for attempt in range(5):
        uncovered = alphabet
        cover = []
        order = rng.permutation(83).tolist()
        while uncovered:
            scans = [[(bits, bag) for bits, bag in indexed[a] if bits & uncovered == bits]
                     for a in order if uncovered & (1 << a)]
            labels = [a for a in order if uncovered & (1 << a)]
            pivot = min(range(len(labels)), key=lambda j: len(scans[j]))
            if not scans[pivot]:
                atom = labels[pivot]
                cover.append((atom,))
                uncovered ^= 1 << atom
                continue
            scale = {a: 1 / (1 + len(groups)) for a, groups in zip(labels, scans, strict=True)}
            bits, bag = max(scans[pivot], key=lambda row: (
                len(row[1]), sum(scale[a] for a in row[1]), row[1] in strict,
                rng.random() if attempt else 0))
            cover.append(bag)
            uncovered ^= bits
        if len(cover) < len(smallest):
            smallest = cover
        if len(smallest) <= 27:
            break
    cover = smallest
    if len(cover) > 27:
        write_json(OUT / f"sample_{arm}.json", {"utc": utc, "arm": arm, "sample": len(sample),
                                               "best_sample_bags": len(cover), "grade": "UNKNOWN",
                                               "cpu_seconds": time.process_time() - start})
        print(arm, "sample witness did not reach 27 bags", len(cover), flush=True)
        return
    while len(cover) < 27:
        choices = [(int((bag[0],) in strict) + int(bag[1:] in strict) - int(bag in strict),
                    len(bag), i) for i, bag in enumerate(cover) if len(bag) > 1]
        _, _, column = max(choices)
        bag = cover.pop(column)
        cover.extend(((bag[0],), bag[1:]))
    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv
    witness = literal_forms(physical, csv, groups_at(physical, ARMS[arm]), cover, strict)
    result = {"utc": utc, "arm": arm, "complete_catalog_rows": len(data),
              "sha256": hashlib.sha256(data.tobytes()).hexdigest(),
              "catalog_counts_by_size": np.bincount(data[:, 0], minlength=6)[1:].tolist(),
              "sample": len(sample), "witness": witness, "cpu_seconds": time.process_time() - start}
    write_json(OUT / f"sample_{arm}.json", result)
    print(arm, "verified sample witness", witness["genuine_exceptions"], result["cpu_seconds"],
          flush=True)


def greedy_witness(arm, utc):
    start = time.process_time()
    from fixtures import all_partitions

    strict = set(map(tuple, read_json(BULK / f"{arm}_csv_strict.json")))
    rows = (BULK / f"greedy_{arm}.txt").read_text().splitlines()
    n = int(rows[0])
    if not n:
        print(arm, "constructive pass returned no complete cover", flush=True)
        return
    split = [list(map(int, row.split())) for row in rows[1:]]
    assert len(split) == n and all(len(row) == row[0] + 1 for row in split)
    cover = [tuple(row[1:]) for row in split]
    assert sorted(a for bag in cover for a in bag) == list(range(83))
    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv
    groups = groups_at(physical, ARMS[arm])
    first = literal_forms(physical, csv, groups, cover, strict)
    best = {0: (0, ())}
    for bag in cover:
        options = {}
        for k in range(1, len(bag) + 1):
            parts = (tuple(tuple(bag[a] for a in b) for b in part)
                     for part in all_partitions(len(bag), k))
            part_cost, part = min((sum(b not in strict for b in p), p) for p in parts)
            options[k] = (part_cost, part)
        next_best = {}
        for prior_k, (prior_cost, prior_part) in best.items():
            for new_k, (new_cost, new_part) in options.items():
                k = prior_k + new_k
                if k > 27:
                    continue
                candidate = (prior_cost + new_cost, prior_part + new_part)
                if k not in next_best or candidate < next_best[k]:
                    next_best[k] = candidate
        best = next_best
    n27 = None
    if 27 in best:
        cost, cover27 = best[27]
        n27 = literal_forms(physical, csv, groups, cover27, strict)
        assert n27["genuine_exceptions"] == cost
    result = {"utc": utc, "arm": arm, "classes_before_split": n,
              "base_witness": first, "27_class_witness": n27,
              "cpu_seconds": time.process_time() - start}
    write_json(OUT / f"greedy_{arm}.json", result)
    print(arm, "constructive witness", n, None if n27 is None else n27["genuine_exceptions"],
          result["cpu_seconds"], flush=True)


def small_probe(arm, utc):
    """Price a small working menu and try two bounded feasibility objectives."""
    start = time.process_time()
    strict = set(map(tuple, read_json(BULK / f"{arm}_csv_strict.json")))
    files = [BULK / f"native_{arm}_{route}_2.bin" for route in ("physical", "csv")]
    data, replay = (np.fromfile(path, dtype=np.uint8).reshape((-1, 6)) for path in files)
    assert np.array_equal(data, replay)
    costs = faster_costs(data, strict)
    rng = np.random.default_rng(277950 + ARMS[arm])
    chosen = set(np.flatnonzero(costs == 0).tolist())
    for size in (2, 3, 4, 5):
        allowed = np.flatnonzero((data[:, 0] == size) & (costs == 1))
        chosen.update(rng.choice(allowed, size=min(2048, len(allowed)), replace=False).tolist())
    selected = sorted(chosen)
    columns = unpack(data, selected)
    matrix, required = matrix_for(83, columns, 27)
    kw = {"threads": 1, "time_limit": 1.5}
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
        lp = linprog(costs[selected], A_eq=matrix, b_eq=required, bounds=(0, None),
                     method="highs", options=kw)
    proof = None
    if lp.success:
        proof, _ = round_prices(data, costs, lp.eqlin.marginals, 27)
        verify(replay, costs, proof)
    witness = None
    trials = []
    for objective in (costs[selected], np.zeros(len(selected))):
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning, message="Unrecognized options")
            best = milp(objective, integrality=np.ones(len(columns)), bounds=Bounds(0, 1),
                        constraints=LinearConstraint(matrix, required, required), options=kw)
        trials.append(int(best.status))
        if best.x is not None:
            picked = [bag for bag, x in zip(columns, best.x, strict=True) if x > 0.5]
            assert len(picked) == 27 and sorted(a for bag in picked for a in bag) == list(range(83))
            physical, csv = physical_bodies(), csv_bodies()
            assert physical == csv
            witness = literal_forms(physical, csv, groups_at(physical, ARMS[arm]), picked, strict)
            break
    result = {"utc": utc, "arm": arm, "complete_catalog_rows": len(data),
              "sha256": hashlib.sha256(data.tobytes()).hexdigest(),
              "working_columns": len(columns), "trial_statuses": trials, "certificate": proof,
              "witness": witness, "cpu_seconds": time.process_time() - start}
    write_json(OUT / f"small_probe_{arm}.json", result)
    print(arm, "small working-menu witness", None if witness is None else witness["genuine_exceptions"],
          result["cpu_seconds"], flush=True)


def run(arm, utc, cpu, dual_only=False):
    start = time.process_time()
    deadline = start + cpu
    old = read_json(OUT / f"structure_{arm}.json")
    if old.get("exceptions_at_27", {}).get("value_proved"):
        print(arm, "already has an exact checked optimum", flush=True)
        return
    strict = set(map(tuple, read_json(BULK / f"{arm}_csv_strict.json")))
    names = [BULK / f"native_{arm}_{route}_2.bin" for route in ("physical", "csv")]
    data, replay = (np.fromfile(path, dtype=np.uint8).reshape((-1, 6)) for path in names)
    assert np.array_equal(data, replay)
    sha = hashlib.sha256(data.tobytes()).hexdigest()
    costs = faster_costs(data, strict)
    rng = np.random.default_rng(277950 + ARMS[arm])
    chosen = set(np.flatnonzero(costs == 0).tolist())
    for size in (2, 3, 4, 5):
        allowed = np.flatnonzero((data[:, 0] == size) & (costs == 1))
        chosen.update(rng.choice(allowed, size=min(2048, len(allowed)), replace=False).tolist())
    best, trace = None, []
    for step in range(18):
        if step and dual_only:
            time.sleep(2.5)
        if time.process_time() >= deadline - (2 if dual_only else 55):
            break
        indices = sorted(chosen)
        columns = unpack(data, indices)
        matrix, required = matrix_for(83, columns, 27)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
            result = linprog(costs[indices], A_eq=matrix, b_eq=required, bounds=(0, None),
                             method="highs",
                             options={"threads": 1, "time_limit": 1.5 if dual_only else 8})
        if not result.success:
            trace.append({"step": step, "status": int(result.status)})
            other = rng.choice(len(data), size=min(2048, len(data)), replace=False)
            chosen.update(other.tolist())
            continue
        proof, residual = round_prices(data, costs, result.eqlin.marginals, 27)
        if best is None or proof["total"] > best["total"]:
            best = proof
        # Identify violations using the trial slot price, not its repaired value.
        price = round(float(result.eqlin.marginals[83]) * UNIT)
        residual[indices] = price
        added = 0
        for size in (1, 2, 3, 4, 5):
            menu = np.flatnonzero((data[:, 0] == size) & (residual < price))
            if len(menu) > 256:
                menu = menu[np.argpartition(residual[menu], 255)[:256]]
            added += len(menu)
            chosen.update(menu.tolist())
        trace.append({"step": step, "columns": len(indices), "restricted_lp": float(result.fun),
                      "checked_bound": proof["lower_bound"], "integer_total": proof["total"],
                      "added": added})
        if not added:
            break

    if best is not None:
        verify(replay, faster_costs(replay, strict), best)

    def test(columns_index, best_witness):
        columns = unpack(data, columns_index)
        matrix, required = matrix_for(83, columns, 27)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning, message="Unrecognized options")
            fit = milp(costs[columns_index], integrality=np.ones(len(columns)),
                       bounds=Bounds(0, 1), constraints=LinearConstraint(matrix, required, required),
                       options={"threads": 1, "time_limit": max(0.1, min(75, deadline - time.process_time())),
                                "mip_rel_gap": 0.0})
        if fit.x is None:
            return best_witness, int(fit.status)
        used = [bag for bag, x in zip(columns, fit.x, strict=True) if x > 0.5]
        assert len(used) == 27 and sorted(a for bag in used for a in bag) == list(range(83))
        cost = sum(bag not in strict for bag in used)
        if best_witness is not None and best_witness["genuine_exceptions"] <= cost:
            return best_witness, int(fit.status)
        physical, csv = physical_bodies(), csv_bodies()
        assert physical == csv
        return literal_forms(physical, csv, groups_at(physical, ARMS[arm]), used, strict), int(fit.status)

    bounded(deadline)
    upper_candidates = [old.get("exceptions_at_27", {}).get("witness")]
    for filename, key in ((f"sample_{arm}.json", "witness"),
                          (f"greedy_{arm}.json", "27_class_witness")):
        path = OUT / filename
        if path.exists():
            upper_candidates.append(read_json(path).get(key))
    upper_candidates = [w for w in upper_candidates if w is not None]
    old_witness = min(upper_candidates, key=lambda w: w["genuine_exceptions"], default=None)
    if dual_only:
        witness, solver_status = old_witness, None
    else:
        witness, solver_status = test(sorted(chosen), old_witness)
    mathematical = old["exception_floor_by_singletonization"]
    lower = max(mathematical, best["lower_bound"] if best is not None else 0)
    upper = witness["genuine_exceptions"] if witness is not None else None
    if upper is not None:
        assert lower <= upper
    info = {"utc": utc, "arm": arm, "complete_catalog_rows": len(data), "sha256": sha,
            "pricing_rounds": trace, "certificate": best, "lower_bound": lower, "upper_bound": upper,
            "witness": witness, "optimizer_status": solver_status, "exact": lower == upper,
            "cpu_seconds": time.process_time() - start}
    write_json(OUT / f"price_{arm}.json", info)
    print(arm, "unrestricted exceptions", lower, upper, "cpu", info["cpu_seconds"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("arm", choices=("first9", "first5"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=180, type=float)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--sample-only", action="store_true")
    modes.add_argument("--small-probe", action="store_true")
    modes.add_argument("--greedy-witness", action="store_true")
    modes.add_argument("--dual-only", action="store_true")
    args = parser.parse_args()
    if args.sample_only:
        sample_witness(args.arm, args.utc)
    elif args.small_probe:
        small_probe(args.arm, args.utc)
    elif args.greedy_witness:
        greedy_witness(args.arm, args.utc)
    else:
        run(args.arm, args.utc, args.cpu, args.dual_only)


if __name__ == "__main__":
    main()
