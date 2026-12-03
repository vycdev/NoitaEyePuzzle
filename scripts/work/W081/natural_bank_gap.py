"""Upper/lower completion bounds and 83-slot countermodels for natural cribs."""

from collections import Counter, deque
from itertools import combinations
from math import factorial, prod
from time import perf_counter

from fixed_degree_audit import replay_fact
from orbit_coverage import edge_words, graph_image
from reader_returns import (
    GENERATED, RESULTS, chronological_image, digest, folded_graph, graph_endpoint, read, utc, write,
)
from replay import accepts, prefix_congruence, product


def supported_entries(words, key):
    entries = [set() for _ in key]
    touched = {0}
    for word in words:
        site = 0
        for label in word:
            entries[label].add(site)
            site = key[label][site]
            touched.add(site)
        assert site == 0
    return entries, touched


def change_two(key, operation):
    label, left, right = operation
    table = [list(action) for action in key]
    table[label][left], table[label][right] = table[label][right], table[label][left]
    return table


def shortest_difference(first, second):
    queue = deque([(0, 0)])
    paths = {(0, 0): ()}
    while queue:
        left, right = queue.popleft()
        path = paths[left, right]
        if (left == 0) != (right == 0):
            return path
        for label in range(len(first)):
            state = first[label][left], second[label][right]
            if state not in paths:
                paths[state] = (*path, label)
                queue.append(state)
    return None


def reverse_distance(first, second):
    """Independently find the distance from the root pair to any disagreement."""
    left_inverse = [tuple(row.index(i) for i in range(len(row))) for row in first]
    right_inverse = [tuple(row.index(i) for i in range(len(row))) for row in second]
    frontier = {(0, i) for i in range(1, len(second[0]))}
    frontier.update({(i, 0) for i in range(1, len(first[0]))})
    reached = set(frontier)
    distance = 0
    while frontier:
        if (0, 0) in frontier:
            return distance
        previous = {(left_inverse[label][left], right_inverse[label][right])
                    for left, right in frontier for label in range(len(first))}
        frontier = previous - reached
        reached.update(frontier)
        distance += 1
    return None


def supplemental(words, key, basis):
    known = list(words)
    graph = folded_graph(known)
    added = []
    for word in basis:
        if graph_endpoint(graph, word) != 0:
            added.append(word)
            known.append(word)
            graph = folded_graph(known)
    assert graph_image(graph, key)["isomorphism"]
    assert graph_image(prefix_congruence(known), key)["isomorphism"]
    assert all(graph_endpoint(graph, word) == 0 for word in words)
    return {"count": len(added), "characters": sum(map(len, added)), "words": added}


def natural_ambiguity(words, key, holdout):
    entries, touched = supported_entries(words, key)
    unused = [sorted(set(range(len(key[0]))) - slots) for slots in entries]
    operators = [(label, i, j) for label, row in enumerate(unused) for i, j in combinations(row, 2)]
    initial = folded_graph(words)
    assert graph_image(initial, key)["image_edges"] == sum(map(len, entries))

    banks = {f"{arm}/{width}": [tuple(word) for word, true in rows if true]
             for arm, variants in holdout.items() for width, rows in variants.items()}
    distinct_queries = set(word for bank in banks.values() for word in bank)
    assert all(product(word, key)[0] == 0 for word in distinct_queries)
    open_questions = {word for word in distinct_queries if graph_endpoint(initial, word) != 0}
    witnesses = {}
    distinction = None
    for operator in operators:
        candidate = change_two(key, operator)
        if distinction is None:
            word = shortest_difference(key, candidate)
            expected = reverse_distance(key, candidate)
            assert expected == (None if word is None else len(word))
            if word is not None:
                assert replay_fact(word, key) != replay_fact(word, candidate)
                assert (product(word, key)[0] == 0) != (product(word, candidate)[0] == 0)
                assert all(replay_fact(w, candidate) for w in words)
                distinction = {"swap": operator, "word": word, "length": len(word)}
        refuted = [word for word in open_questions if chronological_image(word, candidate) != 0]
        if refuted:
            assert all(product(word, candidate)[0] == 0 and replay_fact(word, candidate) for word in words)
            assert all(product(word, candidate)[0] != 0 and not replay_fact(word, candidate)
                       for word in refuted)
            for word in refuted:
                witnesses[word] = operator
            open_questions.difference_update(refuted)

    bank_records = {}
    for bank, queries in banks.items():
        already_forced = sum(graph_endpoint(initial, word) == 0 for word in queries)
        countermodel = sum(word in witnesses for word in queries)
        bank_records[bank] = {"planted_returns": len(queries), "plain_fold": already_forced,
                              "proved_unforced": countermodel,
                              "undetermined": len(queries) - already_forced - countermodel}
    return {"unused_by_label": [len(row) for row in unused], "touched": len(touched),
            "legal_keys_lower_bound": prod(factorial(len(row)) for row in unused),
            "single_swaps": len(operators), "shortest_first_swap_difference": distinction,
            "holdout": bank_records, "witnesses": [[word, swap] for word, swap in sorted(witnesses.items())]}


def main():
    start = perf_counter()
    source = GENERATED / "orbit_coverage_full.json"
    packets = read(source)
    rows = []
    for packet in packets:
        key = packet["key"]
        words = [tuple(w) for w in packet["training"]["wide_all"]]
        primary = folded_graph(words)
        image = graph_image(primary, key)
        assert not image["isomorphism"]
        rank = sum(label >= 0 for _, label in primary) - image["vertices"] + 1
        witness_by_edge = edge_words(key)
        basis = list(dict.fromkeys(witness_by_edge.values()))
        needed = max(0, len(basis) - rank)
        methods = {"edge_order": supplemental(words, key, basis),
                   "length_order": supplemental(words, key, sorted(basis, key=lambda w: (len(w), w)))}
        assert all(result["count"] >= needed for result in methods.values())
        ambiguity = natural_ambiguity(words, key, packet["holdout"])
        rows.append({"trained": len(words), "rank": rank, "target_rank": len(basis),
                     "lower_bound": needed, "methods": methods, "ambiguity": ambiguity})
        print(len(rows), needed, [method["count"] for method in methods.values()],
              ambiguity["touched"], ambiguity["shortest_first_swap_difference"], flush=True)
    by_width = {}
    for bank in rows[0]["ambiguity"]["holdout"]:
        counts = Counter()
        for row in rows:
            counts.update(row["ambiguity"]["holdout"][bank])
        by_width[bank] = dict(counts)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "parent_sha256": digest(source),
               "summary": by_width, "packets": rows}
    write(RESULTS / "natural_bank_gap.json", receipt)


if __name__ == "__main__":
    main()
