"""Extend factor colorings and lift them to W171's original indexed paths."""

from graph import Graph, verify_arcs


def inverse(permutation):
    preimages = [None] * len(permutation)
    for left, right in enumerate(permutation):
        assert preimages[right] is None
        preimages[right] = left
    assert None not in preimages
    return preimages


def partial_maps(graph, colors):
    maps = {}
    for left, label, right in graph.edges:
        table = maps.setdefault(label, {})
        assert table.setdefault(colors[left], colors[right]) == colors[right]
    return maps


def complete(graph, colors, limit):
    graph.check(colors, limit)
    assert colors[graph.top] == 0
    assert [colors[v] for v in graph.glyphs] == list(range(len(graph.glyphs)))
    maps = partial_maps(graph, colors)
    for table in maps.values():
        missing = sorted(set(range(limit)) - table.keys())
        unused = sorted(set(range(limit)) - set(table.values()))
        assert len(missing) == len(unused)
        table.update(zip(missing, unused))
    return {g: [table[x] for x in range(limit)] for g, table in maps.items()}


def collect_factors(factors, limit):
    shared = {}
    reset = {}
    for runs, graph, reset_base, colors in factors:
        maps = complete(graph, colors, limit)
        for g, permutation in maps.items():
            if g < reset_base:
                assert g not in shared
                shared[g] = permutation
        for i, run in enumerate(runs):
            reset[run.panel, run.cut] = maps.get(reset_base + i, list(range(limit)))
    return shared, reset


def make_bridges(words, rows, cards, shared, reset, limit):
    """Temporarily assign the bridge maps by composing the adjacent run resets."""
    names = {card: i for i, card in enumerate(cards)}
    operations = dict(shared)
    reset_by_body = []
    bridges = 0
    for p, (word, row) in enumerate(zip(words, rows)):
        deck = reset[p, 0]
        reset_by_body.append(deck)
        for i, (g, card) in enumerate(zip(word, row), 1):
            if (p, i) in reset:
                assert g not in operations
                desired = reset[p, i]
                locations = inverse(deck)
                operations[g] = [locations[value] for value in desired]
                bridges += 1
            deck = [deck[j] for j in operations[g]]
            if (p, i) in reset:
                assert deck == reset[p, i]
            assert deck[0] == names[card]
    assert set(operations) == set().union(*words)
    return operations, reset_by_body, bridges


def replay_physical_maps(words, rows, cards, operations, resets):
    """Independently replay by moving each card forward to its new location."""
    names = {card: i for i, card in enumerate(cards)}
    moves = {g: inverse(f) for g, f in operations.items()}
    count = 0
    for word, row, reset in zip(words, rows, resets):
        locations = inverse(reset)
        for g, card in zip(word, row):
            locations = [moves[g][slot] for slot in locations]
            assert locations[names[card]] == 0
            count += 1
    return count


def path_colors(words, rows, cards, operations, resets):
    """Generate the color of each position in each original observation path."""
    name = {card: i for i, card in enumerate(cards)}
    colors = {}
    for p, (word, row) in enumerate(zip(words, rows)):
        for t, card in enumerate(row, 1):
            site = 0
            for position in range(t, 0, -1):
                site = operations[word[position - 1]][site]
                colors[p, t, position] = site
            glyph = resets[p][site]
            assert glyph == name[card]
            colors[p, t, 0] = glyph
    return colors


def lift_full(graph, folded, words, rows, factors, limit):
    cards = sorted(set().union(*rows))
    shared, reset = collect_factors(factors, limit)
    operations, resets, bridges = make_bridges(words, rows, cards, shared, reset, limit)
    assignment, stats = quotient_from_maps(graph, folded, words, rows, cards, operations, resets, limit)
    return assignment, {**stats, "bridges": bridges}


def quotient_from_maps(graph, folded, words, rows, cards, operations, resets, limit):
    read_count = replay_physical_maps(words, rows, cards, operations, resets)
    positions = path_colors(words, rows, cards, operations, resets)
    assignment = {graph.top: 0}
    for edge in folded.edges:
        c = positions[edge.ref]
        assert assignment.setdefault(folded.root(edge.target), c) == c
    edge_count = graph.check(assignment, limit)
    return assignment, {"replayed_observations": read_count, "raw_edge_targets": len(positions),
                        "folded_edges": edge_count}


def compare_to_original_paths(graph, colors, trie, back, words, rows):
    """Check all CSV path incidences using only witness colors, without maps."""
    transitions, positions, glyphs, roots, _ = trie
    front = {u: v for v, u in back.items()}
    name = {glyph: colors[back[roots[v]]] for glyph, v in glyphs.items()}
    reset_base = max(map(max, words)) + 1
    arcs = []
    for p, (word, row) in enumerate(zip(words, rows)):
        for t, card in enumerate(row, 1):
            node = graph.top
            for pos in range(t, 0, -1):
                target = back[roots[positions[p, t, pos]]]
                label = word[pos - 1]
                assert transitions[front[node], label] == roots[positions[p, t, pos]]
                arcs.append((colors[node], label, colors[target]))
                node = target
            assert transitions[front[node], reset_base + p] == roots[glyphs[card]]
            arcs.append((colors[node], reset_base + p, name[card]))
    return verify_arcs(arcs)
