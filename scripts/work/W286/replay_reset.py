"""Verify reset proofs and complete quotients directly in original coordinates."""

from collections import defaultdict

from reset_graph import TARGET
from audit import link_routes
from verify import verify_eye_links


def required_links(proof):
    links = set()
    for (p, _, j, _), (q, _, k, _) in proof["merges"]:
        if j and k and (p, j) != (q, k):
            links.add(tuple(sorted(((p, j), (q, k)))))
    return links


def eye_proof(proof, rows, groups, framed, patterns, action_edges):
    links = required_links(proof)
    routes = link_routes(action_edges, sorted(links))
    validated = verify_eye_links(framed, patterns, "all", TARGET, False, routes)
    assert links == validated
    counts = check_proof(proof, rows, groups, lambda a, b: tuple(sorted((a, b))) in validated)
    return {**proof, "operation_routes": routes, **counts}


def check_proof(proof, rows, groups, linked):
    parent = {}

    def root(node):
        initial = node
        while parent.get(node, node) != node:
            node = parent[node]
        parent[initial] = node
        return node

    def edge(ref):
        panel, time, position, sign = ref
        assert 0 <= panel < len(rows) and 1 <= time <= len(rows[panel])
        assert 0 <= position <= time and sign in (-1, 1)
        before = ("top",) if position == time else ("site", panel, time, position + 1)
        after = ("site", panel, time, position) if position else ("glyph", rows[panel][time - 1])
        label = ("op", panel, position) if position else ("reset", groups[panel])
        return (*((before, after) if sign == 1 else (after, before)), label, sign)

    shared_reset_merges = 0
    for first, second in proof["merges"]:
        a, b, label, sign = edge(first)
        x, y, other, other_sign = edge(second)
        assert sign == other_sign
        if label != other:
            assert label[0] == other[0] == "op" and linked(label[1:], other[1:])
        elif label[0] == "reset" and first[0] != second[0]:
            shared_reset_merges += 1
        assert root(a) == root(x)
        b, y = root(b), root(y)
        assert b != y
        parent[y] = b
    checked = set()
    for a, b in proof["pairs"]:
        assert a < b and (a, b) not in checked
        assert root(("glyph", a)) == root(("glyph", b))
        checked.add((a, b))
    assert checked
    return {"pairs_replayed": len(checked), "primitive_merges": len(proof["merges"]),
            "cross_panel_reset_merges": shared_reset_merges}


def complete_maps(incidences, limit):
    forward, inverse = defaultdict(dict), defaultdict(dict)
    count = 0
    for x, label, y in incidences:
        assert 0 <= x < limit and 0 <= y < limit
        assert forward[label].setdefault(x, y) == y
        assert inverse[label].setdefault(y, x) == x
        count += 1
    available = set(range(limit))
    tables = {}
    for label, table in forward.items():
        sources = sorted(available - table.keys())
        sinks = sorted(available - inverse[label].keys())
        assert len(sources) == len(sinks)
        table.update(zip(sources, sinks))
        tables[label] = tuple(table[i] for i in range(limit))
        assert set(tables[label]) == available
    return tables, count


def replay_decks(words, rows, groups, arrays, glyph_colors, top, reset_base):
    """Move physical cards forward, using pullback tables supplied by the verifier."""
    checks = 0
    for panel, (word, row) in enumerate(zip(words, rows)):
        reset = arrays[reset_base + groups[panel]]
        positions = [reset.index(i) for i in range(len(reset))]
        pushforward = {label: [arrays[label].index(i) for i in range(len(reset))] for label in set(word)}
        assert len(word) == len(row)
        for label, glyph in zip(word, row):
            positions = [pushforward[label][site] for site in positions]
            assert positions[glyph_colors[glyph]] == top
            checks += 1
    return checks


def replay_witness(graph, colors, trie, translate, words, rows, groups, limit):
    graph.check(colors, limit)

    def color(node):
        return colors[translate[trie.roots[node]]]

    def literal():
        for (panel, time, position), sink in trie.positions.items():
            if position:
                source = 0 if position == time else trie.positions[panel, time, position + 1]
                yield color(source), words[panel][position - 1], color(sink)
            else:
                source, label, endpoint = trie.resets[panel, time]
                assert endpoint == sink
                yield color(source), label, color(sink)

    tables, incidences = complete_maps(literal(), limit)
    glyph_colors = {card: color(node) for card, node in trie.cards.items()}
    top = color(0)
    reset_base = max(map(max, words)) + 1
    observations = replay_decks(words, rows, groups, tables, glyph_colors, top, reset_base)
    assert incidences == len(trie.positions) and observations == sum(map(len, rows))
    reset_sources = defaultdict(set)
    for (panel, _), (source, _, _) in trie.resets.items():
        reset_sources[groups[panel]].add(color(source))
    assert len(set(glyph_colors.values())) == len(glyph_colors)
    glyph_nodes = set(graph.glyphs)
    site_colors = {colors[v] for v in graph.vertices if v not in glyph_nodes}
    return {"folded_signed_edges": 2 * len(graph.edges), "original_edges": incidences,
            "forward_observations": observations, "site_colors": len(site_colors),
            "reset_source_colors": {group: len(sites) for group, sites in reset_sources.items()},
            "completed_permutations": len(tables)}
