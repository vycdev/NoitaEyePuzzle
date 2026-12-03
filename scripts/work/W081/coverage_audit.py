"""Audit extremal positive crib presentations and unrestricted word coverage."""

from collections import Counter, defaultdict, deque
from itertools import permutations, product as grid
from time import perf_counter

from orbit_coverage import edge_words, graph_image
from reader_returns import GENERATED, RESULTS, folded_graph, graph_endpoint, read, utc, write
from replay import accepts, prefix_congruence, product


AUDIT_MENUS = ((2, 2), (3, 2), (4, 2), (5, 2), (4, 3), (3, 4))
LENGTHS = (*range(3, 21), 24, 32, 48, 64)


def independent_trees(key):
    """Use forward and reverse searches to get the rooted shortest-route trees."""
    degree = len(key[0])
    rows = tuple(zip(*key))
    incoming = [[] for _ in range(degree)]
    for site, exits in enumerate(rows):
        for label, destination in enumerate(exits):
            incoming[destination].append(site)

    to_root = {0: 0}
    queue = deque([0])
    while queue:
        site = queue.popleft()
        for predecessor in incoming[site]:
            if predecessor not in to_root:
                to_root[predecessor] = to_root[site] + 1
                queue.append(predecessor)

    outward = {0: ()}
    enter = {}
    queue = deque([0])
    while queue:
        site = queue.popleft()
        for label, destination in enumerate(rows[site]):
            if destination not in outward:
                outward[destination] = (*outward[site], label)
                enter[destination] = site, label
                queue.append(destination)
    assert set(outward) == set(to_root)

    inward = {0: ()}
    leave = {}
    for site in sorted(to_root, key=to_root.get):
        if site == 0:
            continue
        label = next(a for a, end in enumerate(rows[site]) if to_root[end] == to_root[site] - 1)
        destination = rows[site][label]
        inward[site] = (label, *inward[destination])
        leave[site] = site, label

    return rows, outward, inward, enter, leave


def short_basis_identity(key):
    rows, outward, inward, enter, leave = independent_trees(key)
    by_word = defaultdict(set)
    bound = 0
    for site, prefix in outward.items():
        for label, destination in enumerate(rows[site]):
            suffix = inward[destination]
            word = (*prefix, label, *suffix)
            by_word[word].add((site, label))
            bound = max(bound, len(prefix) + 1 + len(suffix))

    links = set()
    for word, group in by_word.items():
        state = 0
        markers = []
        for i, label in enumerate(word):
            end = rows[state][label]
            if word[:i] == outward[state] and word[i + 1:] == inward[end]:
                markers.append((i, (state, label)))
            state = end
        assert state == 0
        assert {edge for _, edge in markers} == group
        for (i, first), (j, second) in zip(markers, markers[1:]):
            assert j == i + 1
            links.add((first, second))

    assert links == {(enter[state], leave[state]) for state in outward if state}
    rank = (len(key) - 1) * len(outward) + 1
    assert len(by_word) == rank
    assert max(map(len, by_word)) == bound
    graph = prefix_congruence(by_word)
    image = graph_image(graph, key)
    assert image["isomorphism"]
    return len(outward), rank, bound


def run_small():
    menus = {}
    for degree, actions in AUDIT_MENUS:
        state_permutations = list(permutations(range(degree)))
        counts = Counter()
        for key in grid(state_permutations, repeat=actions):
            orbit, rank, length = short_basis_identity(key)
            counts[f"orbit={orbit},rank={rank},max_length={length}"] += 1
        menus[f"{degree}x{actions}"] = {"cases": sum(counts.values()), "distribution": dict(counts)}
        print("basis audit", degree, actions, sum(counts.values()), flush=True)
    return menus


def positive_graph(key):
    return {(i, label): destination for label, action in enumerate(key)
            for i, destination in enumerate(action)}


def counts_from_root(graph, maximum):
    by_length = {0: 1}
    counts = {0: 1}
    for length in range(1, maximum + 1):
        next_counts = defaultdict(int)
        for state, total in counts.items():
            for letter in range(4):
                destination = graph.get((state, letter))
                if destination is not None:
                    next_counts[destination] += total
        counts = next_counts
        by_length[length] = counts[0]
    return by_length


