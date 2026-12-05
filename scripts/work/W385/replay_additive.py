"""Replay the additive screen using modular elimination and explicit repair sets."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from time import perf_counter

import additive
import alternatives as alt
import replay
import replay_alternatives
import screen


def disjoint_rotations(groups, modulus):
    options = []
    for ranks in groups:
        masks = {sum(1 << ((rank + delta) % modulus) for rank in ranks) for delta in range(modulus)}
        options.append(sorted(masks))

    def search(remaining, occupied):
        if not remaining:
            return True
        active = [[mask for mask in masks if not mask & occupied] for masks in remaining]
        chosen = min(range(len(active)), key=lambda i: len(active[i]))
        rest = active[:chosen] + active[chosen + 1:]
        return any(search(rest, mask | occupied) for mask in active[chosen])

    return search(options[1:], options[0][0]) if options else True


def gaussian(edges, letters, modulus):
    order = {a: index for index, a in enumerate(letters)}
    pivots = {}
    for _, a, b, delta in edges:
        if a == b:
            if delta:
                return False
            continue
        first, second = sorted((order[a], order[b]))
        rhs = delta if first == order[a] else -delta
        rhs %= modulus
        # A normalized modular row is x_first - x_second = rhs.
        # Eliminating a pivot subtracts two rows with the same leading term.
        while first in pivots:
            other, shift = pivots[first]
            rhs = (rhs - shift) % modulus
            if other == second:
                if rhs:
                    return False
                break
            first, second = other, second
            if first > second:
                first, second = second, first
                rhs = -rhs % modulus
        else:
            pivots[first] = second, rhs

    values = {}
    groups = defaultdict(list)
    for i in reversed(range(len(letters))):
        if i not in pivots:
            values[i] = i, 0
        else:
            j, rhs = pivots[i]
            root, base = values[j]
            values[i] = root, (base + rhs) % modulus
        root, rank = values[i]
        groups[root].append(rank)
    if any(len(set(group)) != len(group) for group in groups.values()):
        return False
    return disjoint_rotations(sorted(groups.values(), key=len, reverse=True), modulus)


def compare_row(site, bodies, texts, saved):
    left, right = replay_alternatives.absolute_cells(texts, site, bodies)
    letters = sorted(set("".join(texts)))
    cells = [(t, left[t][0], right[t][0], (left[t][1] - right[t][1]) % 83) for t in sorted(left.keys() & right.keys())]
    mandatory = {t for t, a, b, rank in cells if (a == b) != (rank == 0)}
    assert len(mandatory) == saved[0]
    _, failure, witness, wanted, edits = saved
    if failure:
        assert witness and not gaussian([row for row in cells if row[0] in witness], letters, 83)
    else:
        assert not witness and gaussian(cells, letters, 83)
    if wanted is not None:
        assert len(edits) == wanted and mandatory <= set(edits)
        assert gaussian([row for row in cells if row[0] not in edits], letters, 83)

    optional = [t for t, *_ in cells if t not in mandatory]
    found = None
    considered = 0
    for total in range(len(mandatory), 3):
        for extra in combinations(optional, total - len(mandatory)):
            considered += 1
            omit = mandatory | set(extra)
            if gaussian([row for row in cells if row[0] not in omit], letters, 83):
                found = total
                break
        if found is not None:
            break
    assert found == wanted
    return considered


def finite_checks():
    count = 0
    coverage = Counter()
    for letters, modulus in (("ABC", 3), ("ABCD", 5)):
        known = [dict(zip(letters, assignment)) for assignment in permutations(range(modulus), len(letters))]
        pairs = [(a, b) for a, b in combinations(letters, 2)]
        for constraints in combinations(pairs, 3):
            for residues in product(range(modulus), repeat=3):
                edges = [(i, a, b, d) for i, ((a, b), d) in enumerate(zip(constraints, residues))]
                expected = any(all((key[a] - key[b]) % modulus == d for _, a, b, d in edges) for key in known)
                failure, witness = additive.contradiction(edges, letters, modulus)
                assert (failure is None) == expected == gaussian(edges, letters, modulus)
                if failure:
                    assert not gaussian([edge for edge in edges if edge[0] in witness], letters, modulus)
                for position in range(len(edges)):
                    reduced = [edge for edge in edges if edge[0] != position]
                    feasible = any(all((key[a] - key[b]) % modulus == d for _, a, b, d in reduced) for key in known)
                    assert gaussian(reduced, letters, modulus) == feasible
                coverage[failure or "feasible"] += 1
                count += 4
    letters, modulus = "ABCDE", 5
    edges = [(0, "A", "B", 1), (1, "C", "D", 2), (2, "D", "E", 2)]
    failure, witness = additive.contradiction(edges, letters, modulus)
    assert failure == "component_packing" and witness == (0, 1, 2)
    assert not gaussian(edges, letters, modulus)
    assert not any(all((key[a] - key[b]) % modulus == d for _, a, b, d in edges)
                   for key in map(lambda ranks: dict(zip(letters, ranks)), permutations(range(modulus))))
    return count + 1, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    saved = replay.load(f"additive_{stage}.json")
    _, texts, _ = replay.sources()
    truth = replay.physical_csv()
    placements = 0
    subset_count = 0
    details = {}
    if stage == "controls":
        forks = replay_alternatives.pair_forks(truth)
        for ticket in saved["tickets"]:
            site = tuple(tuple(leg) for leg in ticket["site"])
            planted, names, shifts = additive.carrier(site, ticket["seeds"][0])
            inverse = {rank: letter for letter, rank in names.items()}
            for text, (panel, left) in zip(texts, site):
                observed = planted[panel][left:left + len(text)]
                assert "".join(inverse[(g - shifts[t]) % 83] for t, g in enumerate(observed, left)) == text
            for trial in ticket["trials"]:
                revised = additive.alter(planted, site, trial["edits"], ticket["seeds"][1])
                replay_alternatives.audit_corpus_packet(revised, forks)
                subset_count += compare_row(site, revised, texts, trial["grade"])
                placements += 1
        tiny, coverage = finite_checks()
        details.update(reduced_exhaustive_cases=tiny, reduced_coverage=coverage)
    else:
        for (site, _, _), claim in zip(alt.all_sites(), saved["rows"]):
            subset_count += compare_row(site, truth, texts, claim)
            placements += 1
        assert placements == len(saved["rows"]) == 6396
    details.update(placements=placements, repair_subsets_checked=subset_count, seconds=perf_counter() - start)
    screen.write(f"replay_additive_{stage}.json", details)
    print(stage, details["seconds"])


if __name__ == "__main__":
    main()
