"""Verify exact minimum deletions in the bounded suspect-clock regime."""

from collections import Counter
from hashlib import sha256
from itertools import combinations_with_replacement, permutations, product
import json
from pathlib import Path
from time import perf_counter

from inventory import allowed, complete, shape_by_powers, tape_to_map
from observer import emit_trace
from screen import (
    BOOKS, ORDER, OUT, VERTICES, WINDOW, compose, decompose, edge_permutation,
    packet, read_runes, save, transposition,
)


MAX_DELETIONS = 3
BUDGET_SECONDS = 60


def required_deletion(arrows, shape):
    """Return a set of observed arrows that no completion can retain together."""
    length, fixed, moved = shape
    outgoing, incoming = {}, {}
    for a, b in sorted(arrows):
        if a in outgoing:
            return [(a, outgoing[a]), (a, b)]
        if b in incoming:
            return [(incoming[b], b), (a, b)]
        outgoing[a] = b
        incoming[b] = a
    paths, cycles = decompose(outgoing)
    if length == 1:
        return next(([(a, b)] for a, b in arrows if a != b), None)
    moved_components = []
    loops = []
    for path in paths:
        edges = list(zip(path, path[1:]))
        if len(path) > length:
            return edges[:length]
        moved_components.append(edges[0])
    for cycle in cycles:
        if len(cycle) == 1:
            loops.append((cycle[0], cycle[0]))
            continue
        closed = list(zip(cycle, cycle[1:] + cycle[:1]))
        if len(cycle) != length:
            return closed[:length]
        moved_components.append(closed[0])
    if len(loops) > fixed:
        return loops[:fixed + 1]
    if len(moved_components) > moved:
        # Two disjoint nontrivial components require at least four distinct labels.
        return moved_components[:moved + 1]
    return None


def search(position_counts, name, shape, size, remaining):
    witness = required_deletion(position_counts, shape)
    if witness is None:
        letters = {a: b for a, b in position_counts}
        admitted, _ = complete(letters, size, {name: shape})
        return admitted[name]
    for arrow in sorted(witness, key=lambda a: (position_counts[a], a)):
        cost = position_counts[arrow]
        if cost <= remaining:
            smaller = position_counts.copy()
            del smaller[arrow]
            accepted = search(smaller, name, shape, size, remaining - cost)
            if accepted is not None:
                return accepted
    return None


def minimum(rows, size, inventory):
    material = Counter(rows)
    for budget in range(MAX_DELETIONS + 1):
        for name, shape in inventory.items():
            images = search(material, name, shape, size, budget)
            if images is None:
                continue
            assert sorted(images) == list(range(size)) and shape_by_powers(images, inventory) == [name]
            deleted = [clock for clock, (a, b) in enumerate(rows) if images[a] != b]
            assert len(deleted) == budget
            return budget, {"inventory": name, "image": images, "dropped_clocks": deleted}
    return MAX_DELETIONS + 1, None


def check_deadline(deadline):
    if perf_counter() >= deadline:
        raise TimeoutError("bounded deletion checks")


def exhaustive_tiny(deadline):
    size = 4
    inventories = {"identity": (1, 4, 0), "two": (2, 2, 1), "three": (3, 1, 1)}
    full_maps = [p for p in permutations(range(size)) if shape_by_powers(p, inventories)]
    arrows = list(product(range(size), repeat=2))
    cases = 0
    for length in range(6):
        for rows in combinations_with_replacement(arrows, length):
            check_deadline(deadline)
            expected = min(sum(p[a] != b for a, b in rows) for p in full_maps)
            got, _ = minimum(rows, size, inventories)
            assert got == min(MAX_DELETIONS + 1, expected)
            cases += 1
    return cases


def guarded_rows(row, sources):
    language, rune, quarter = row["language"], row["rune"], row["quarter"]
    verse = sources[language][rune]
    first, last = (i * len(verse) // 4 for i in (quarter, quarter + 1))
    case = packet(language, rune, verse[first:last], row["width"], f"inventory/{quarter}")
    assert case["offset"] + first == row["offset"]
    assert case["left_outputs"][WINDOW:] == row["disclosed_left"]
    alphabet = BOOKS[language][1]
    key = case["key"]
    readers = [key["readers"][char] for char in alphabet]
    spare = min(set(range(ORDER)) - set(readers))
    shared = tape_to_map(key["shared_swap_tape"])
    actions = [compose(shared, edge_permutation(
        VERTICES, transposition(VERTICES, key["vertex_swaps"][letter]), 5
    )) for letter in alphabet]
    for mode, context in (("fixed_guard", 0), ("context_guard", 3)):
        left, right = [
            emit_trace([alphabet.index(char) for char in branch], tuple(key["deck"]), readers, spare,
                       context, True, actions)[0][WINDOW:]
            for branch in (case["left"], case["arms"]["single"]["source"])
        ]
        yield mode, list(zip(left, right))


def source_controls(cases, observed, deadline):
    inventory = allowed(VERTICES, 5)
    sources = {lang: read_runes(lang)[0] for lang in BOOKS}
    histograms = {}
    samples = {}
    for case, observer_case in zip(cases, observed):
        check_deadline(deadline)
        arms = {
            name: list(zip(case["disclosed_left"], values["observed_targets"]))
            for name, values in case["answers"].items()
        }
        arms.update(dict(guarded_rows(case, sources)))
        for name, arrows in arms.items():
            cost, proof = minimum(arrows, ORDER, inventory)
            if name.endswith("_guard"):
                wrong = observer_case[name]["full"]["wrong_clocks"]
                oracle = case["answers"]["single"]["oracle_map"]
                assert wrong == sum(oracle[a] != b for a, b in arrows)
                if wrong <= MAX_DELETIONS:
                    assert cost <= wrong
            else:
                assert bool(cost) == (not case["answers"][name]["fixed"]["admissible"])
            histograms.setdefault(name, Counter())[cost] += 1
            if 0 < cost <= MAX_DELETIONS and name not in samples:
                samples[name] = {
                    "case": [case["language"], case["rune"], case["quarter"]],
                    "cost": cost, "proof": proof,
                }
    return histograms, samples


def main():
    started = perf_counter()
    deadline = started + BUDGET_SECONDS
    inventory = allowed(VERTICES, 5)
    original = (OUT / "inventory.json").read_bytes()
    observed = (OUT / "observer.json").read_bytes()
    observer_cases = json.loads(observed)
    result = {
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "inventory_sha256": sha256(original).hexdigest(),
        "observer_sha256": sha256(observed).hexdigest(),
    }
    try:
        result["tiny_multisets"] = exhaustive_tiny(deadline)
        result["minima"], result["sample_completions"] = source_controls(
            json.loads(original)["fresh_cases"], observer_cases["cases"], deadline
        )
        toy = observer_cases["toy"]
        if toy["status"] == "WITNESS":
            result["guard_witness"] = {}
            for length in (25, 34):
                left, right = (branch[1:length + 1] for branch in toy["lifted_outputs"])
                cost, proof = minimum(list(zip(left, right)), ORDER, inventory)
                assert 0 < cost <= toy["grades"][str(length)]["wrong_clocks"]
                result["guard_witness"][length] = {"cost": cost, "proof": proof}
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["status"] = "UNKNOWN"
        result["reason"] = str(error)
    result["seconds_before_write"] = perf_counter() - started
    save("robust.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "sample_completions"}, indent=2))


if __name__ == "__main__":
    main()
