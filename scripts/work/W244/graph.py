"""Two-site mismatch graph and an independent physical-deck certificate."""

from collections import deque
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W225"))
from horizons import heights_to_extinction
from replay import destinations, move_decks, validate_legal_key, word_trace


READERS = (0, 2, 4)
FORK = (0, 1)


def support(left, right):
    return tuple(i for i, (a, b) in enumerate(zip(left, right)) if a != b)


def pair_graph(actions):
    initial = support(*actions[:2])
    assert len(initial) == 2
    inverse = destinations(actions)
    graph = {}
    pending = [initial]
    reached = {initial}
    for pair in pending:
        edges = []
        for letter, reader in enumerate(READERS):
            if reader not in pair:
                continue
            target = tuple(sorted(inverse[letter][site] for site in pair))
            edges.append((letter, target))
            if target not in reached:
                reached.add(target)
                pending.append(target)
        graph[pair] = edges
    return initial, graph


def pair_bounds(actions, initial, graph):
    """Check the local constraints used in the general counting proof."""
    outside_count = len(actions[0]) - len(READERS)
    exits = {row.index(r) for r, row in zip(READERS, actions)}
    readers = set(READERS)
    assert exits.isdisjoint(readers)
    singleton_targets = {tuple(sorted((r, x))) for r in READERS for x in exits}
    for state, edges in graph.items():
        for _, target in edges:
            hits = readers.intersection(target)
            assert len(hits) <= 1
            if hits:
                assert target in singleton_targets
        if state != initial:
            assert len(edges) <= 1
    return min(3 * outside_count, len(singleton_targets)) + 2


def classify(actions):
    initial, graph = pair_graph(actions)
    heights = heights_to_extinction(graph)
    lag = heights[initial] + 1 if initial in heights else None
    if lag is not None:
        assert lag <= pair_bounds(actions, initial, graph) <= 3 * len(actions[0]) - 5
    return lag, initial, graph, heights


def path_certificate(initial, graph, heights):
    state = initial
    path = []
    if state in heights:
        while heights[state]:
            letter, state = next((letter, target) for letter, target in graph[state]
                                 if heights[target] == heights[state] - 1)
            path.append(str(letter))
        return {"longest_live": "".join(path)}

    offsets = {}
    while state not in offsets:
        offsets[state] = len(path)
        letter, state = next((letter, target) for letter, target in graph[state] if target not in heights)
        path.append(str(letter))
    boundary = offsets[state]
    return {"stem": "".join(path[:boundary]), "loop": "".join(path[boundary:])}


def physical_graph(actions, fork):
    """Build edges by actual card movement and the read comparison."""
    validate_legal_key(actions, READERS)
    routing = destinations(actions)
    reset = list(range(len(actions[0])))
    left, right = move_decks(reset, reset, routing[fork[0]])[0], move_decks(reset, reset, routing[fork[1]])[0]
    initial = support(left, right)
    decks = {initial: (left, right, READERS[fork[0]], READERS[fork[1]])}
    pending = [initial]
    graph = {}
    for state in pending:
        left, right, previous_left, previous_right = decks[state]
        edges = []
        for letter, site in enumerate(READERS):
            card_left, card_right = left[site], right[site]
            assert card_left != previous_left and card_right != previous_right
            if card_left == card_right:
                continue
            moved_left, moved_right = move_decks(left, right, routing[letter])
            target = support(moved_left, moved_right)
            edges.append((letter, target))
            if target not in decks:
                decks[target] = moved_left, moved_right, card_left, card_right
                pending.append(target)
        graph[state] = edges
    return initial, graph


def forward_topology(initial, graph):
    """Independent upper bound by indegrees and longest distances from the fork."""
    indegrees = dict.fromkeys(graph, 0)
    for edges in graph.values():
        for _, target in edges:
            indegrees[target] += 1
    queue = deque(state for state, count in indegrees.items() if not count)
    order = []
    distances = {initial: 0}
    while queue:
        state = queue.popleft()
        order.append(state)
        for _, target in graph[state]:
            distances[target] = max(distances.get(target, 0), distances[state] + 1)
            indegrees[target] -= 1
            if indegrees[target] == 0:
                queue.append(target)
    if len(order) != len(graph):
        return None, order, distances
    return max(distances.values()) + 1, order, distances


def trace(actions, fork, word):
    observed = word_trace(actions, READERS, fork, tuple(map(int, word)))
    emissions = observed["emissions"]
    prior = tuple(READERS[f] for f in fork)
    for pair in emissions:
        assert all(a != b for a, b in zip(prior, pair))
        prior = pair
    disagreements = support(range(len(observed["delta"])), observed["delta"])
    return {"word": word, "emissions": emissions, "support_before_last": disagreements}


def check_trace(actions, fork, word, returns):
    record = trace(actions, fork, word)
    flags = [a == b for a, b in record["emissions"]]
    assert not any(flags[:-1]) and flags[-1] == returns
    return record


def verify(actions, fork=FORK, pair_result=None):
    initial, graph = physical_graph(actions, fork)
    lag, order, distances = forward_topology(initial, graph)
    heights = heights_to_extinction(graph)
    if pair_result is not None:
        assert pair_result == (lag, initial, graph, heights)

    path = path_certificate(initial, graph, heights)
    if lag is not None:
        assert len(path["longest_live"]) + 1 == lag
        traces = [check_trace(actions, fork, path["longest_live"] + str(c), True) for c in range(3)]
    else:
        assert path["loop"]
        traces = [trace(actions, fork, path["stem"] + path["loop"] * laps + "0") for laps in (0, 1, 2)]
        assert all(a != b for row in traces for a, b in row["emissions"][:-1])
        assert all(row["support_before_last"] == traces[0]["support_before_last"] for row in traces)

    prefixes = {initial: ""}
    for state in graph:
        if len(graph[state]) < len(READERS):
            returns = next(c for c in range(3) if c not in {letter for letter, _ in graph[state]})
            first = check_trace(actions, fork, prefixes[state] + str(returns), True)
            break
        for letter, target in graph[state]:
            prefixes.setdefault(target, prefixes[state] + str(letter))
    else:
        first = None

    return {
        "actions": actions, "fork": fork, "initial": initial, "last_lag": lag, **path,
        "first": first, "physical": traces, "topological_order": order,
        "graph": [{"support": state, "live_edges": edges, "distance": distances.get(state)}
                  for state, edges in graph.items()],
    }


def orbit_pairs(n):
    outside = [i for i in range(n) if i not in READERS]
    pairs = [*combinations(READERS, 2), *((r, outside[0]) for r in READERS), tuple(outside[:2])]
    return sorted(tuple(sorted(pair)) for pair in pairs)
