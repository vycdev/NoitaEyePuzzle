"""Extract and independently replay a smaller disclosed-cell obstruction."""

from collections import Counter
from itertools import product
from time import perf_counter, process_time

from common import DISCLOSED, ORDER, RESULTS, read_json, write_json
from cover import count_points, derive_forms, literal_count
from cyclic_fixture import restore_traces
from dose import load_templates
from prepare import read_runes


CPU_LIMIT = 420


def plane_mask(form, dimension, p):
    if dimension == 1:
        a, c = form
        return 1 << (-c * pow(a, -1, p) % p)
    a, b, c = form
    if not b:
        x = -c * pow(a, -1, p) % p
        return ((1 << p) - 1) << (x * p)
    inv = pow(b, -1, p)
    return sum(1 << (x * p + (-(a * x + c) * inv % p)) for x in range(p))


def compact_lines(forms, dimension, p):
    universe = (1 << (p ** dimension)) - 1
    masks = {form: plane_mask(form, dimension, p) for form in sorted(forms)}
    kept = []
    remaining = universe
    while remaining:
        choice = max(masks, key=lambda form: bin(masks[form] & remaining).count("1"))
        assert masks[choice] & remaining
        remaining &= ~masks[choice]
        kept.append(choice)
    for form in sorted(kept):
        trial = 0
        for other in kept:
            if other != form:
                trial |= masks[other]
        if trial == universe:
            kept.remove(form)
    assert all(
        any((sum(a * x for a, x in zip(form[:-1], point)) + form[-1]) % p == 0 for form in kept)
        for point in product(range(p), repeat=dimension)
    )
    return kept


def check_proof(cells, do_literal):
    dimension, forms, signs, parameters = derive_forms(cells, ORDER)
    assert forms is not None
    remaining, basic = count_points(forms, dimension, ORDER, proof=True)
    assert remaining == 0
    letters = sorted({b for _, b, _ in cells})
    if dimension <= 2:
        assert dimension > 0
        chosen = compact_lines(forms, dimension, ORDER)
    else:
        chosen = basic
    assert count_points(chosen, dimension, ORDER)[0] == 0
    if do_literal:
        assert literal_count(dimension, signs, parameters, ORDER) == 0

    def axis_label(value):
        if value < ORDER:
            return ("row", value)
        if value < 2 * ORDER:
            return ("output", value - ORDER)
        return ("letter", letters[value - 2 * ORDER])

    return {
        "free_letter_coordinates": [axis_label(i)[1] for i in parameters[1]],
        "gauge_letter_codes": letters[:2], "dimension": dimension,
        "distinct_vanishing_forms": len(forms), "cover_forms": len(chosen),
        "literal_points": ORDER ** dimension if do_literal else None,
        "obstructions": [{"form": form, "axis_pair": [axis_label(v) for v in forms[form]]} for form in chosen],
    }


def main():
    before, cpu = perf_counter(), process_time()
    case = next(row for row in read_json(RESULTS / "dose_cases_en.json") if row["case"] == 6)
    runes, _ = read_runes("en")
    trace = restore_traces(case, runes, load_templates())["sparse"][:DISCLOSED]
    original = sorted(set(trace))
    assert len(original) == 142
    baseline = check_proof(original, do_literal=True)
    retained = original.copy()
    changes = []
    failures = Counter()
    for i, cell in enumerate(original, 1):
        if process_time() - cpu >= CPU_LIMIT:
            failures["not_run_cpu"] = len(original) - i + 1
            break
        trial = [row for row in retained if row != cell]
        proof = derive_forms(trial, ORDER)
        assert proof is not None
        dimension, forms, _, _ = proof
        if forms is None:
            failures["dimension_too_large"] += 1
            continue
        remaining, _ = count_points(forms, dimension, ORDER)
        if remaining:
            failures["unblocked"] += 1
        else:
            retained = trial
            changes.append(cell)
        if i % 16 == 0:
            print(f"{i}/{len(original)} cells tried, {len(retained)} retained, {perf_counter() - before:.2f}s", flush=True)

    result = derive_forms(retained, ORDER)
    assert result is not None
    proof = check_proof(retained, do_literal=result[0] <= 2)
    positions = {cell: [i for i, value in enumerate(trace) if value == cell] for cell in retained}
    receipt = {
        "original": baseline, "original_cells": len(original), "retained": proof,
        "retained_cells": [{"cell": cell, "positions": positions[cell]} for cell in retained],
        "removed": changes, "failures": failures,
        "seconds": perf_counter() - before, "cpu_seconds": process_time() - cpu,
    }
    write_json(RESULTS / "compact_certificate.json", receipt)
    print(f"{len(original)} → {len(retained)} cells, cover sizes {baseline['cover_forms']} and {proof['cover_forms']}")
    print(f"{receipt['seconds']:.3f}s wall, {receipt['cpu_seconds']:.3f}s CPU, {dict(failures)}")


if __name__ == "__main__":
    main()
