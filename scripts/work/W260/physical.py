"""Independent two-deck updates and replayable first-return certificates."""

from collections import deque
from itertools import permutations
from pathlib import Path
import sys


READERS = (0, 2, 4)
ROOT = Path(__file__).resolve().parents[3]


def place_cards(deck, row):
    return tuple(deck[source] for source in row)


def disagreement(left, right):
    return sum(1 << site for site, cards in enumerate(zip(left, right)) if cards[0] != cards[1])


def validate(actions, fork, cycle):
    reset = tuple(range(len(actions[0])))
    for reader, row in zip(READERS, actions):
        assert tuple(sorted(row)) == reset
        moved = place_cards(reset, row)
        assert all(moved[site] != reader for site in READERS)
    if cycle is not None:
        left, right = (actions[letter] for letter in fork)
        rotated = dict(zip(cycle, cycle[1:] + cycle[:1]))
        assert all(right[site] == left[rotated.get(site, site)] for site in reset)
        assert disagreement(left, right) == sum(1 << site for site in cycle)
    return reset


def graph_from_decks(actions, fork=(0, 1), cycle=None):
    reset = validate(actions, fork, cycle)
    left, right = (place_cards(reset, actions[letter]) for letter in fork)
    initial = disagreement(left, right)
    graph = {}
    representatives = {initial: (left, right, reset[READERS[fork[0]]], reset[READERS[fork[1]]])}
    pending = [initial]
    for state in pending:
        left, right, previous_left, previous_right = representatives[state]
        edges = []
        for reader, row in zip(READERS, actions):
            card_left, card_right = left[reader], right[reader]
            assert card_left != previous_left and card_right != previous_right
            if card_left == card_right:
                edges.append(0)
                continue
            moved_left, moved_right = place_cards(left, row), place_cards(right, row)
            target = disagreement(moved_left, moved_right)
            edges.append(target)
            if target not in representatives:
                representatives[target] = moved_left, moved_right, card_left, card_right
                pending.append(target)
        graph[state] = tuple(edges)
    return initial, graph


def forward_ranks(initial, graph):
    indegrees = dict.fromkeys(graph, 0)
    for edges in graph.values():
        for target in filter(None, edges):
            indegrees[target] += 1
    pending = deque(state for state, indegree in indegrees.items() if not indegree)
    order = []
    ranks = {initial: 0}
    paths = {initial: ""}
    while pending:
        state = pending.popleft()
        order.append(state)
        for letter, target in enumerate(graph[state]):
            if not target:
                continue
            rank = ranks[state] + 1
            if rank > ranks.get(target, -1):
                ranks[target] = rank
                paths[target] = paths[state] + str(letter)
            indegrees[target] -= 1
            if not indegrees[target]:
                pending.append(target)
    if len(order) != len(graph):
        return 0, order, ranks, None
    end = max(graph, key=ranks.get)
    assert graph[end] == (0, 0, 0)
    return ranks[end] + 1, order, ranks, paths[end]


def find_lasso(initial, graph):
    """Use reverse sink peeling to find an infinite live walk."""
    predecessors = {state: [] for state in graph}
    degree = {state: sum(bool(target) for target in edges) for state, edges in graph.items()}
    for state, edges in graph.items():
        for target in filter(None, edges):
            predecessors[target].append(state)
    pending = [state for state, count in degree.items() if count == 0]
    for state in pending:
        for parent in predecessors[state]:
            degree[parent] -= 1
            if degree[parent] == 0:
                pending.append(parent)
    state = initial
    seen = {}
    word = ""
    while state not in seen:
        seen[state] = len(word)
        letter, state = next((letter, target) for letter, target in enumerate(graph[state])
                             if target and degree[target])
        word += str(letter)
    return word[:seen[state]], word[seen[state]:]


