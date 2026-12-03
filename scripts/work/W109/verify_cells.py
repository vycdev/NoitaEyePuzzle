"""Independent raw-row replays of the W076 and W077 certificates."""

from hashlib import sha256
from itertools import combinations
import json

from common import ORDER


def replay_differences(rows, report):
    names = ("d_to_y", "y_to_d", "z_to_d")
    witnesses = {kind: set() for kind in names}
    bad_keys = {kind: set() for kind in names}
    for (i, (x, b, y)), (j, (xx, bb, yy)) in combinations(enumerate(rows), 2):
        sx, sb, sy = (xx - x) % ORDER, (bb - b) % ORDER, (yy - y) % ORDER
        same_d, same_y, same_z = sx == sb, sx == sy, sy == sb
        if sum((same_d, same_y, same_z)) == 1:
            kind, key = next(
                (kind, key) for kind, same, key in
                zip(names, (same_d, same_y, same_z), (b - x, y - x, y - b)) if same
            )
            witnesses[kind].add((i, j))
            bad_keys[kind].add(key % ORDER)
    for kind in names:
        assert len(bad_keys[kind]) == report[kind]["count"]
        pair = report[kind]["first_pair"]
        if not witnesses[kind]:
            assert pair is None
        else:
            assert any([list(rows[i]), list(rows[j])] == pair for i, j in witnesses[kind])
    return set.union(*witnesses.values())


def replay_latin(rows, report):
    conflicts = [set(), set(), set()]
    for left, right in combinations(rows, 2):
        same = tuple(a == b for a, b in zip(left, right))
        if sum(same) == 2:
            index = (2, 1, 0).index(same.index(False))
            conflicts[index].add(tuple(value for value, equal in zip(left, same) if equal))
    assert [len(keys) for keys in conflicts] == report["conflict_keys"]
    for index, pair in enumerate(report["first"]):
        if not conflicts[index]:
            assert pair is None
        else:
            left, right = (rows[i] for i in pair)
            kept = tuple(i for i in range(3) if i != (2, 1, 0)[index])
            assert tuple(left[i] for i in kept) in conflicts[index]
            assert all(left[i] == right[i] for i in kept)
            assert left != right
    return not any(conflicts)


def replay_squares(rows, report):
    # Read a path by inverting the observed base column at each intermediate glyph.
    forward = {(x, b): y for x, b, y in rows}
    backward = {(b, y): x for x, b, y in rows}
    letters = sorted({b for _, b, _ in rows})
    starts = {c: sorted(y for b, y in backward if b == c) for c in letters}
    defined = 0
    witnesses = []
    for c in letters:
        for b, d in combinations([letter for letter in letters if letter != c], 2):
            for y in starts[c]:
                x = backward[c, y]
                via_b, via_d = forward.get((x, b)), forward.get((x, d))
                xb, xd = backward.get((c, via_b)), backward.get((c, via_d))
                ybd, ydb = forward.get((xb, d)), forward.get((xd, b))
                if ybd is not None and ydb is not None:
                    defined += 1
                    if ybd != ydb:
                        witness = (c, b, d, y, x, xb, xd, via_b, via_d, ybd, ydb)
                        cells = {(x, c), (x, b), (x, d), (xb, c), (xb, d), (xd, c), (xd, b)}
                        assert len(cells) == 7 and cells <= forward.keys()
                        witnesses.append(witness)
    fingerprint = sha256()
    for witness in witnesses:
        fingerprint.update((json.dumps(witness, separators=(",", ":")) + "\n").encode())
    assert defined == report["defined"] and len(witnesses) == report["failures"]
    assert fingerprint.hexdigest() == report["digest"]
    assert (list(witnesses[0]) if witnesses else None) == report["first"]
    return len(witnesses)


def repair_oracle(rows, menu):
    """Exhaust substitutions using leave-one-out value sets for the three projections."""
    recovered = []
    for index, (s, old, t) in enumerate(rows):
        domains = [set(), set(), set()]
        for j, (x, b, y) in enumerate(rows):
            if j != index:
                d, a, z = (b - x) % ORDER, (y - x) % ORDER, (y - b) % ORDER
                for domain, pair in zip(domains, ((d, a), (a, d), (z, d))):
                    domain.add(pair)
        # Without the omitted row, each projection must already be a function.
        maps = [dict(domain) for domain in domains]
        if any(len(domain) != len(mapping) for domain, mapping in zip(domains, maps)):
            continue
        a = (t - s) % ORDER
        for b in menu:
            if b != old:
                d, z = (b - s) % ORDER, (t - b) % ORDER
                if all(mapping.get(key, value) == value
                       for mapping, (key, value) in zip(maps, ((d, a), (a, d), (z, d)))):
                    recovered.append((index, b))
    return recovered
