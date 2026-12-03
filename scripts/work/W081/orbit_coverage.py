"""Measure crib breadth and certify exact root-orbit coverage."""

from collections import Counter, deque
from itertools import product as combinations
from time import perf_counter

from budget_profile import graph_shape, scores
from reader_returns import (
    GENERATED, RESULTS, chronological_image, deck_reads, digest, folded_graph, graph_endpoint,
    project_rune, sample_key, utc, windows, write,
)
from replay import accepts, prefix_congruence, product


SEEDS = range(20261203083101, 20261203083117)
HOLDS = {"3-8": range(3, 9), "9-12": range(9, 13), "13-16": range(13, 17)}
TINY_KEYS = (
    ((1, 2, 0), (1, 0, 2)),
    ((1, 2, 3, 0), (0, 2, 1, 3)),
    ((1, 0, 3, 2), (0, 1, 2, 3)),
    ((1, 2, 3, 4, 0), (0, 1, 2, 3, 4)),
)


def shortest(key, origin, permitted=None):
    """Shortest positive words from origin using the permitted directed edges."""
    reached = {origin: ()}
    queue = deque([origin])
    while queue:
        state = queue.popleft()
        for letter, action in enumerate(key):
            if permitted is not None and (state, letter) not in permitted:
                continue
            destination = action[state]
            if destination not in reached:
                reached[destination] = (*reached[state], letter)
                queue.append(destination)
    return reached


def orbit_edges(key):
    return {(state, label) for state in shortest(key, 0) for label in range(len(key))}


def edge_words(key):
    """A positive word witnessing each edge at the smallest possible length."""
    outbound = shortest(key, 0)
    inbound = {state: shortest(key, state)[0] for state in outbound}
    words = {}
    for state, label in sorted(orbit_edges(key)):
        end = key[label][state]
        words[(state, label)] = (*outbound[state], label, *inbound[end])
    return words


def ear_basis(key):
    """Add one positive training return per directed ear."""
    used = set()
    states = {0}
    universe = orbit_edges(key)
    basis = []
    while used != universe:
        start, first = min((state, label) for state, label in universe - used if state in states)
        after_first = key[first][start]
        tail = next((path for state, path in shortest(key, after_first).items() if state in states))
        ear = (first, *tail)
        end = chronological_image(ear, key, start)
        outbound = shortest(key, 0, used)[start]
        inbound = shortest(key, end, used)[0]
        basis.append((*outbound, *ear, *inbound))
        state = start
        for label in ear:
            assert (state, label) not in used
            used.add((state, label))
            state = key[label][state]
            states.add(state)
        assert state == end
    return basis


def graph_image(graph, key):
    """Transport the folded graph into the true action graph using root paths."""
    images = {0: 0}
    queue = deque([0])
    while queue:
        state = queue.popleft()
        for label in range(-len(key), len(key)):
            target = graph.get((state, label))
            if target is None:
                continue
            image = chronological_image((label,), key, images[state])
            if target in images:
                assert images[target] == image
            else:
                images[target] = image
                queue.append(target)
    edges = {(images[state], label) for state, label in graph if label >= 0}
    target_edges = orbit_edges(key)
    assert edges <= target_edges
    complete = (edges == target_edges and len(images) == len(set(images.values()))
                and sum(label >= 0 for _, label in graph) == len(edges))
    return {"vertices": len(images), "image_vertices": len(set(images.values())),
            "image_edges": len(edges), "orbit_edges": len(target_edges),
            "isomorphism": complete}