def trace(actions, word, fork=(0, 1)):
    reset = tuple(range(len(actions[0])))
    left, right = (place_cards(reset, actions[letter]) for letter in fork)
    previous = tuple(READERS[letter] for letter in fork)
    supports = [disagreement(left, right)]
    emissions = []
    for letter in map(int, word):
        reader = READERS[letter]
        current = (left[reader], right[reader])
        assert all(a != b for a, b in zip(previous, current))
        emissions.append(current)
        left, right = place_cards(left, actions[letter]), place_cards(right, actions[letter])
        supports.append(disagreement(left, right))
        previous = current
    return {"word": word, "emissions": emissions, "supports": supports}


def certify(actions, lag, initial, graph, fork=(0, 1)):
    physical_lag, order, ranks, path = forward_ranks(initial, graph)
    assert physical_lag == lag
    if lag:
        trials = [trace(actions, path + str(letter), fork) for letter in range(3)]
        for row in trials:
            assert [a == b for a, b in row["emissions"]] == [False] * (lag - 1) + [True]
        assert all(ranks[target] > ranks[state] for state, edges in graph.items() for target in filter(None, edges))
        witness = {"longest_live": path, "traces": trials, "order": order, "ranks": ranks}
    else:
        stem, loop = find_lasso(initial, graph)
        row = trace(actions, stem + loop * 2, fork)
        assert all(a != b for a, b in row["emissions"])
        assert row["supports"][len(stem)] == row["supports"][len(stem + loop)] == row["supports"][-1]
        witness = {"stem": stem, "loop": loop, "traces": [row]}
    return {"actions": actions, "lag": lag, "initial": initial, "graph": graph, **witness}


def relabel(row, names):
    new = [None] * len(row)
    for site, source in enumerate(row):
        new[names[site]] = names[source]
    return tuple(new)


def outside_renamings(n):
    outside = [i for i in range(n) if i not in READERS]
    for images in permutations(outside):
        names = list(range(n))
        for source, target in zip(outside, images):
            names[source] = target
        yield names


def cycle_canonical(cycle):
    offset = cycle.index(min(cycle))
    return cycle[offset:] + cycle[:offset]


def rank_key(actions, fork=(0, 1), cycle=None):
    initial, graph = graph_from_decks(actions, fork, cycle)
    lag, _, _, _ = forward_ranks(initial, graph)
    return lag, initial, graph


def saved_controls():
    import json

    sys.path.insert(0, str(ROOT / "scripts/work/W244"))
    import graph as w244
    import templates

    folder = ROOT / "results/work/W244"
    controls = json.loads((folder / "CONTROLS.json").read_text())["controls"]
    template_rows = json.loads((folder / "TEMPLATES.json").read_text())
    records = {}
    for label, lag in (("N5_maximum", 8), ("N6_maximum", 11)):
        for mode, saved in controls[label].items():
            actions, fork = saved["actions"], saved["fork"]
            actual, initial, graph = rank_key(actions, fork)
            assert actual == lag == saved["last_lag"]
            assert trace(actions, saved["longest_live"] + "0", fork)["emissions"] == [
                tuple(emission) for emission in saved["physical"][0]["emissions"]
            ]
            if mode == "fixed_fork":
                assert w244.classify(actions)[0] == lag
            records[f"{label}:{mode}"] = certify(actions, lag, initial, graph, fork)
    for root, saved in template_rows["short_cycle_controls"].items():
        actions = saved["actions"]
        lag, initial, graph = rank_key(actions)
        assert lag == saved["last_lag"] == w244.classify(actions)[0] < 11
        records[f"short:{root}"] = certify(actions, lag, initial, graph)
    for root, saved in template_rows["counts"].items():
        root_sites = tuple(map(int, root.strip("()").split(", ")))
        cut = saved["cut_templates"][0]
        actions = next(templates.instantiate(root_sites, saved["minimum_n"], cut["rows"], cut["active"], cut["cut"]))
        lag, initial, graph = rank_key(actions)
        assert lag == 11 == w244.classify(actions)[0]
        records[f"saturated:{root}"] = certify(actions, lag, initial, graph)
    return records
