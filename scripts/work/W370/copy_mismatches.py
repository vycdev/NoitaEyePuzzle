"""Certify a lower bound on mismatched source pairs in the W370 copy windows."""

import random
from collections import defaultdict
from itertools import combinations
from time import perf_counter, process_time

import copy_constraints as copies
import model
import run

FIELD = 83
PLANT_SEED = 20261211370
CPU_BUDGET = 240


def equation(earlier, current):
    a, b = earlier
    c, d = current
    row = {}
    for symbol, coefficient in ((d, 1), (c, -1), (b, -1), (a, 1)):
        copies.add(row, {symbol: coefficient}, 1, FIELD)
    return row


def anonymous_equations(windows):
    return [equation(earlier, current) for window in windows
            for earlier, current in zip(window, window[5:])]


def physical_equations(windows, coordinates):
    rows = []
    sites = []
    seen = set()
    for window, (left, a, right, b, size) in zip(windows, coordinates):
        assert len(window) == size
        for t in range(5, size):
            position = ((left, a + t), (right, b + t))
            unordered_pair = tuple(sorted(position))
            if unordered_pair in seen:
                continue
            seen.add(unordered_pair)
            sites.append(position)
            rows.append(equation(window[t - 5], window[t]))
    return rows, sites


def physical_audit(equations, sites, physical):
    named = dict(zip(run.NICKNAMES, physical))

    def glyph(panel, canonical_index):
        _, coordinates, _, rows = named[panel]
        triangle = coordinates[canonical_index + 1]
        a, b, c = (rows[r][col] for r, col in triangle)
        return c + 5*b + 25*a

    rebuilt = []
    for (left, a), (right, b) in sites:
        earlier = glyph(left, a - 5), glyph(right, b - 5)
        current = glyph(left, a), glyph(right, b)
        rebuilt.append(equation(earlier, current))
    assert rebuilt == equations
    return rebuilt


def least_support_witness(rows, active):
    basis = {}
    labels = set()
    for index in active:
        row = rows[index]
        labels.update(row)
        residual, used = copies.row_reduce(row, basis, FIELD)
        provenance = {index: 1}
        copies.add(provenance, used, -1, FIELD)
        copies.insert(residual, provenance, basis, FIELD)
    normal_forms = defaultdict(list)
    for label in sorted(labels):
        residual, proof = copies.row_reduce({label: 1}, basis, FIELD)
        normal_forms[tuple(sorted(residual.items()))].append((label, proof))
    best = None
    for group in normal_forms.values():
        for (a, proof_a), (b, proof_b) in combinations(group, 2):
            coefficients = proof_b.copy()
            copies.add(coefficients, proof_a, -1, FIELD)
            candidate = len(coefficients), (a, b), tuple(sorted(coefficients.items()))
            if best is None or candidate < best:
                best = candidate
    if best is None:
        return None
    return {"glyph_pair": best[1], "coefficients": best[2]}


def verify_packing(rows, proofs):
    used = set()
    for proof in proofs:
        a, b = proof["glyph_pair"]
        row = defaultdict(int)
        assert a != b and proof["coefficients"]
        for index, coefficient in proof["coefficients"]:
            assert 0 < coefficient < 83 and 0 <= index < len(rows) and index not in used
            used.add(index)
            for key, value in rows[index].items():
                row[key] += value * coefficient
        reduced = {key: value % 83 for key, value in row.items() if value % 83}
        assert reduced == {a: 82, b: 1}


def pack(rows, deadline):
    orderings = {
        "forward": list(range(len(rows))),
        "reverse": list(reversed(range(len(rows)))),
        "odd_even": list(range(1, len(rows), 2)) + list(range(0, len(rows), 2)),
    }
    results = {}
    cap = False
    for name, order in orderings.items():
        active = order.copy()
        proofs = []
        while active:
            if process_time() >= deadline:
                cap = True
                break
            witness = least_support_witness(rows, active)
            if witness is None:
                break
            proofs.append(witness)
            erase = {index for index, _ in witness["coefficients"]}
            assert erase
            active = [index for index in active if index not in erase]
        verify_packing(rows, proofs)
        results[name] = proofs
        if cap:
            break
    return results, cap


