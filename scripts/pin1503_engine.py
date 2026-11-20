"""Enumerate synthetic puzzle texts under exact, scattered letter pins."""
from dataclasses import replace
from functools import partial
from pathlib import Path
import sys

import numpy as np

from hy1497_case import load_case
from hy1497_formula import awake, members
from hy1497_io import read
from hy1497_packets import legal_row
from hy1497_paths import add_prefix_paths, reachability
from hy1497_pool import MeteredFormula, solve
from hy1497_transport import CompactPool


def constrain(case, pins):
    crib = [line.copy() for line in case.crib]
    seen = set()
    for message, position, letter in pins:
        assert 0 <= message < len(crib) and 0 <= position < len(crib[message])
        assert crib[message][position] is None and 0 <= letter < case.a
        assert (message, position) not in seen
        seen.add((message, position))
        crib[message][position] = letter
    return replace(case, crib=crib)


def prune(original, pinned, root):
    """Propagate card positions along pinned moves, leaving gaps unlinked."""
    if root["status"] != "ROOT_COMPLETE":
        return root
    n, a = original.n, original.a
    native = root["root_domains"]
    prefixes = {(): 0}
    paths = {(): 0}
    edges, anchors = {}, set()
    for cipher, before, after in zip(original.ciphertext, original.crib, pinned.crib, strict=True):
        end = before.index(None) if None in before else len(before)
        path = ()
        for i, (glyph, letter) in enumerate(zip(cipher, after, strict=True)):
            node = paths.setdefault(path, len(paths))
            if i < max(1, end):
                prefixes.setdefault(path, len(prefixes))
            if letter is not None:
                anchors.add((node, glyph, original.readers[letter]))
                if i + 1 < len(cipher):
                    child = paths.setdefault(path + (glyph,), len(paths))
                    if child in edges and edges[child] != (node, child, letter):
                        return dict(status="UNSAT")
                    edges[child] = (node, child, letter)
            path += (glyph,)
    assert len(native) == (a + len(prefixes)) * n
    positions = np.ones((len(paths), n, n), dtype=np.bool_)
    arcs = np.zeros((a, n, n), dtype=np.bool_)
    slots = np.arange(n)
    for letter in range(a):
        for new, mask in enumerate(native[letter*n:(letter+1)*n]):
            arcs[letter, list(members(mask)), new] = True
    for path, index in prefixes.items():
        for slot, mask in enumerate(native[(a+index)*n:(a+index+1)*n]):
            positions[paths[path], :, slot] = [bool(mask & (1 << glyph)) for glyph in range(n)]
    for node, glyph, slot in anchors:
        positions[node, glyph] &= slots == slot
        positions[node, :, slot] &= slots == glyph
    positions, arcs, _ = reachability(positions, arcs, edges)
    if (not positions.any(axis=1).all() or not positions.any(axis=2).all()
            or not arcs.any(axis=1).all() or not arcs.any(axis=2).all()):
        return dict(status="UNSAT")
    masks = 1 << np.arange(n, dtype=np.uint64)
    move_masks = (arcs.transpose(0, 2, 1) @ masks).ravel().tolist()
    for letter in range(a):
        row_masks = move_masks[letter*n:(letter+1)*n]
        if all(mask.bit_count() == 1 for mask in row_masks):
            row = [(mask.bit_length() - 2) % n for mask in row_masks]
            if not legal_row(row, letter, original.readers, n):
                return dict(status="UNSAT")
    prefix_masks = (positions[[paths[path] for path in prefixes]].transpose(0, 2, 1) @ masks).ravel().tolist()
    return dict(status="ROOT_COMPLETE", root_domains=move_masks + prefix_masks)


def build(solver, case, root, pins):
    pinned = constrain(case, pins)
    root = prune(case, pinned, root)
    model = CompactPool(MeteredFormula(solver), case, root, 0)
    if model.names is None:
        return model
    # Add stock prefix constraints before introducing the scattered pins.
    for path, crib in zip(model.paths, case.crib, strict=True):
        end = crib.index(None) if None in crib else len(crib)
        model.extend(path, end)
    add_prefix_paths(model, root)
    for message, position, letter in pins:
        edge = model.paths[message][position + 1]
        if model.known.setdefault(edge, letter) != letter:
            model.formula.add()
            continue
        if edge not in model.letters:
            model.late_known.add(edge)
    # The stock interior-crib emitter adds a unit and a read observation;
    # fixed-letter transport then carries its effect across each free gap.
    model.case = pinned
    model.prepare("A")
    return model


def enumerate_texts(case, root, pins, output, cap, limit, invoked):
    solve(case, root, output, invoked + cap, limit, awake(), invoked, "adaptive",
          builder=partial(build, pins=pins),
          metadata=dict(arm="pinned", engine="1497 compact E+P, all paths eager", pins=len(pins)))


if __name__ == "__main__":
    packet, root, pins, output, cap, limit, invoked = sys.argv[1:]
    enumerate_texts(load_case(packet), read(root), read(pins), Path(output),
                    float(cap), int(limit), float(invoked))