def calibration(key, banks):
    """Validate both complete positive presentations without supplying maps to the fold."""
    per_edge = edge_words(key)
    shortest_words = list(dict.fromkeys(per_edge.values()))
    diameter_bound = max(map(len, shortest_words))
    basis = ear_basis(key)
    orbit = len(shortest(key, 0))
    rank = (len(key) - 1) * orbit + 1
    assert len(basis) == len(set(basis)) == rank
    results = {}
    for name, words in (("ear", basis), ("shortest", shortest_words)):
        graph = folded_graph(words)
        independent = prefix_congruence(words)
        assert all(product(word, key)[0] == 0 for word in words)
        assert graph_image(graph, key)["isomorphism"]
        assert graph_image(independent, key)["isomorphism"]
        confirmations = Counter()
        for bank in banks.values():
            for word, actual in bank.items():
                if word in words:
                    continue
                assert (graph_endpoint(graph, word) == 0) == accepts(independent, word) == actual
                confirmations["withheld"] += 1
                confirmations["positive"] += actual
        results[name] = {"words": len(words), "characters": sum(map(len, words)),
                         "max_length": max(map(len, words)), "confirmations": dict(confirmations)}
    return {"orbit": orbit, "rank": rank, "critical_length": diameter_bound, "results": results}


def tiny_controls():
    rows = []
    for key in TINY_KEYS:
        bound = max(map(len, edge_words(key).values()))
        comparisons = {}
        for length in (bound - 1, bound):
            all_words = [word for n in range(1, length + 1)
                         for word in combinations(range(len(key)), repeat=n)]
            loops = [word for word in all_words if product(word, key)[0] == 0]
            graph = folded_graph(loops)
            replayed = prefix_congruence(loops)
            assert all((graph_endpoint(graph, word) == 0) == accepts(replayed, word)
                       for word in all_words)
            comparison = graph_image(graph, key)
            assert comparison["isomorphism"] == (length == bound)
            assert (comparison["image_edges"] == comparison["orbit_edges"]) == (length == bound)
            comparison.update({"tested_words": len(all_words), "true_loops": len(loops)})
            comparisons[length] = comparison
        rows.append({"rooted_size": len(shortest(key, 0)), "critical_length": bound,
                     "length_comparisons": comparisons, "calibration": calibration(key, {})})
    return rows


def block_key(size):
    inside = sample_key(20261203083900 + size, size)
    outside = sample_key(20261203084000 + size, 83 - size)
    root_cycle = tuple((*range(1, size), 0))
    key = [a + tuple(site + size for site in b) for a, b in zip((root_cycle, *inside[1:]), outside)]
    assert len(shortest(key, 0)) == size
    return key


def known_returns(source, emits, start, end, lengths):
    seen = {}
    scanned = 0
    for left, right, word in windows(source, start, end, lengths):
        scanned += 1
        if emits[left] == emits[right]:
            seen.setdefault(word, (left, right))
    return list(seen), scanned


def nonredundant(words, budget):
    chosen = []
    graph = {}
    for word in words:
        if graph_endpoint(graph, word) == 0:
            continue
        chosen.append(word)
        graph = folded_graph(chosen)
        if len(chosen) == budget:
            break
    return chosen


def holdout_bank(source, emits, start, lengths, excluded):
    bank = {}
    for left, right, word in windows(source, start, start + 1536, lengths):
        if word not in excluded:
            bank.setdefault(word, emits[left] == emits[right])
            if len(bank) == 512:
                break
    return bank


def grade(words, key, filtered, unfiltered):
    graph = folded_graph(words)
    second_graph = prefix_congruence(words)
    assert all(graph_endpoint(graph, word) == 0 for word in words)
    literal = set(words)
    rotated = [tuple((label + 1) % 4 for label in word) for word in words]
    control = folded_graph(rotated)
    second_control = prefix_congruence(rotated)
    assert graph_shape(graph) == graph_shape(control)
    modes = {}
    for width, bank in filtered.items():
        modes[width] = {}
        for name, this, replayed in (("true", graph, second_graph), ("rotated", control, second_control)):
            predicted = [graph_endpoint(this, word) == 0 for word in bank]
            assert predicted == [accepts(replayed, word) for word in bank]
            modes[width][name] = scores(predicted, list(bank.values()))
            if name == "true":
                assert modes[width][name]["false"] == 0
        local = unfiltered[width]
        modes[width]["unfiltered"] = {
            "literal": sum(word in literal for word in local),
            "new": sum(word not in literal and graph_endpoint(graph, word) == 0 for word in local),
            "truth": sum(local.values()),
        }
    return {"confirmed_returns": len(words), "shape": graph_shape(graph),
            "image": graph_image(graph, key), "widths": modes}