def qualify():
    rng = random.Random(PLANT_SEED)
    observations = []
    for trial in range(16):
        mismatch_count = (0, 1, 2, 4)[trial % 4]
        chart = list(range(83))
        rng.shuffle(chart)
        increment = rng.randrange(83)
        targets = set(rng.sample([(i, t) for i, (_, _, _, _, size) in enumerate(copies.TRIMMED)
                                  for t in range(5, size)], mismatch_count))
        windows = []
        for i, (_, _, _, _, size) in enumerate(copies.TRIMMED):
            prose = run.PROSE["FI" if (trial + i) % 2 else "EN"]
            start = rng.randrange(len(prose) - size + 1)
            base = [model.RANK[c] for c in prose[start:start+size]]
            amended = [((p + rng.randrange(1, 83)) % 83 if (i, t) in targets else p)
                       for t, p in enumerate(base)]
            a = copies.emit(base, chart, rng.choices(range(83), k=5), increment)
            b = copies.emit(amended, chart, rng.choices(range(83), k=5), increment)
            windows.append(tuple(zip(a, b)))
        rows = anonymous_equations(windows)
        planted = {glyph: q for q, glyph in enumerate(chart)}
        actual = sum(sum(planted[glyph]*weight for glyph, weight in row.items()) % FIELD != 0
                     for row in rows)
        assert actual == mismatch_count
        proofs, cap = pack(rows, process_time() + CPU_BUDGET)
        assert not cap
        strongest = max(map(len, proofs.values()))
        assert strongest <= actual
        observations.append({"planted_mismatches": actual, "certified_lower_bound": strongest})
    rows = [equation((0, 0), (3, 5))]
    results, _ = pack(rows, process_time() + CPU_BUDGET)
    witness = results["forward"][0]
    changed = {"glyph_pair": witness["glyph_pair"], "coefficients": ((0, 2),)}
    try:
        verify_packing(rows, [changed])
    except AssertionError:
        pass
    else:
        raise AssertionError("Corrupted support certificate accepted")
    return observations


def main():
    start_utc, start = run.now(), perf_counter()
    qualified = qualify()
    eyes, _, _, physical = run.read_eyes()
    deadline = process_time() + CPU_BUDGET
    pooled = {}
    for name, coordinates in (("original", copies.ORIGINAL), ("trimmed", copies.TRIMMED)):
        windows = copies.slices(eyes, coordinates)
        rows, sites = physical_equations(windows, coordinates)
        rebuilt = physical_audit(rows, sites, physical)
        results, cap = pack(rows, deadline)
        for proofs in results.values():
            verify_packing(rebuilt, proofs)
        pooled[name] = {"unique_comparisons": len(rows), "sites": sites, "cap": cap, "packings": results}
    null_rng = random.Random(copies.NULL_SEED)
    nulls = []
    original = copies.slices(eyes, copies.TRIMMED)
    for _ in range(39):
        if process_time() >= deadline:
            break
        sample = tuple(tuple(null_rng.sample(window, len(window))) for window in original)
        rows = anonymous_equations(sample)
        results, cap = pack(rows, deadline)
        nulls.append({"bounds": {order: len(proofs) for order, proofs in results.items()}, "cap": cap})
    run.dump(run.RESULTS / "mismatches.json", {
        "start_utc": start_utc, "end_utc": run.now(), "wall_seconds": perf_counter() - start,
        "plant_seed": PLANT_SEED, "null_seed": copies.NULL_SEED, "cpu_budget": CPU_BUDGET,
        "qualification": qualified, "bad_proof_rejected": True, "pooled": pooled, "controls": nulls,
    })
    print({"eyes": {key: {order: len(proofs) for order, proofs in row["packings"].items()}
                    for key, row in pooled.items()}, "controls_completed": len(nulls)})


if __name__ == "__main__":
    main()
