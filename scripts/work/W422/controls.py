"""Exhaust independent small physical decks and qualify affine proof replay."""

from itertools import combinations, permutations, product
from time import process_time

from classify import (Columns, Independent, RESULTS, difference, finish_exact, matches_original,
                      project, store, verify_cover)
from integer_frontier import qualify as integer_lifts


def traces(row, prime):
    for reset in permutations(range(prime)):
        deck = reset
        actions = []
        for glyph in row:
            shift = 0
            while deck[0] != glyph:
                deck = deck[1:] + deck[:1]
                shift += 1
            actions.append(shift)
        yield actions


def cards_oracle(rows, columns, kept, prime):
    physical = 0
    for actions in product(*(tuple(traces(row, prime)) for row in rows)):
        if all(len({actions[p][t - 1] for p, t in columns[c]}) == 1 for c in kept):
            physical += 1
    return physical


def field_oracle(forms, prime):
    variables = sorted(set().union(*forms.values()))
    panels = {p for p, _ in forms}
    groups = [tuple(card for card in forms if card[0] == p) for p in panels]
    count = 0
    for values in product(range(prime), repeat=len(variables)):
        parameters = dict(zip(variables, values))
        positions = {card: sum(parameters[v] * c for v, c in expr.items()) % prime
                     for card, expr in forms.items()}
        if all(len(set(positions[c] for c in group)) == len(group) for group in groups):
            count += 1
    return count, prime ** len(variables)


def bad(operation):
    try:
        operation()
    except (AssertionError, StopIteration):
        return True
    raise AssertionError("corrupted proof or witness accepted")


def qualify(prime, rows, columns, anchors):
    menu, audit = Columns(rows, columns, anchors), Independent(rows, columns, anchors)
    masks = []
    for size in range(len(menu.removable) + 1):
        for mask in combinations(sorted(menu.removable), size):
            deadline = process_time() + 5
            kept = set(columns) - set(mask)
            words, forms, actions, _ = project(menu, kept, prime, deadline)
            original = matches_original(menu, audit, kept, prime, words, forms, deadline)
            physical = cards_oracle(rows, columns, kept, prime)
            count, trials = field_oracle(forms, prime)
            witness, proof, report = finish_exact(menu, words, forms, actions, prime, {}, 2)
            assert bool(witness) == bool(count) == bool(physical), (mask, physical, count, report)
            result = {"mask": mask, "physical_models": physical, "coordinate_models": count,
                      "coordinate_trials": trials, "status": report["status"],
                      "native_nodes": report["nodes"]}
            if witness is not None:
                selected = {"witness": witness, "deletions": mask}
                result["replay"] = audit.witness(selected)
                decks = list(witness["reset_decks"])
                a, b, *tail = decks[0]
                decks[0] = [b, a, *tail]
                corrupt = {**selected, "witness": {**witness, "reset_decks": decks}}
                result["bad_witness_rejected"] = bad(lambda: audit.witness(corrupt))
            else:
                result["no_single_forced_pair"] = all(
                    difference(forms[a], forms[b], prime) for a, b in combinations(forms, 2)
                    if a[0] == b[0])
                result["replayed_nodes"] = verify_cover(proof, original, prime, deadline)
                records = list(proof["cover"])
                records.pop()
                result["bad_cover_rejected"] = bad(lambda: verify_cover(
                    {**proof, "cover": records}, original, prime, deadline))
                if result["no_single_forced_pair"]:
                    assert result["replayed_nodes"] > 1
                    records = [list(row) for row in proof["cover"]]
                    records[1][0] = 0
                    result["bad_branch_rejected"] = bad(lambda: verify_cover(
                        {**proof, "cover": records}, original, prime, deadline))
                    _, _, capped = finish_exact(menu, words, forms, actions, prime, {}, 0)
                    assert capped["status"] == "UNKNOWN"
            masks.append(result)
    return masks


def main():
    start = process_time()
    report = {"integer_lifts": integer_lifts(), "cases": {}}
    for prime in (3, 5):
        row = tuple(glyph for label in range(1, prime) for glyph in (0, label))
        columns = {0: ((0, 2), (0, 4)), 1: ((0, 2), (0, 4)), 2: ((0, 2), (1, 2)),
                   3: ((0, 3), (1, 3))}
        report["cases"][f"paired_F{prime}"] = qualify(prime, (row, row), columns, {3})
    rectangle = (0, 1, 3, 0, 2, 3, 0, 3, 4)
    columns = {0: ((0, 2), (0, 6)), 1: ((0, 3), (0, 5)), 2: ((0, 8), (0, 9))}
    report["cases"]["rectangle_F5"] = qualify(5, (rectangle,), columns, {0, 1})
    assert sum(len(cases) for cases in report["cases"].values()) == 18
    report["cpu_seconds"] = process_time() - start
    store(RESULTS / "controls.json", report)
    print("qualified", report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