def pair_counts(graph, key, maximum):
    """Count accepted paths and correct accepts while following the actual key."""
    by_length = {0: (1, 1)}
    counts = {(0, 0): 1}
    for length in range(1, maximum + 1):
        next_counts = defaultdict(int)
        for (state, slot), total in counts.items():
            for label, action in enumerate(key):
                next_state = graph.get((state, label))
                if next_state is not None:
                    next_counts[next_state, action[slot]] += total
        counts = next_counts
        by_length[length] = (sum(total for (state, _), total in counts.items() if state == 0),
                             counts[0, 0])
    return by_length


def block_survival(graph, width):
    states = {0} | {state for state, _ in graph}
    counts = dict.fromkeys(states, 1)
    for _ in range(width):
        after = dict.fromkeys(states, 0)
        for (source, label), target in graph.items():
            if label >= 0:
                after[source] += counts[target]
        counts = after
    return max(counts.values())


def enumerated_counts(graph, key, stop):
    """Independent brute-force endpoint and word-membership audit."""
    checks = {}
    for length in range(3, stop + 1):
        accepts_count = true_accepts = accepted_actual = 0
        for word in grid(range(4), repeat=length):
            true = product(word, key)[0] == 0
            accepted = accepts(graph, word)
            accepted_actual += true
            accepts_count += accepted
            true_accepts += true and accepted
        checks[length] = accepted_actual, accepts_count, true_accepts
    return checks


def study_packet(packet, check_by_enumeration):
    key = packet["key"]
    actual = counts_from_root(positive_graph(key), max(LENGTHS))
    calibration = folded_graph(list(dict.fromkeys(edge_words(key).values())))
    assert counts_from_root(calibration, max(LENGTHS)) == actual
    studies = {}
    for name, training in packet["training"].items():
        words = [tuple(word) for word in training]
        graph = folded_graph(words)
        counts = counts_from_root(graph, max(LENGTHS))
        literal_by_length = Counter(map(len, words))
        novel = {str(n): {"true": actual[n] - literal_by_length[n],
                          "predicted": counts[n] - literal_by_length[n]}
                 for n in LENGTHS}
        for score in novel.values():
            assert 0 <= score["predicted"] <= score["true"]
        if check_by_enumeration:
            replayed = prefix_congruence(words)
            for n, result in enumerated_counts(replayed, key, 7).items():
                assert result == (actual[n], counts[n], counts[n])

        rotated_table = {}
        if name in ("wide_novel", "wide_all"):
            rotated_words = [tuple((a + 1) % 4 for a in word) for word in words]
            rotated = folded_graph(rotated_words)
            control_counts = pair_counts(rotated, key, 12)
            accepted_literals = Counter(len(word) for word in words if graph_endpoint(rotated, word) == 0)
            for n in range(3, 13):
                predicted, correct = control_counts[n]
                assert predicted == counts[n]
                rotated_table[str(n)] = {"correct": correct - accepted_literals[n],
                                         "false": predicted - correct}
            if check_by_enumeration:
                replayed = prefix_congruence(rotated_words)
                for n, result in enumerated_counts(replayed, key, 7).items():
                    assert result == (actual[n], *control_counts[n])
        studies[name] = {"novel": novel, "control": rotated_table,
                         "survival_block16": block_survival(graph, 16)}
    return studies


def main():
    start = perf_counter()
    small = run_small()
    source_packets = read(GENERATED / "orbit_coverage_full.json")
    rows = [study_packet(packet, i < 2) for i, packet in enumerate(source_packets)]
    summaries = {}
    for name in rows[0]:
        summary = {"novel": {}, "control": {}}
        for n in LENGTHS:
            record = Counter()
            control = Counter()
            for row in rows:
                element = row[name]
                record.update(element["novel"][str(n)])
                control.update(element["control"].get(str(n), {}))
            summary["novel"][str(n)] = dict(record)
            if control:
                summary["control"][str(n)] = dict(control)
        survival = [row[name]["survival_block16"] for row in rows]
        summary["survival_block16"] = {"min": min(survival), "max": max(survival), "possible": 4**16}
        summaries[name] = summary
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "basis_audit": small,
               "unrestricted_word_counts": summaries, "packets": rows}
    write(RESULTS / "coverage_audit.json", receipt)


if __name__ == "__main__":
    main()
