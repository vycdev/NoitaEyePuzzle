"""Hall certificates for Noita glyph sightings in a reset-prefix tree."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations


@dataclass
class Trie:
    # Edge IDs equal child IDs. Node 0 is the empty prefix.
    children: list
    representatives: list


def trie(cipher):
    tree = Trie([{}], [None])
    for body, row in enumerate(cipher):
        node = 0
        for depth, glyph in enumerate(row):
            if glyph not in tree.children[node]:
                tree.children[node][glyph] = len(tree.children)
                tree.children.append({})
                tree.representatives.append((body, depth))
            node = tree.children[node][glyph]
    return tree


def sightings(tree, ancestor, cutoff):
    """One outgoing observation per glyph and before-emission state."""
    queue = [(ancestor, ())]
    by_glyph = defaultdict(list)
    for node, path in queue:
        for glyph, child in tree.children[node].items():
            by_glyph[glyph].append((child, path))
            if len(path) < cutoff:
                queue.append((child, (*path, child)))
    return by_glyph


def match(domains):
    """Augment to a maximum matching, then extract a Hall subset."""
    owner = {}

    def augment(glyph, seen):
        for site in sorted(domains[glyph]):
            if site in seen:
                continue
            seen.add(site)
            if site not in owner or augment(owner[site], seen):
                owner[site] = glyph
                return True
        return False

    for glyph in sorted(domains):
        augment(glyph, set())
    unmatched = sorted(domains.keys() - set(owner.values()))
    subset, neighbors = set(unmatched), set()
    for glyph in unmatched:
        for site in domains[glyph]:
            if site in neighbors:
                continue
            neighbors.add(site)
            other = owner[site]
            if other not in subset:
                subset.add(other)
                unmatched.append(other)
    return dict(pairs=sorted([glyph, site] for site, glyph in owner.items()),
                subset=sorted(subset), neighbors=sorted(neighbors),
                deficit=len(subset) - len(neighbors))


def solve(cipher, n, readers, cutoff):
    tree = trie(cipher)
    domains_by_distance = [{(site + d) % n for site in readers} for d in range(cutoff + 1)]
    proofs = []
    for ancestor in range(len(tree.children)):
        groups = sightings(tree, ancestor, cutoff)
        domains = {g: set.intersection(*(domains_by_distance[len(path)] for _, path in group))
                   for g, group in groups.items()}
        proofs.append(dict(
            **match({g: slots for g, slots in domains.items() if slots}),
            empty=sorted(g for g, slots in domains.items() if not slots),
        ))
    winner = max(range(len(proofs)), key=lambda node: proofs[node]["deficit"])
    return proofs, winner


def raw_prefixes(cipher):
    """Reconstruct raw prefix IDs and earliest observations from body/depth coordinates."""
    ids = {(): 0}
    outgoing = []
    for body, row in enumerate(cipher):
        for depth, glyph in enumerate(row):
            child = tuple(row[:depth + 1])
            if child not in ids:
                ids[child] = len(ids)
                outgoing.append((child[:-1], glyph, body, depth))
    return ids, outgoing


def check_matching(domains, proof):
    """A legal matching and a Hall subset certify opposite bounds on its size."""
    pairs, subset, neighbors = proof["pairs"], proof["subset"], proof["neighbors"]
    assert len(pairs) == len({g for g, _ in pairs}) == len({s for _, s in pairs})
    assert all(g in domains and s in domains[g] for g, s in pairs)
    assert len(set(subset)) == len(subset) and set(subset) <= domains.keys()
    assert set(neighbors) == set().union(*(domains[g] for g in subset))
    assert len(neighbors) == len(set(neighbors))
    assert proof["deficit"] == len(subset) - len(neighbors) == len(domains) - len(pairs)
    assert (not subset and not neighbors) or proof["deficit"] > 0


@dataclass
class Physical:
    # Replayed using forward, old-site-to-new-site transport.
    sites: dict
    touches: dict


def verify(cipher, n, readers, cutoff, proofs, winner, physical=None):
    """Rebuild all domains and guards from raw prefixes, without the optimized trie."""
    ids, outgoing = raw_prefixes(cipher)
    assert len(proofs) == len(ids)
    prefixes = list(ids)
    groups = [defaultdict(list) for _ in ids]
    for prefix, glyph, body, depth in outgoing:
        # Walking upward from a raw occurrence is independent of the downward scan.
        first = max(0, depth - cutoff)
        path = [ids[prefix[:i]] for i in range(first + 1, depth + 1)]
        for distance in range(depth - first + 1):
            ancestor = ids[prefix[:depth - distance]]
            guard = path[len(path) - distance:]
            groups[ancestor][glyph].append((body, depth, guard))
    shifted = [{site for site in range(n) if (site - d) % n in readers}
               for d in range(cutoff + 1)]
    extent = dict(ancestors=len(ids), unique_sightings=len(outgoing), sighting_uses=0,
                  positive_ancestors=0, empty_domains=0, max_empty_at_ancestor=0,
                  true_cuts_checked=0, true_empty_checked=0, true_paths_checked=0)
    best, limit = None, -1
    if physical is not None:
        assert set(physical.sites) == set(ids)
        assert set(physical.touches) == set(range(1, len(ids)))
    for node, (sight_group, proof) in enumerate(zip(groups, proofs, strict=True)):
        domains, guards = {}, {}
        for glyph, observations in sight_group.items():
            allowed = set(range(n))
            edges = set()
            for body, depth, path in observations:
                assert cipher[body][depth] == glyph
                allowed &= shifted[len(path)]
                edges.update(path)
                if physical is not None:
                    pre = tuple(cipher[body][:depth])
                    site = physical.sites[pre][glyph]
                    assert site in readers
                    expected = (physical.sites[prefixes[node]][glyph] - len(path)) % n
                    assert site == expected or any(glyph in physical.touches[e] for e in path)
                    extent["true_paths_checked"] += 1
            domains[glyph] = allowed
            guards[glyph] = edges
            extent["sighting_uses"] += len(observations)
        empty = sorted(g for g, allowed in domains.items() if not allowed)
        assert empty == proof["empty"]
        extent["empty_domains"] += len(empty)
        extent["max_empty_at_ancestor"] = max(extent["max_empty_at_ancestor"], len(empty))
        check_matching({g: slots for g, slots in domains.items() if slots}, proof)
        deficit = proof["deficit"]
        subset = proof["subset"]
        truth = None
        if physical is not None:
            truth = [[g, sorted(e for e in guards[g] if g in physical.touches[e])] for g in subset]
            assert sum(bool(edges) for _, edges in truth) >= deficit
            for g in empty:
                assert any(g in physical.touches[e] for e in guards[g])
            extent["true_cuts_checked"] += deficit > 0
            extent["true_empty_checked"] += len(empty)
        extent["positive_ancestors"] += deficit > 0
        if node == winner:
            best = dict(
                ancestor=node, ancestor_prefix=list(prefixes[node]), **proof,
                glyphs=[dict(glyph=g, domain=sorted(domains[g]), guard_edges=sorted(guards[g]),
                             sightings=sight_group[g]) for g in subset],
                physical_touch_edges=truth,
            )
        if deficit > limit:
            assert node <= winner
            limit = deficit
            first_best = node
    assert winner == first_best and best["deficit"] == limit
    assert all(d["deficit"] <= limit for d in proofs)
    return dict(**extent, score=limit, winning_certificate=best)


def tiny_graphs(check_clock):
    """Exhaust all nonempty-domain graphs on 3x4 and 4x3 vertices."""
    from itertools import product

    count = 0
    for left, right in ((3, 4), (4, 3)):
        options = [set(c) for k in range(1, right + 1) for c in combinations(range(right), k)]
        for rows in product(options, repeat=left):
            check_clock()
            domains = dict(enumerate(rows))

            def exhaustive(i, used):
                if i == left:
                    return 0
                return max([exhaustive(i + 1, used)] +
                           [1 + exhaustive(i + 1, used | {s}) for s in rows[i] - used])

            best = exhaustive(0, set())
            hall = max(k - len(set().union(*family)) for k in range(left + 1)
                       for family in combinations(rows, k))
            proof = match(domains)
            check_matching(domains, proof)
            assert len(proof["pairs"]) == best and proof["deficit"] == hall == left - best
            count += 1
    check_matching({}, match({}))
    return count + 1
