"""Infer arrows forced by affine combinations of already registered inputs."""

import json
import time

from linear_transport import FIELD, equation, replay_rows, run_closure
from multipliers import RowSpace
from orbits import parse_maps, scan as triple_scan
from study import CAP, MENUS, OUTPUT, read_archived, save, signed_maps


def interpolate(maps, relations, deadline, reverse_order=False):
    images = signed_maps({i: dict(arrows) for i, arrows in maps.items()})
    reduced_units = [relations.reduce(equation(((x, 1),)))[0] for x in range(FIELD)]
    labels = {row: label for label, row in enumerate(reduced_units)}
    assert len(labels) == FIELD, "The relation space already identifies distinct labels."
    letters = sorted(images, reverse=reverse_order)
    all_labels = sorted(range(FIELD), reverse=reverse_order)
    trace = []
    passes = 0
    while True:
        passes += 1
        before = len(trace)
        coverage = {}
        for letter in letters:
            if time.process_time() >= deadline:
                raise TimeoutError
            arrows = images[letter]
            domain = sorted(arrows, reverse=reverse_order)
            source_space = RowSpace(FIELD)
            for label in domain:
                source_space.add(reduced_units[label], label)
            # Use a fixed snapshot for this letter. Each deduction is then checked
            # on the currently consistent partial injection before insertion.
            representations = 0
            for x in all_labels:
                if x in arrows:
                    continue
                remainder, raw = source_space.reduce(reduced_units[x])
                if any(remainder):
                    continue
                representations += 1
                coefficients = {label: weight for label, weight in raw.items() if weight}
                assert sum(coefficients.values()) % FIELD == 1
                target = equation((arrows[label], weight) for label, weight in coefficients.items())
                quotient_target = relations.reduce(target)[0]
                y = labels.get(quotient_target)
                if y is None:
                    continue
                event = {"letter": letter, "source": x, "target": y, "coefficients": coefficients}
                occupied = images[letter ^ 1].get(y)
                if occupied is not None:
                    return images, trace, {**event, "existing_source": occupied}, passes, coverage
                arrows[x] = y
                images[letter ^ 1][y] = x
                trace.append(event)
            coverage[letter] = representations
        if before == len(trace):
            return images, trace, None, passes, coverage


def replay(maps, relations, trace, conflict):
    arrows = signed_maps({i: dict(arrows) for i, arrows in maps.items()})

    def check(event):
        letter, x, y = event["letter"], event["source"], event["target"]
        coefficients = event["coefficients"]
        assert x not in arrows[letter] and sum(coefficients.values()) % FIELD == 1
        source_row = [0] * FIELD
        target_row = [0] * FIELD
        for label, weight in coefficients.items():
            source_row[label] -= weight
            target_row[arrows[letter][label]] -= weight
        source_row[x] += 1
        target_row[y] += 1
        assert not any(relations.reduce(source_row)[0]) and not any(relations.reduce(target_row)[0])
        return letter, x, y

    for event in trace:
        letter, x, y = check(event)
        assert y not in arrows[letter ^ 1]
        arrows[letter][x] = y
        arrows[letter ^ 1][y] = x
    if conflict is not None:
        letter, x, y = check(conflict)
        assert arrows[letter ^ 1][y] == conflict["existing_source"] != x
    return arrows


def test_with_space(maps, relations, deadline, reverse_relations=None):
    saturated, trace, conflict, passes, coverage = interpolate(maps, relations, deadline)
    assert replay(maps, relations, trace, conflict) == saturated
    if reverse_relations is not None:
        other, other_trace, other_conflict, _, other_coverage = interpolate(
            maps, reverse_relations, deadline, reverse_order=True,
        )
        assert replay(maps, reverse_relations, other_trace, other_conflict) == other
        assert bool(conflict) == bool(other_conflict)
        if conflict is None:
            assert saturated == other and coverage == other_coverage
    out = {
        "added_arrows": len(trace), "passes": passes, "final_representable_undefined": coverage,
        "trace": trace, "conflict": conflict,
    }
    return out, saturated


