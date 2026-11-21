"""Redundant card-position clauses anchored by the supplied opening reads."""
from collections import defaultdict

import numpy as np

from cs1464_engine import opening_length
from sc1409_replay_sat import FALSE, TRUE

ROUNDS = 12
NEAR = 4
NARROW = 5


def prefix_graph(pool, masks):
    """Map native plaintext-trie masks to the same known ciphertext paths."""
    nodes = {(): 0}
    edges = {}
    anchors = set()
    focus = defaultdict(set)
    short = set()
    for crib, glyphs, path in zip(pool.case.crib, pool.case.ciphertext, pool.paths, strict=True):
        end = opening_length(crib)
        for i in range(end):
            node = nodes[path[i]]
            glyph = glyphs[i]
            anchors.add((node, glyph, pool.readers[crib[i]]))
            if i + 1 < end:
                child = nodes.setdefault(path[i + 1], len(nodes))
                edges[child] = (node, child, crib[i])
                focus[child].update(glyphs[max(0, i - NEAR + 1):min(end, i + NEAR + 1)])
            if i + 2 < end and glyph == glyphs[i + 2]:
                short.add((path[i + 1], pool.readers[crib[i]], pool.readers[crib[i + 2]],
                           crib[i], crib[i + 1], glyph))
    assert len(masks) == len(nodes) * pool.n
    return nodes, edges, anchors, focus, short


def reachability(positions, arcs, edges):
    """Arc consistency in both directions until stable or the fixed round cap."""
    groups = defaultdict(list)
    for source, target, letter in edges.values():
        groups[letter].append((source, target))
    groups = {letter: np.asarray(pairs, dtype=np.intp).T for letter, pairs in groups.items()}
    passes = 0
    for _ in range(ROUNDS):
        next_positions = positions.copy()
        next_arcs = arcs.copy()
        for letter, (parents, children) in groups.items():
            before, after = positions[parents], positions[children]
            move = arcs[letter]
            np.logical_and.at(next_positions, children, before @ move)
            np.logical_and.at(next_positions, parents, after @ move.T)
            next_arcs[letter] &= (before.swapaxes(1, 2) @ after).all(axis=0)
        passes += 1
        if np.array_equal(next_positions, positions) and np.array_equal(next_arcs, arcs):
            break
        positions, arcs = next_positions, next_arcs
    return positions, arcs, passes


def positions_from_masks(masks, n):
    # The second axis is the glyph and the third is its possible deck slot.
    # A packed byte expansion preserves mask bits above 63 on wide decks.
    width = (n + 7) // 8
    packed = b"".join(mask.to_bytes(width, "little") for mask in masks)
    glyphs = np.unpackbits(np.frombuffer(packed, dtype=np.uint8).reshape(-1, width),
                          axis=1, count=n, bitorder="little")
    return glyphs.reshape(-1, n, n).swapaxes(1, 2).astype(np.bool_)


def add_prefix_paths(pool, root):
    if pool.names is None:
        return
    formula, n, a = pool.formula, pool.n, pool.a
    masks = root["root_domains"][a * n:]
    nodes, edges, anchors, focus, short = prefix_graph(pool, masks)
    paths = list(nodes)
    original = positions_from_masks(masks, n)
    positions = original.copy()
    for node, glyph, slot in anchors:
        positions[node, glyph] &= np.arange(n) == slot
        positions[node, :, slot] &= np.arange(n) == glyph
    original_arcs = np.zeros((a, n, n), dtype=np.bool_)
    for letter, move in enumerate(pool.moves):
        for old, choices in enumerate(move.forward):
            original_arcs[letter, old, list(choices)] = True
    positions, arcs, rounds = reachability(positions, original_arcs, edges)

    pool.topology.update(w4r_path_rounds=rounds, w4r_anchored_observations=len(anchors),
                         w4r_position_prunes=int((original & ~positions).sum()),
                         w4r_arc_prunes=int((original_arcs & ~arcs).sum()))
    if not positions.any(axis=2).all() or not arcs.any(axis=2).all():
        with formula.section("w4r_prefix_domains"):
            formula.add()
        return

    # For bit decks, share the exact glyph-at-slot literal across aliased decks.
    bit_literals = {}

    def at(node, glyph, slot):
        deck = pool.decks[paths[node]]
        if deck.permutation is not None:
            return deck.positions_for(glyph).get(slot, FALSE)
        bits = tuple(deck.bits(slot))
        key = (bits, glyph)
        if key not in bit_literals:
            terms = [bit if glyph >> k & 1 else -bit for k, bit in enumerate(bits)]
            if FALSE in terms:
                lit = FALSE
            else:
                terms = [term for term in terms if term != TRUE]
                if len(terms) <= 1:
                    lit = terms[0] if terms else TRUE
                else:
                    lit = formula.fresh()
                    for term in terms:
                        add(-lit, term)
                    add(lit, *(-term for term in terms))
            bit_literals[key] = lit
        return bit_literals[key]

    known_clauses = set()

    def add(*terms):
        clause = tuple(sorted(set(terms) - {FALSE}))
        if TRUE in clause or any(-lit in clause for lit in clause):
            return
        if clause not in known_clauses:
            known_clauses.add(clause)
            formula.add(*clause)

    with formula.section("w4r_prefix_domains"):
        for node, glyph, slot in np.argwhere(original & ~positions).tolist():
            add(-at(node, glyph, slot))
        for letter, old, new in np.argwhere(original_arcs & ~arcs).tolist():
            add(-pool.moves[letter].forward[old][new])

    count = 0
    with formula.section("w4r_prefix_links"):
        for source, target, letter in edges.values():
            if pool.constant_route[letter] is not None:
                continue
            move = pool.moves[letter]
            for glyph in sorted(focus[target]):
                before = np.flatnonzero(positions[source, glyph]).tolist()
                after = np.flatnonzero(positions[target, glyph]).tolist()
                if min(len(before), len(after)) > NARROW:
                    continue
                count += 1
                for forward in (True, False):
                    start, end = (source, target) if forward else (target, source)
                    here, there = (before, after) if forward else (after, before)
                    for slot in here:
                        origin = at(start, glyph, slot)
                        choices = []
                        for other in there:
                            old, new = (slot, other) if forward else (other, slot)
                            if arcs[letter, old, new]:
                                arc = move.forward[old][new]
                                choices.append(arc)
                                add(-origin, -arc, at(end, glyph, other))
                        add(-origin, *choices)
    pool.topology["w4r_glyph_links"] = count

    # A repeated read two moves apart fixes both endpoints. Each first arc
    # forces the unique second arc through the chosen intermediate position.
    with formula.section("w4r_prefix_two_step"):
        for mid_path, start, end, first, second, glyph in sorted(short):
            mid = nodes[mid_path]
            for slot in np.flatnonzero(positions[mid, glyph]).tolist():
                left = pool.moves[first].forward[start].get(slot, FALSE)
                right = pool.moves[second].inverse[end].get(slot, FALSE)
                add(-left, right)
                add(-right, left)
    pool.topology["w4r_two_step_anchors"] = len(short)
