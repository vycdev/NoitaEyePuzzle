"""Independent bounded offsets, exhaustive partitions, and fresh reset-phase plants."""

from collections import Counter
from itertools import combinations
import random
import time

from model import CAP, K, LENGTHS, N, Packet, clique_witnesses, phase, solve
from replay import bounded_valid, signature, verify_cut, verify_witness

# Reuse W213's restricted-growth partition generator, which does not read the corpus.
from qualify import set_partitions


def tiny(deadline):
    rng = random.Random(2371000)
    cases = []
    for n in range(1, 9):
        for index in range(4):
            bodies = tuple(tuple(rng.choices(range(n), k=n + 2 * index)) for _ in range(2 + index % 2))
            cases.append((n, 2 + index, bodies))
    for lead in (1, 2):
        motif = tuple(label for label in range(3) for _ in range(2 * lead))
        cases.append((3, 5, (motif, motif[::-1])))

    comparisons = Counter()
    for n, cap, bodies in cases:
        packet = Packet(bodies, n, deadline)
        legal = {}
        for size in range(1, min(n, cap) + 1):
            for block in combinations(range(n), size):
                legal[block] = 3
                for lead in (2, 1):
                    expected = all(bounded_valid(body, block, lead) for body in bodies)
                    cut, offsets = packet.assess(block, lead)
                    assert (cut is None) == expected, (bodies, block, lead)
                    if expected:
                        for body, vector in zip(bodies, offsets, strict=True):
                            assert phase.literal_offset((body,), block, vector, lead)
                        legal[block] = lead
                    else:
                        verify_cut(bodies, lead, cut)
                    comparisons["bounded_offsets"] += 1
        exact_strict = packet.strict_catalog(cap, deadline)
        assert set(exact_strict) == {block for block, lead in legal.items() if lead == 1}
        best = [n + 1] * (n + 1)
        for partition in set_partitions(n):
            comparisons["partitions"] += 1
            costs = [legal.get(block, 3) for block in partition]
            if max(costs) <= 2:
                k = len(partition)
                best[k] = min(best[k], costs.count(2))
        for k in range(1, n + 1):
            for e in range(min(k, 4) + 1):
                row = solve(packet, exact_strict, k, e, cap, min(deadline, time.process_time() + 2))
                expected = best[k] <= e
                assert (row["grade"] == "SAT") == expected and row["rounds"], (n, k, e, row)
                if expected:
                    verify_witness(bodies, row["witness"], n, k, e, cap)
                else:
                    assert row["rounds"][-1]["status"] == "INFEASIBLE", row
                comparisons["cover_decisions"] += 1

    for lead, (_, _, bodies) in enumerate(cases[-2:], start=1):
        packet = Packet(bodies, 3, deadline)
        assert all(packet.assess(pair, lead)[0] is None for pair in combinations(range(3), 2))
        assert len(packet.assess((0, 1, 2), lead)[0][1]) == 3
    return {"packets": len(cases), "cycle_traps": 2, **comparisons}


def plant(index):
    rng = random.Random(2372000 + index)
    sizes = [2] * 6 + ([3] * 15 + [4] * 4 + [5] * 2 if index % 2 else [3] * 13 + [4] * 8)
    labels = rng.sample(range(N), N)
    groups = []
    for size in sizes:
        groups.append(tuple(sorted(labels[:size])))
        del labels[:size]
    spacer, *groups = groups
    rng.shuffle(groups)
    ceiling = 3 + index % 2
    relaxed = set(rng.sample([group for group in groups if len(group) >= 3], ceiling))
    offsets = {group: [] for group in [spacer, *groups]}
    bodies = []

    for panel, length in enumerate(LENGTHS):
        row = []
        spacer_index = rng.randrange(2)
        offsets[spacer].append([int(i < spacer_index) for i in range(2)])
        streams = {}

        def emit_spacer():
            nonlocal spacer_index
            row.append(spacer[spacer_index % 2])
            spacer_index += 1

        def emit(group):
            label = next(streams[group])
            if row and row[-1] == label:
                emit_spacer()
            row.append(label)

        for group in groups:
            order = rng.sample(group, len(group))
            skip = rng.randrange(1, len(group))
            offsets[group].append([int(a in order[:skip]) for a in group])
            items = order[skip:]
            if group in relaxed:
                items += [a for a in order for _ in range(2)]
                items += [a for a in reversed(order) for _ in range(2)]
            else:
                for _ in range(3):
                    items += rng.sample(group, len(group))

            def tail(group, first):
                yield from first
                while True:
                    yield from rng.sample(group, len(group))

            streams[group] = tail(group, items)

        focus = [group for i, group in enumerate(groups) if i % 5 == panel % 5]
        for group in focus:
            size = len(group)
            if group in relaxed:
                draws = sum(1 - value for value in offsets[group][-1]) + 4 * size
            else:
                draws = 3 * size
            for _ in range(draws):
                emit(group)
        assert len(row) <= length, (index, panel, len(row), length)
        while len(row) < length:
            emit(rng.choice(groups))
        bodies.append(tuple(row[:length]))

    assert set().union(*map(set, bodies)) == set(range(N))
    assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
    witness = [(group, 1 + int(group in relaxed), offsets[group]) for group in offsets]
    return tuple(bodies), witness, ceiling


def plants(deadline):
    records = []
    for index in range(12):
        bodies, witness, ceiling = plant(index)
        supplied = verify_witness(bodies, witness, N, K, ceiling, CAP)
        packet = Packet(bodies, N, deadline)
        assert packet.matrices == phase.independent_directional(bodies, N)
        assert all(any(value for value in vector)
                   for block, _, offsets in witness if len(block) > 2 for vector in offsets)
        verified = packet.witness([block for block, _, _ in witness], K, ceiling, CAP)
        assert supplied == verify_witness(bodies, verified, N, K, ceiling, CAP)
        independent_required = sum(not phase.brute_offset(bodies, block, lead)
                                   for block, lead, _ in witness)
        assert independent_required > 0
        # The supplied vectors are checked before any unsupplied solver invocation.
        case_deadline = min(deadline, time.process_time() + 15)
        catalog = packet.strict_catalog(CAP, case_deadline)
        row = solve(packet, catalog, K, ceiling, CAP, case_deadline, clique_witnesses(packet, case_deadline))
        if row["grade"] == "SAT":
            row["replay"] = verify_witness(bodies, row["witness"], N, K, ceiling, CAP)
        assert not row["rounds"] or row["rounds"][-1]["status"] != "INFEASIBLE", row
        records.append({"seed": 2372000 + index, "ceiling": ceiling, "signature": signature(bodies),
                        "supplied_replay": supplied, "classes_requiring_independent_starts": independent_required,
                        "solver": row})
        print("plant", index, ceiling, row["grade"], row["cpu_seconds"], flush=True)
    return records
