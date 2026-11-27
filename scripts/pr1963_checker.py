"""Test neighboring-depth glyph disjointness at frozen Noita opening forks."""

from collections import defaultdict
from itertools import combinations, product

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
VARIANT = 'frame-stripped-body-clock-zero'


def frozen_forks(frame):
    """Build the branching nodes from lengths of common prefixes alone."""
    pair_depth = {(i, j): d for i, j, d in frame.forks}
    assert len(pair_depth) == len(frame.lengths) * (len(frame.lengths) - 1) // 2
    nodes = []
    for depth in sorted(set(pair_depth.values())):
        pending = set(range(len(frame.lengths)))
        while pending:
            first = min(pending)
            members = [first] + [j for j in sorted(pending - {first})
                                 if pair_depth[first, j] >= depth]
            pending.difference_update(members)
            children = []
            for i in members:
                child = next((group for group in children
                              if pair_depth[group[0], i] > depth), None)
                if child is None:
                    children.append([i])
                else:
                    child.append(i)
            if len(children) >= 2:
                assert all(frame.lengths[i] >= depth + 3 for i in members)
                assert all(pair_depth[i, j] > depth for child in children
                           for i, j in combinations(child, 2))
                assert all(pair_depth[min(i, j), max(i, j)] == depth
                           for left, right in combinations(children, 2)
                           for i, j in product(left, right))
                cross_per_pair = 2 * sum(len(a) * len(b) for a, b in combinations(children, 2))
                nodes.append(dict(depth=depth, children=children, members=members,
                                  cross_branch_pairs=2 * cross_per_pair,
                                  all_descendant_pairs=2 * len(members)**2))
    return nodes


def intersections(bodies, nodes):
    """Collect glyph sets and all supporting body pairs for each intersection."""
    matches = []
    for node in nodes:
        depth = node['depth']
        layers = []
        for clock in range(depth, depth + 3):
            by_glyph = defaultdict(list)
            for body in node['members']:
                by_glyph[bodies[body][clock]].append(body)
            layers.append(by_glyph)
        for offset, (early, late) in enumerate(zip(layers, layers[1:])):
            for glyph in early.keys() & late.keys():
                for left, right in product(early[glyph], late[glyph]):
                    matches.append((depth, node['members'][0], offset, glyph, left, right))
    return sorted(matches)


def reference(bodies):
    """Discover the branching prefixes from the sheet and compare cells literally."""
    by_prefix = defaultdict(list)
    for i, body in enumerate(bodies):
        for depth in range(len(body)):
            by_prefix[tuple(body[:depth])].append(i)
    matches = []
    geometry = []
    for prefix, members in by_prefix.items():
        depth = len(prefix)
        if len({bodies[i][depth] for i in members}) < 2:
            continue
        children = {}
        for i in members:
            children.setdefault(bodies[i][depth], []).append(i)
        geometry.append((depth, list(children.values())))
        cross = 0
        for offset in (0, 1):
            t = depth + offset
            for i in members:
                for j in members:
                    cross += bodies[i][depth] != bodies[j][depth]
                    if bodies[i][t] == bodies[j][t + 1]:
                        matches.append((depth, members[0], offset, bodies[i][t], i, j))
        assert cross == 2 * (len(members)**2 - sum(len(g)**2 for g in children.values()))
    return sorted(geometry), sorted(matches)


def describe(nodes, matches):
    by_node = defaultdict(list)
    for depth, first, offset, glyph, i, j in matches:
        by_node[depth, first].append((offset, glyph, i, j))
    violations = []
    for node in nodes:
        depth = node['depth']
        pairs = by_node[depth, node['members'][0]]
        if not pairs:
            continue
        children = {i: branch for branch, group in enumerate(node['children']) for i in group}
        observed = []
        for offset in (0, 1):
            witnesses = [(g, i, j) for k, g, i, j in pairs if k == offset]
            if witnesses:
                observed.append(dict(
                    depths=[depth + offset + 1, depth + offset + 2],
                    body_clocks=[depth + offset, depth + offset + 1],
                    glyph_labels=sorted({g for g, _, _ in witnesses}),
                    witnesses=[dict(glyph=g, earlier=NAMES[i], later=NAMES[j],
                                    cross_branch=children[i] != children[j])
                               for g, i, j in witnesses]))
        # Fixing R alone protects the first pair. For the second pair a
        # repeated glyph on the late side requires space at that child's fork edge.
        late_children = {children[j] for offset, _, _, j in pairs if offset == 1}
        violations.append(dict(prefix_depth=depth, children=[[NAMES[i] for i in group]
                               for group in node['children']], overlapping_layers=observed,
                               excludes_outside_R_only=any(k == 0 for k, *_ in pairs)
                               or len(late_children) > 1))
    return violations
