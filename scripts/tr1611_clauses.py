"""Letter-free card-touch clauses for a Noita practice ciphertext trie."""
from collections import defaultdict
from itertools import combinations


def scan(ciphertext, n, readers, cutoff):
    # Node 0 is the empty prefix. Every other node also names its incoming edge.
    parents, labels, depths, root_paths = [-1], [None], [0], [0]
    references, terminals = [None], {}
    children = {}
    seen = defaultdict(dict)
    for body, row in enumerate(ciphertext):
        parent = 0
        for t, glyph in enumerate(row):
            seen[glyph].setdefault(parent, (body, t))
            step = (parent, glyph)
            if step not in children:
                child = len(parents)
                children[step] = child
                parents.append(parent)
                labels.append(glyph)
                depths.append(t + 1)
                root_paths.append(root_paths[parent] | (1 << child))
                references.append((body, t))
            parent = children[step]
        terminals[body] = parent

    phases = [sum(1 << ((r + t) % n) for r in readers) for t in range(n)]
    pairs, triples = [], []
    for glyph, sightings in sorted(seen.items()):
        nodes = list(sightings)
        allowed = {v: phases[depths[v] % n] for v in nodes}
        compatible = defaultdict(dict)
        pair_masks = set()
        for a, b in combinations(nodes, 2):
            edges = root_paths[a] ^ root_paths[b]
            if edges.bit_count() > cutoff:
                continue
            if allowed[a] & allowed[b]:
                compatible[a][b] = edges
            else:
                pair_masks.add(edges)
                pairs.append((glyph, (a, b), edges, False))

        for a in nodes:
            for b, ab in compatible[a].items():
                for c, bc in compatible[b].items():
                    if c not in compatible[a] or allowed[a] & allowed[b] & allowed[c]:
                        continue
                    edges = ab | bc
                    if edges.bit_count() <= cutoff:
                        subsumed = any(pair & edges == pair for pair in pair_masks)
                        triples.append((glyph, (a, b, c), edges, subsumed))

    return dict(parents=parents, labels=labels, depths=depths, references=references,
                terminals=terminals, seen=seen, pairs=pairs, triples=triples)


def edge_ids(bits):
    while bits:
        lowest = bits & -bits
        yield lowest.bit_length() - 1
        bits ^= lowest


def summarize(result):
    pairs, triples = result["pairs"], result["triples"]
    strict = [clause for clause in triples if not clause[3]]
    return dict(nodes=len(result["parents"]), pair_glyphs=len({c[0] for c in pairs}),
                pairs=len(pairs), triples=len(triples), subsumed=len(triples)-len(strict),
                strict_triples=len(strict), primary=len({c[0] for c in strict}),
                new_disjunctions=len({(c[0], c[2]) for c in strict}))


def export(result, clause):
    glyph, nodes, mask, subsumed = clause
    return dict(glyph=glyph, observations=[
        dict(node=v, body=result["seen"][glyph][v][0], depth=result["depths"][v]) for v in nodes],
        edges=list(edge_ids(mask)), subsumed_by_pair=subsumed)


def export_packet(result):
    nodes = enumerate(zip(result["parents"], result["labels"], result["references"], strict=True))
    return dict(edges=[dict(id=i, parent=p, emitted=g, body=ref[0], depth=ref[1])
                       for i, (p, g, ref) in nodes if i],
                pairs=[export(result, clause) for clause in result["pairs"]],
                triples=[export(result, clause) for clause in result["triples"]])


def pack_width(result):
    # Every chosen requirement uses only edges in its bag. Distinct glyphs
    # charge distinct incidences even if their witness edges are identical.
    clauses = sorted(result["pairs"] + [c for c in result["triples"] if not c[3]],
                     key=lambda c: (c[2].bit_count(), c[2], c[0], c[1]))
    candidates = sorted({c[2] for c in clauses}, key=lambda mask: (mask.bit_count(), mask))
    best, best_rank = None, (0, 0, 0)
    for bag in candidates:
        matched = {}
        for clause in clauses:
            glyph, _, mask, _ = clause
            if mask & bag == mask and glyph not in matched:
                matched[glyph] = clause
        k, m = len(matched), bag.bit_count()
        bound = (k + m - 1) // m
        rank = bound, k, -m
        if rank > best_rank:
            best_rank = rank
            best = dict(bound=bound, glyphs=k, edge_count=m, edges=list(edge_ids(bag)),
                        clauses=[export(result, c) for c in matched.values()])
    return best


def oracle(ciphertext, n, readers, cutoff):
    """Independent set/tuple implementation; an edge is the full child prefix."""
    sightings = defaultdict(set)
    for row in ciphertext:
        for t, glyph in enumerate(row):
            sightings[glyph].add(tuple(row[:t]))

    def path(a, b):
        a_edges = {a[:i] for i in range(1, len(a)+1)}
        b_edges = {b[:i] for i in range(1, len(b)+1)}
        return a_edges ^ b_edges

    result = set()
    for glyph, histories in sightings.items():
        histories = sorted(histories)
        phase = {h: {(r + len(h)) % n for r in readers} for h in histories}
        pairs = []
        for a, b in combinations(histories, 2):
            if phase[a].isdisjoint(phase[b]):
                edges = path(a, b)
                if len(edges) <= cutoff:
                    pairs.append(edges)
                    result.add((glyph, (a, b), frozenset(edges), False))
        for a, b, c in combinations(histories, 3):
            domains = [phase[a], phase[b], phase[c]]
            if any(x.isdisjoint(y) for x, y in combinations(domains, 2)):
                continue
            if set.intersection(*domains):
                continue
            edges = path(a, b) | path(a, c) | path(b, c)
            if len(edges) <= cutoff:
                result.add((glyph, (a, b, c), frozenset(edges), any(p <= edges for p in pairs)))
    return result


def signatures(result):
    histories = [()]
    for parent, glyph in zip(result["parents"][1:], result["labels"][1:], strict=True):
        histories.append(histories[parent] + (glyph,))
    return {(g, tuple(sorted(histories[v] for v in nodes)),
             frozenset(histories[e] for e in edge_ids(mask)), subsumed)
            for g, nodes, mask, subsumed in result["pairs"] + result["triples"]}