def run_packet(source, i, seed):
    start = 1024 * (i % 5)
    boundary = start + 4608
    key = sample_key(seed, degree=83)
    emits = deck_reads(source, key)
    narrow, scanned_short = known_returns(source, emits, start, boundary, range(3, 9))
    wide, scanned_wide = known_returns(source, emits, start, boundary, range(3, 13))
    assert set(narrow) <= set(wide) and max(scanned_short, scanned_wide) < 50_000
    assert all(product(word, key)[0] == 0 for word in wide)
    filtered = {width: holdout_bank(source, emits, boundary, lengths, set(wide))
                for width, lengths in HOLDS.items()}
    unfiltered = {width: holdout_bank(source, emits, boundary, lengths, set())
                  for width, lengths in HOLDS.items()}
    for bank in (*filtered.values(), *unfiltered.values()):
        assert len(bank) == 512
        assert list(bank.values()) == [product(word, key)[0] == 0 for word in bank]
    menus = {"short_first": narrow[:96], "short_novel": nonredundant(narrow, 96),
             "wide_first": wide[:96], "wide_novel": nonredundant(wide, 96), "wide_all": wide}
    models = {name: grade(words, key, filtered, unfiltered) for name, words in menus.items()}
    for name, arm in models.items():
        if name != "wide_all" and len(menus[name]) < 96:
            for width in HOLDS:
                for method in ("true", "rotated"):
                    arm["widths"][width][method]["qualifies"] = False
    oracle = calibration(key, unfiltered)
    receipt = {"seed": seed, "training_start": start, "training_scan_counts": [scanned_short, scanned_wide],
               "known_returns": [len(narrow), len(wide)], "arms": models, "key_supplied": oracle}
    return receipt, {"training": menus, "holdout": {
        "filtered": {width: [*bank.items()] for width, bank in filtered.items()},
        "unfiltered": {width: [*bank.items()] for width, bank in unfiltered.items()},
    }, "key": key}


def main():
    start = perf_counter()
    source = project_rune()
    controls = tiny_controls()
    nontransitive = [calibration(block_key(size), {}) for size in (1, 4, 11)]
    summaries = []
    details = []
    for i, seed in enumerate(SEEDS):
        summary, detail = run_packet(source, i, seed)
        summaries.append(summary)
        details.append(detail)
        print(seed, summary["known_returns"], summary["key_supplied"]["critical_length"], flush=True)
    scores_by_arm = {}
    for name in summaries[0]["arms"]:
        per_width = {}
        for width in HOLDS:
            mode_scores = {}
            for mode in ("true", "rotated", "unfiltered"):
                total = Counter()
                for row in summaries:
                    total.update(row["arms"][name]["widths"][width][mode])
                mode_scores[mode] = dict(total)
            per_width[width] = mode_scores
        scores_by_arm[name] = per_width
    qualified = scores_by_arm["wide_novel"]["9-12"]["true"]["qualifies"] >= 12 and (
        scores_by_arm["wide_novel"]["9-12"]["rotated"]["qualifies"] <= 2)
    bulky = GENERATED / "orbit_coverage_full.json"
    write(bulky, details)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "qualified": qualified,
               "key_supplied_nontransitive": nontransitive, "tiny_controls": controls,
               "summary": scores_by_arm, "packets": summaries, "detail_sha256": digest(bulky)}
    write(RESULTS / "orbit_coverage.json", receipt)


if __name__ == "__main__":
    main()
