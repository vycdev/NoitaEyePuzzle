"""Reconstruct five-mark Morse candidates from physical rows."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

from replay import RESULTS, digest, physical_bodies, read_morse, repeat_null
from replay_divider_certificate import INFINITY, build_prepared, earliest_violation, shape_ids
from replay_relations import GROUPED, N, project

DECIMALS = {("." * n + "-" * (5 - n) if n <= 5 else "-" * (n - 5) + "." * (10 - n)): str(n)
            for n in range(10)}


def token(mark):
    return DECIMALS.get(mark) if len(mark) == 5 else read_morse(mark + "/")


def independent_factor(wire):
    # There is at least one full divider in every nominal candidate.
    first, last = wire.index("/"), wire.rindex("/")
    left, right = wire[:first], wire[last + 1:]
    if left and token(left) is None and not any(word.endswith(left) for word in DECIMALS):
        return False
    if right and token(right) is None and not any(word.startswith(right) for word in DECIMALS):
        return False
    return all(token(word) is not None for word in wire[first + 1:last].split("/")) if first < last else True


def closed(wire):
    if wire[-1] != "/":
        return None
    symbols = [token(word) for word in wire[:-1].split("/")]
    return "".join(symbols) if all(symbols) else None


def check_digit_table():
    from decimal_morse import DECODE

    tested = 0
    for chars in itertools.product(".-", repeat=5):
        marks = "".join(chars)
        assert token(marks) == DECODE.get(marks)
        tested += 1
    return tested


def audit(packet, orientations, mode, receipt):
    prep = build_prepared(packet, orientations)
    selected = []
    for a, b in shape_ids(mode):
        if all(earliest_violation(up[a] | down[b], length, 5) == INFINITY for length, up, down in prep):
            selected.append((a, b))
    assert [list(pair) for pair in selected] == receipt["shapes"]
    records = {"factor": [], "strict": [], "even": []}
    first = Counter()
    visited = 0
    for i, j in selected:
        for a, b in itertools.product(GROUPED[i][1], GROUPED[j][1]):
            identifier = a * N + b
            visited += 1
            accepted = []
            for index, (body, flags) in enumerate(zip(packet, orientations)):
                wire = project(body, flags, a, b)
                if not independent_factor(wire):
                    first[index] += 1
                    break
                accepted.append(closed(wire))
            else:
                records["factor"].append(identifier)
                if all(text is not None for text in accepted):
                    records["strict"].append(identifier)
                    if all(len(text) % 2 == 0 for text in accepted):
                        records["even"].append(identifier)
    assert visited == receipt["expanded_settings"]
    assert first == {int(key): val for key, val in receipt["first_failed_factor_histogram"].items()}
    assert {name: sorted(values) for name, values in records.items()} == receipt["survivors"]
    return {name: len(values) for name, values in records.items()}


def main():
    before = perf_counter()
    physical, orientations = physical_bodies()
    receipt = json.loads((RESULTS / "decimal.json").read_text(encoding="utf-8"))
    results = {"five_mark_patterns_crosschecked": check_digit_table()}
    for mode in ("split", "relation"):
        entry = receipt[mode]
        observed = audit(physical, orientations, mode, entry["target"])
        rng = random.Random(227120404)
        tests = []
        for row in entry["nulls"]:
            packet = [repeat_null(body, rng, flags, draws)
                      for body, flags, draws in zip(physical, orientations, row["draws"])]
            assert digest(packet) == row["sha"]
            tests.append(audit(packet, orientations, mode, row["scan"]))
        for grade, value in observed.items():
            assert entry["tails"][grade] == [1 + sum(test[grade] >= value for test in tests), 1 + len(tests)]
        results[mode] = {"target": observed, "nulls": len(tests)}
    results["seconds"] = perf_counter() - before
    (RESULTS / "replay_decimal.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results))


if __name__ == "__main__":
    main()
