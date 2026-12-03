"""Independent cancellation check using loops forced by within-body returns."""

from itertools import combinations


def return_loops(words, rows):
    for word, row in zip(words, rows):
        previous = {}
        for last, card in enumerate(row):
            if card in previous:
                # The shared reset and earlier moves cancel by injectivity.
                yield word[last:previous[card]:-1]
            previous[card] = last


def folded_loops(loops):
    arcs = []
    count = 1
    for loop in loops:
        start = 0
        for position, label in enumerate(loop, 1):
            end = 0 if position == len(loop) else count
            arcs.extend(((start, label, end), (end, -label, start)))
            count += end != 0
            start = end

    transitions, rounds, _ = fold_arcs(arcs, count)
    return transitions, rounds


def fold_arcs(arcs, count):
    """Rebuild the signed transition table until no equality is added."""
    parent = list(range(count))

    def representative(node):
        trail = []
        while parent[node] != node:
            trail.append(node)
            node = parent[node]
        for member in trail:
            parent[member] = node
        return node

    rounds = 0
    while True:
        rounds += 1
        transitions = {}
        changed = False
        for source, label, target in arcs:
            key = representative(source), label
            end = representative(target)
            prior = representative(transitions.setdefault(key, end))
            if end != prior:
                earlier, later = sorted((end, prior))
                parent[later] = earlier
                changed = True
        if not changed:
            return transitions, rounds, [representative(node) for node in range(count)]


def walk(transitions, word, start=0):
    site = start
    for label in word:
        site = transitions.get((site, label))
        if site is None:
            return None
    return site


def return_check(words, rows):
    loops = list(return_loops(words, rows))
    transitions, rounds = folded_loops(loops)
    assert all(walk(transitions, loop) == 0 for loop in loops)
    distinct_queries = rejected = forced = 0
    shortest = None
    for panel, (word, row) in enumerate(zip(words, rows)):
        for first, last in combinations(range(len(word)), 2):
            if row[first] == row[last]:
                continue
            distinct_queries += 1
            end = walk(transitions, word[last:first:-1])
            if end is None:
                rejected += 1
            elif end == 0:
                forced += 1
                candidate = (last - first, panel, first, last)
                if shortest is None or candidate < shortest:
                    shortest = candidate
    witness = None
    if shortest is not None:
        length, panel, first, last = shortest
        witness = {
            "panel": panel, "positions": [first + 1, last + 1], "length": length,
            "cards": [rows[panel][first], rows[panel][last]],
        }
    return {
        "loops": len(loops), "oriented_transitions": len(transitions), "rounds": rounds,
        "queries": distinct_queries, "queries_with_missing_transition": rejected,
        "forced_returns": forced, "shortest": witness,
    }


def consecutive_conflicts(words, rows):
    """Scan all aligned equal-operation runs, even within a single body."""
    cells = [(panel, idx) for panel, word in enumerate(words) for idx in range(1, len(word))]
    conflicts = []
    for (p, i), (q, j) in combinations(cells, 2):
        first, second = i, j
        while (i < len(words[p]) and j < len(words[q]) and words[p][i] == words[q][j]):
            if (rows[p][i] == rows[p][first - 1]) != (rows[q][j] == rows[q][second - 1]):
                conflicts.append(((p, first + 1, i + 1), (q, second + 1, j + 1)))
            i += 1
            j += 1
    return conflicts
