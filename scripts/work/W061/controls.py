"""Exhaustive short-word and full-size planted controls for W061."""

import random
from itertools import combinations, product
from time import perf_counter, process_time

import screen


def partitions(labels):
    """Generate unordered partitions by choosing a block for the first label."""
    if not labels:
        yield ()
        return
    head, tail = labels[0], labels[1:]
    for size in range(len(tail) + 1):
        for cohort in combinations(tail, size):
            rest = tuple(label for label in tail if label not in cohort)
            for other in partitions(rest):
                yield ((head, *cohort), *other)


def options(labels, size):
    yield None
    for label in labels:
        for gap in range(size + 1):
            yield (label, gap)


def literal_options(word, pools, labels):
    """Insert physically, project directly, and inspect adjacent labels."""
    pairs = [
        set(pair) for pool in pools for pair in combinations(pool, 2)
        if set(pair) <= set(word)
    ]
    initial = [[label for label in word if label in pair] for pair in pairs]
    obligation = [not screen.strict.no_doubles(row) for row in initial]
    broad, exact = set(), set()
    for option in options(labels, len(word)):
        restored = word
        if option is not None:
            label, gap = option
            restored = word[:gap] + (label,) + word[gap:]
        statuses = [
            screen.strict.no_doubles([label for label in restored if label in pair])
            for pair in pairs
        ]
        if all(ok for ok, needed in zip(statuses, obligation) if needed):
            broad.add(option)
        if all(statuses):
            exact.add(option)
    return broad, exact


def decoded(table, mask):
    return {tuple(option) if option is not None else None for option in table.candidates(mask)}


def hand_controls():
    cases = (
        ("different labels", (0, 2, 0, 2, 1, 3), ((0, 1), (2, 3)), (0, 0)),
        ("disjoint gaps", (0, 2, 0, 1, 2, 0, 2), ((0, 1, 2),), (0, 0)),
        ("clean pair", (1, 0, 2, 0, 1, 2), ((0, 1, 2),), (2, 0)),
        ("joint repair", (0, 2, 0, 1, 2), ((0, 1, 2),), (2, 1)),
        ("absent partner", (0, 2, 0), ((0, 1), (2,)), (13, 13)),
    )
    rows = []
    for name, word, pools, expected in cases:
        labels = tuple(sorted(label for pool in pools for label in pool))
        pairs = screen.partition_pairs(pools)
        table = screen.BodyRules(word, labels, 0)
        broad, exact = literal_options(word, pools, labels)
        assert tuple(map(len, (broad, exact))) == expected
        assert broad == decoded(table, table.intersect(pairs))
        assert exact == decoded(table, table.intersect(pairs, literal=True))
        rows.append({
            "case": name, "word": word, "pools": pools,
            "options": expected, "audit": screen.coloring_audit([table], pools)[0],
        })

    labels = (0, 1, 2, 3)
    split = [screen.BodyRules(word, labels, 0) for word in ((0, 0, 1), (2, 2, 3))]
    assert screen.make_witness(split, [[0, 1], [2, 3]], literal=True)
    rows.append({"case": "different bodies have independent omissions", "status": "pass"})
    return rows


def exhaustive():
    labels = (0, 1, 2)
    all_pools = tuple(partitions(labels))
    words = [word for length in range(6) for word in product(labels, repeat=length)]
    tables = {word: screen.BodyRules(word, labels, 0) for word in words}
    expected = {}
    checked_options = 0
    for word, table in tables.items():
        expected[word] = []
        for pools in all_pools:
            broad, exact = literal_options(word, pools, labels)
            pairs = screen.partition_pairs(pools)
            assert broad == decoded(table, table.intersect(pairs))
            assert exact == decoded(table, table.intersect(pairs, literal=True))
            expected[word].append((bool(broad), bool(exact)))
            checked_options += 1 + len(labels) * (len(word) + 1)

    packets = [(word,) for word in words] + list(product(words[:40], repeat=2))
    deadline = process_time() + 120
    tested = {}
    for packet in packets:
        packet_tables = [tables[word] for word in packet]
        graph = screen.strict_graph(packet_tables, labels)
        order = screen.strict.degree_order(graph)
        clique = screen.strict.greedy_clique(graph, order)
        for limit in range(1, len(labels) + 1):
            for literal in (False, True):
                oracle = any(
                    len(pools) <= limit and all(expected[word][index][literal] for word in packet)
                    for index, pools in enumerate(all_pools)
                )
                found = screen.feasible(packet_tables, order, limit, clique, deadline, literal)
                assert found["status"] != "capped"
                assert (found["status"] == "witness") == oracle
                if oracle:
                    witness = found["witness"]
                    flat = [label for pool in witness["pools"] for label in pool]
                    assert sorted(flat) == list(labels) and len(witness["pools"]) <= limit
                    for word, insertion in zip(packet, witness["insertions"]):
                        option = None if insertion is None else tuple(insertion)
                        assert option in literal_options(word, witness["pools"], labels)[literal]
                status = found["status"]
                tested[status] = tested.get(status, 0) + 1
    assert {"root_infeasible", "exhausted", "witness"} <= tested.keys()
    assert screen.feasible([], labels, 3, [], process_time() - 1)["status"] == "capped"
    return {
        "words": len(words), "partitions": len(all_pools), "packets": len(packets),
        "literal_insertions_enumerated": checked_options, "search_statuses": tested,
        "zero_budget": "capped",
    }