def scan(maps, coordinates=None, independent=False, run_augmented=False):
    start = time.process_time()
    deadline = start + CAP
    try:
        source, relations, collisions, arena = run_closure(maps, deadline)
        assert not collisions
        replay_rows(maps, dict(enumerate(arena)))
        other = None
        if independent:
            _, other, other_collisions, _ = run_closure(maps, deadline, reverse_order=True)
            assert not other_collisions
        out, saturated = test_with_space(maps, relations, deadline, other)
        if coordinates is not None:
            for row, _ in relations.rows.values():
                assert sum(row[i] * coordinates[i] for i in range(FIELD)) % FIELD == 0
        if out["trace"] or out["conflict"]:
            out["relation_proof"] = arena
            if run_augmented and not out["conflict"]:
                augmented, _ = triple_scan(
                    FIELD, {i: saturated[2 * i] for i in maps}, cap=deadline - time.process_time(),
                )
                out["augmented_all_length_check"] = augmented
        if time.process_time() >= deadline:
            raise TimeoutError
    except TimeoutError:
        return {"complete": False, "cpu_seconds": time.process_time() - start}, None
    out.update(complete=True, cpu_seconds=time.process_time() - start,
               relation_ranks=source["ranks"], reverse_order_replay=independent)
    return out, saturated


def constructed_control():
    rows = (
        equation(((3, 1), (0, 1), (1, -1), (2, -1))),
        equation(((13, 1), (10, 1), (11, -1), (12, -1))),
    )
    relations = RowSpace(FIELD)
    for i, row in enumerate(rows):
        relations.add(row, i)
        assert sum(label * weight for label, weight in enumerate(row)) % FIELD == 0
    deadline = time.process_time() + CAP
    clean = {0: {0: 10, 1: 11, 2: 12, 4: 14}}
    mutant = {0: {**clean[0], 4: 13}}
    accepted, state = test_with_space(clean, relations, deadline, relations)
    rejected, _ = test_with_space(mutant, relations, deadline, relations)
    assert accepted["conflict"] is None and state[0][3] == 13
    assert rejected["conflict"]["source"] == 3 and rejected["conflict"]["existing_source"] == 4
    return {"clean": accepted, "mutant": rejected}


def main():
    qualification = json.loads((OUTPUT / "controls.json").read_text())
    linear = json.loads((OUTPUT / "linear_transport.json").read_text())
    assert qualification["qualified"]
    control = constructed_control()
    plants = []
    for case in qualification["plants"]:
        coordinates = {label: value for value, label in enumerate(case["naming"])}
        maps = parse_maps(case["clean"])
        result, saturated = scan(maps, coordinates)
        assert result["complete"] and result["conflict"] is None
        for i, (a, b) in enumerate(case["coefficients"]):
            assert all(coordinates[y] == (a * coordinates[x] + b) % FIELD
                       for x, y in saturated[2 * i].items())
        # The synthetic paths and proof rows replay from the seed. Keep the
        # complete certificates for the constructed control and live menus.
        compact = {key: value for key, value in result.items() if key not in ("trace", "relation_proof")}
        plants.append({"menu": case["menu"], "case": case["case"], "result": compact})
    maps = read_archived()
    results = {}
    for menu in ("W1-E2", "A-E"):
        ids = MENUS[menu]
        result, _ = scan({i: maps[i] for i in ids}, independent=True, run_augmented=True)
        if result["complete"]:
            assert result["relation_ranks"] == linear["results"][menu]["result"]["ranks"]
        results[menu] = {"ids": ids, "result": result}
    save("interpolation.json", {"results": results, "plants": plants, "constructed_control": control,
                               "cap_cpu_seconds_per_menu": CAP})


if __name__ == "__main__":
    main()
