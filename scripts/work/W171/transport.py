"""Transport distinctness through matched oriented transitions."""

from collections import defaultdict, deque
from itertools import combinations

from fold import ObservationFold
from returns import fold_arcs


def pair(a, b):
    assert a != b
    return (a, b) if a < b else (b, a)


def quotient(words, rows):
    folded = ObservationFold(words, rows)
    assert folded.first is None
    outgoing = defaultdict(dict)
    for edge in folded.edges:
        a = folded.root(edge.source)
        b = folded.root(edge.target)
        assert outgoing[a].setdefault(edge.label, b) == b
        assert outgoing[b].setdefault(-edge.label, a) == a
    cards = {card: folded.root(node) for card, node in folded.cards.items()}
    return folded, outgoing, cards


def trie_quotient(words, rows):
    prefixes = {}
    resets = []
    positions = {}
    cards = {card: i for i, card in enumerate(sorted(set().union(*rows)), 1)}
    count = len(cards) + 1
    reset_base = max(map(max, words)) + 1
    for panel, (word, row) in enumerate(zip(words, rows)):
        for observed, card in enumerate(row, 1):
            node = 0
            for position in range(observed, 0, -1):
                end = prefixes.setdefault((node, word[position - 1]), count)
                count += end == count
                positions[panel, observed, position] = end
                node = end
            resets.append((node, reset_base + panel, cards[card]))
            positions[panel, observed, 0] = cards[card]
    arcs = [(a, label, b) for (a, label), b in prefixes.items()]
    arcs.extend(resets)
    arcs.extend([(b, -label, a) for a, label, b in arcs])
    transitions, rounds, roots = fold_arcs(arcs, count)
    return transitions, positions, cards, roots, rounds


def crosswalk(folded, trie, outgoing, primary_cards):
    transitions, positions, cards, roots, rounds = trie
    forward = {folded.root(0): roots[0]}
    backward = {roots[0]: folded.root(0)}
    for edge in folded.edges:
        original = folded.root(edge.target)
        independent = roots[positions[edge.ref]]
        assert forward.setdefault(original, independent) == independent
        assert backward.setdefault(independent, original) == original
    assert len(forward) == len(set(roots)) == folded.class_count
    assert all(roots[node] == forward[primary_cards[card]] for card, node in cards.items())
    assert len(transitions) == sum(map(len, outgoing.values()))
    for source, labels in outgoing.items():
        for label, target in labels.items():
            assert transitions[forward[source], label] == forward[target]
    return backward, rounds


def breadth_first(outgoing, glyph_nodes, *, keep_parents=False):
    seeds = set(combinations(sorted(glyph_nodes), 2))
    reached = set(seeds)
    parent = dict.fromkeys(seeds) if keep_parents else None
    pending = deque(sorted(seeds))
    while pending:
        current = pending.popleft()
        a, b = current
        left, right = outgoing[a], outgoing[b]
        for label in left.keys() & right.keys():
            image = pair(left[label], right[label])
            if image not in reached:
                reached.add(image)
                pending.append(image)
                if parent is not None:
                    parent[image] = current, label
    return reached, parent


def generator_sweeps(transitions, glyph_nodes):
    """Sweep dirty source rows of each generator's pair relation."""
    domains = defaultdict(dict)
    generators = defaultdict(set)
    for (source, generator), target in transitions.items():
        domains[generator][source] = target
        generators[source].add(generator)
    seen = defaultdict(set)
    pending = deque()
    dirty = {}

    def mark(a, b):
        assert a != b
        if b in seen[a]:
            return
        seen[a].add(b)
        seen[b].add(a)
        for generator in generators[a] & generators[b]:
            if generator not in dirty:
                pending.append(generator)
                dirty[generator] = set()
            dirty[generator].add(a)

    for a, b in combinations(glyph_nodes, 2):
        mark(a, b)
    while pending:
        generator = pending.popleft()
        domain = domains[generator]
        for a in dirty.pop(generator):
            for b in seen[a] & domain.keys():
                mark(domain[a], domain[b])
    return seen


def transported_pairs(folded, trie, outgoing, cards):
    backward, rounds = crosswalk(folded, trie, outgoing, cards)
    primary, _ = breadth_first(outgoing, cards.values())
    transitions, _, independent_cards, roots, _ = trie
    independent = generator_sweeps(transitions, [roots[node] for node in independent_cards.values()])
    assert sum(map(len, independent.values())) == 2 * len(primary)
    for a, neighbors in independent.items():
        for b in neighbors:
            assert pair(backward[a], backward[b]) in primary
    return primary, rounds