def plant_controls():
    rows = []
    for index in range(1, 4):
        plant_seed, omission_seed, shuffle_seed = (61_000 + index, 61_100 + index, 61_200 + index)
        bodies, pools, omissions = screen.relaxed.omission_plant(plant_seed, omission_seed)
        tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
        pairs = screen.partition_pairs(pools)
        successors = {
            label: pool[(position + 1) % len(pool)]
            for pool in pools for position, label in enumerate(pool)
        }
        reconstructed_cells = 0
        for body, table, omission in zip(bodies, tables, omissions):
            label, gap = omission["label"], omission["offset"]
            bit = table.encode(label, gap)
            assert table.intersect(pairs, literal=True) & bit
            restored = body[screen.CUTOFF:gap] + [label] + body[gap:]
            reconstructed_cells += len(restored)
            for pool in pools:
                reads = [glyph for glyph in restored if glyph in pool]
                assert all(successors[a] == b for a, b in zip(reads, reads[1:]))
        assert screen.make_witness(tables, pools, literal=True) is not None
        # A global glyph renaming must preserve the supplied-partition result.
        permutation = list(screen.LABELS)
        random.Random(61_300 + index).shuffle(permutation)
        renamed_pools = [[permutation[label] for label in pool] for pool in pools]
        renamed = [[permutation[label] for label in body] for body in bodies]
        renamed_tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in renamed]
        assert screen.make_witness(renamed_tables, renamed_pools, literal=True) is not None

        shuffled, attempts = screen.strict.no_double_shuffle(bodies, shuffle_seed)
        assert all(
            original[:screen.CUTOFF] == decoy[:screen.CUTOFF]
            and sorted(original[screen.CUTOFF:]) == sorted(decoy[screen.CUTOFF:])
            and screen.strict.no_doubles(decoy)
            for original, decoy in zip(bodies, shuffled)
        )
        decoy_tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in shuffled]
        decoy_audit = screen.coloring_audit(decoy_tables, pools)
        graph = screen.strict_graph(decoy_tables, screen.LABELS)
        clique = screen.strict.greedy_clique(graph, screen.strict.degree_order(graph))
        rows.append({
            "seeds": [plant_seed, omission_seed, shuffle_seed, 61_300 + index],
            "planted_omissions": omissions, "reconstructed_cells": reconstructed_cells,
            "literal_plant_witness": True, "renamed_plant_witness": True,
            "decoy_shuffle_attempts": attempts,
            "decoy_invalid_implication_bodies": sum(not row["implication_options"] for row in decoy_audit),
            "decoy_invalid_literal_bodies": sum(not row["literal_options"] for row in decoy_audit),
            "decoy_clique": len(clique), "decoy_pool_lower_bound": max(0, len(clique) - len(bodies)),
        })
    return rows


if __name__ == "__main__":
    start = perf_counter()
    hands = hand_controls()
    tiny = exhaustive()
    plants = plant_controls()
    screen.write_receipt("controls.json", {
        "hand_controls": hands, "exhaustive": tiny, "plants_and_shuffles": plants,
        "wall_seconds": perf_counter() - start,
    })
    print(f"Passed {len(hands)} hand controls, {tiny['packets']} tiny packets, and {len(plants)} plants")
