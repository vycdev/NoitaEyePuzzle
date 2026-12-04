"""Agreement-site graphs and an independent backwards horizon calculation."""

from collections import defaultdict, deque
from functools import lru_cache

from predict import conjugate, inverse, prefixes, terminal_classes, reader_orbits
from replay import word_trace


def bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def mask_of(sites):
    return sum(1 << site for site in sites)


def initial_mask(actions, fork):
    left, right = (actions[index] for index in fork)
    return mask_of(site for site, (a, b) in enumerate(zip(left, right)) if a == b)


@lru_cache(maxsize=None)
def move_table(action, reader):
    back = inverse(action)
    return tuple(
        -1 if mask & (1 << reader) else mask_of(back[site] for site in bits(mask))
        for mask in range(1 << len(action))
    )


def move_tables(actions, readers):
    return tuple(move_table(tuple(action), reader) for action, reader in zip(actions, readers))


def reachable_graph(initial, tables):
    graph = {}
    shortest_live = {initial: ""}
    queue = deque([initial])
    first_return = None
    while queue:
        mask = queue.popleft()
        word = shortest_live[mask]
        edges = []
        for letter, table in enumerate(tables):
            target = table[mask]
            if target == -1:
                if first_return is None:
                    first_return = word + str(letter)
                continue
            edges.append((letter, target))
            if target not in shortest_live:
                shortest_live[target] = word + str(letter)
                queue.append(target)
        graph[mask] = edges
    return graph, first_return


def heights_to_extinction(graph):
    """Peel finite-height states starting at nodes with no surviving edge."""
    predecessors = defaultdict(list)
    remaining = {}
    for source, edges in graph.items():
        remaining[source] = len(edges)
        for _, target in edges:
            predecessors[target].append(source)

    frontier = deque(source for source, count in remaining.items() if not count)
    heights = dict.fromkeys(frontier, 0)
    while frontier:
        target = frontier.popleft()
        for source in predecessors[target]:
            remaining[source] -= 1
            heights[source] = max(heights.get(source, 0), heights[target] + 1)
            if remaining[source] == 0:
                frontier.append(source)
    return {source: heights[source] for source, count in remaining.items() if count == 0}


def horizon_certificate(initial, tables):
    graph, first_word = reachable_graph(initial, tables)
    heights = heights_to_extinction(graph)
    result = {"first_word": first_word, "reachable": len(graph), "finite_nodes": len(heights)}
    state, steps = initial, []
    if initial in heights:
        while heights[state]:
            letter, target = next((letter, target) for letter, target in graph[state]
                                  if heights[target] + 1 == heights[state])
            state = target
            steps.append(str(letter))
        result["last_depth"] = heights[initial]
        result["last_word"] = "".join(steps)
    else:
        offset = {}
        while state not in offset:
            offset[state] = len(steps)
            letter, state = next((letter, target) for letter, target in graph[state] if target not in heights)
            steps.append(str(letter))
        result["last_depth"] = None
        result["stem"] = "".join(steps[:offset[state]])
        result["loop"] = "".join(steps[offset[state]:])
    return result


@lru_cache(maxsize=None)
def backward_table(action, reader):
    """For each destination set, record its live predecessor by site incidence."""
    table = [0] * (1 << len(action))
    for new_mask in range(len(table)):
        old_mask = 0
        for new_slot, old_slot in enumerate(action):
            if new_mask & (1 << new_slot):
                old_mask |= 1 << old_slot
        if not (old_mask & (1 << reader)):
            table[new_mask] = 1 << old_mask
    return tuple(table)


def backward_tables(actions, readers):
    return tuple(backward_table(tuple(action), reader) for action, reader in zip(actions, readers))


@lru_cache(maxsize=None)
def every_mask_with_size(n, count):
    return sum(1 << mask for mask in range(1 << n) if bin(mask).count("1") == count)


def backward_depth(initial, tables, n):
    feasible = every_mask_with_size(n, bin(initial).count("1"))
    marker = 1 << initial
    depth = 0
    while True:
        before = 0
        for target in bits(feasible):
            for table in tables:
                before |= table[target]
        if not before & marker:
            return depth
        if before == feasible:
            return None
        assert before & ~feasible == 0
        feasible = before
        depth += 1


def site_distances(actions, readers):
    """Shortest length to carry any reader to each site by an action word."""
    distances = dict.fromkeys(readers, 0)
    queue = deque(readers)
    while queue:
        source = queue.popleft()
        for action in actions:
            target = action[source]
            if target not in distances:
                distances[target] = distances[source] + 1
                queue.append(target)
    return distances


def first_by_sites(initial, distances):
    possible = [distances[site] + 1 for site in bits(initial) if site in distances]
    return min(possible) if possible else None


def physical_flags(actions, readers, fork, word):
    trace = word_trace(actions, readers, fork, tuple(map(int, word)))
    return [a == b for a, b in trace["emissions"]], trace["delta"]


def verify_certificate(actions, readers, fork, certificate):
    first = certificate["first_word"]
    if first is not None:
        flags, _ = physical_flags(actions, readers, fork, first)
        assert flags == [False] * (len(first) - 1) + [True]

    if certificate["last_depth"] is not None:
        prefix = certificate["last_word"]
        assert len(prefix) == certificate["last_depth"]
        for letter in range(len(readers)):
            flags, _ = physical_flags(actions, readers, fork, prefix + str(letter))
            assert flags == [False] * len(prefix) + [True]
    else:
        prefix, cycle = certificate["stem"], certificate["loop"]
        agreement_sets = []
        for laps in (0, 1, 2):
            word = prefix + cycle * laps
            flags, delta = physical_flags(actions, readers, fork, word + "0")
            assert not any(flags[:-1])
            agreement_sets.append(tuple(site for site, card in enumerate(delta) if site == card))
        assert cycle and len(set(agreement_sets)) == 1


def graph_terminal(actions, readers, fork, lag):
    """Extract exact classes at a certified final at-risk layer of any length."""
    actions = tuple(map(tuple, actions))
    inverse_actions = tuple(map(inverse, actions))
    pair = actions[fork[0]], actions[fork[1]]
    live = {pair: [1]}
    examples = {pair: ("",)}
    for _ in range(lag - 1):
        following = defaultdict(lambda: [0])
        words = {}
        for (left, right), mass in live.items():
            for letter, (reader, move, back) in enumerate(zip(readers, actions, inverse_actions)):
                if left[reader] == right[reader]:
                    continue
                target = conjugate(left, move, back), conjugate(right, move, back)
                following[target][0] += mass[0]
                extended = tuple(word + str(letter) for word in examples[left, right])
                words[target] = prefixes(words.get(target, ()), extended)
        live, examples = following, words
    assert live
    return {"lag": lag, "classes": terminal_classes(live, examples, readers, reader_orbits(actions), actions)}
