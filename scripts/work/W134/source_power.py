"""Audit the two quoted sources' prediction power and the split-copy obstruction."""

import json
import time
from collections import Counter
from itertools import product

from framing import atlas_windows, eye_bodies, passages
from paired_crib import source_pair, tag_oracle, tagged, write_receipt


def pattern(items):
    classes = {}
    return tuple(classes.setdefault(item, len(classes)) for item in items)


def mismatch(left, right, start=0):
    assert len(left) == len(right)
    return next(((j, i) for i in range(start, len(left)) for j in range(start, i)
                 if (left[j] == left[i]) != (right[j] == right[i])), ())


def prediction_check(actual_types, alternative, width, boundary):
    actual = actual_types[:width]
    alternative = alternative[:width]
    glyphs = pattern(actual)
    known = {actual[i]: glyphs[i] for i in range(2, boundary)}
    other_legal = not mismatch(actual[:boundary], alternative[:boundary], 2)
    other = {alternative[i]: glyphs[i] for i in range(2, boundary)} if other_legal else {}
    forced = tuple((i, known[actual[i]]) for i in range(boundary, width) if actual[i] in known)
    changes = [(i, glyph, other[alternative[i]]) for i, glyph in forced
               if alternative[i] in other and other[alternative[i]] != glyph]
    # Direct name binding via first source occurrence, independent of the maps above.
    for i in range(boundary, width):
        anchors = [j for j in range(2, boundary) if actual[i] == actual[j]]
        other_anchors = [j for j in range(2, boundary) if alternative[i] == alternative[j]]
        assert bool(anchors) == ((i, glyphs[i]) in forced)
        if anchors:
            assert all(glyphs[j] == glyphs[i] for j in anchors)
        if other_legal and anchors and other_anchors:
            assert ((i, glyphs[i], glyphs[other_anchors[0]]) in changes) == (
                glyphs[anchors[0]] != glyphs[other_anchors[0]])
    return {"width": width, "boundary": boundary, "true_forced_positions": [i for i, _ in forced],
            "competing_chart_training_legal": other_legal,
            "prediction_differences": changes, "qualified": len(forced) >= 3 and bool(changes)}


def all_partitions(width):
    current = [(0,)]
    while len(current[0]) < width:
        current = [prior + (new,) for prior in current for new in range(max(prior) + 2)]
    return current


def bind(types, glyphs):
    forward, inverse = {}, {}
    for t, g in zip(types, glyphs):
        if forward.setdefault(t, g) != g or inverse.setdefault(g, t) != t:
            return None
    return forward


def finite_check():
    partitions = all_partitions(6)
    assert len(partitions) == 203 and len(set(partitions)) == 203
    # For exact split fits, the observed pattern is forced to be type law A's pattern.
    # Give the second leg an independent reversed relabelling of that same pattern.
    exact_split = changed_equal_forecasts = 0
    for a, b in product(partitions, repeat=2):
        left, right = tuple(3 * p + 1 for p in a), tuple(29 - 4 * p for p in a)
        split = bind(a, left) is not None and bind(b, right) is not None
        assert split == (a == b)
        if split:
            exact_split += 1
            assert bind(a, right) is not None and bind(b, left) is not None
            for boundary in range(1, len(a)):
                chart_a, chart_b = bind(a[:boundary], left[:boundary]), bind(b[:boundary], left[:boundary])
                for i in range(boundary, len(a)):
                    a_pred, b_pred = chart_a.get(a[i]), chart_b.get(b[i])
                    assert a_pred == b_pred
                    changed_equal_forecasts += a_pred is not None
    return {"canonical_partitions": len(partitions), "partition_pairs": len(partitions) ** 2,
            "exact_split_but_both_intact_also_exact": exact_split,
            "identically_forced_forecasts_checked": changed_equal_forecasts}


def main():
    start = time.monotonic()
    sources = source_pair()
    widths = range(27, len(sources["A"]) + 1)
    histories = [a + b for a, b in product("ABC", repeat=2)]
    types = {v: {h: tagged(h + source)[2:] for h in histories} for v, source in sources.items()}
    for v, variants in types.items():
        for history, tokens in variants.items():
            independent = tag_oracle(sources[v], history)
            assert tokens == independent
            chart = {t: 83 - i for i, t in enumerate(sorted(set(tokens)))}
            reencoded = tuple(chart[t] for t in independent)
            assert pattern(tokens) == pattern(reencoded)
            assert pattern(tokens[2:]) == pattern(reencoded[2:])

    representative = {v: variants["AA"] for v, variants in types.items()}
    boundary_census = {}
    for v, tokens in representative.items():
        other = representative["B" if v == "A" else "A"]
        boundary_census[v] = [prediction_check(tokens, other, width, boundary)
                              for width in widths for boundary in range(3, width)]
    outcomes = []
    for width in widths:
        for v, u in product(sources, repeat=2):
            counts = Counter()
            for h, k in product(histories, repeat=2):
                left, right = types[v][h][:width], types[u][k][:width]
                full = pattern(left) == pattern(right)
                interior = pattern(left[2:]) == pattern(right[2:])
                assert full == (not mismatch(left, right))
                assert interior == (not mismatch(left, right, 2))
                counts["full_equal"] += full
                counts["restricted_equal"] += interior
                counts["no_doubles_either_leg"] += all(a != b for leg in (left, right)
                                                      for a, b in zip(leg, leg[1:]))
            outcomes.append({"width": width, "assignment": v + u, "history_pairs": len(histories)**2,
                             **counts})
    a, b = representative.values()
    first = mismatch(a, b, 2)
    hashes = {}
    atlas = passages(hashes)
    windows = atlas_windows(eye_bodies(hashes), atlas)
    for left, right in windows.values():
        assert pattern(left[2:]) == pattern(right[2:])
    result = {
        "inputs_sha256": hashes,
        "atlas_pairs_equal_on_restricted_positions": len(atlas),
        "first_split_partition_difference": {"indices": first, "A": [(i, a[i]) for i in first],
                                             "B": [(i, b[i]) for i in first]},
        "first_training_mismatch_at_24": mismatch(a[:24], b[:24], 2),
        "intrinsic_adjacent_equal_types": {v: [i for i in range(2, len(t) - 1) if t[i] == t[i + 1]]
                                           for v, t in representative.items()},
        "boundary_census": boundary_census,
        "history_census": outcomes,
        "finite_check": finite_check(),
        "runtime_seconds": round(time.monotonic() - start, 6),
    }
    write_receipt("source_power.json", result)
    print(json.dumps({k: v for k, v in result.items() if k not in ("boundary_census", "history_census", "inputs_sha256")}))


if __name__ == "__main__":
    main()
