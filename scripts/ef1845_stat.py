"""Length-sensitive development scores for the Noita closing-field test."""

import numpy as np

from ef1844_stat import ANCHORS, DRAW_COUNT, PAIRS, SHIFTS, nominal, suffix


CANDIDATES = ("joint_rarity", "length_sixth", "length_fourth_equalities")


def pair_grids(packet, anchor):
    """Compute exact (length, equalities) for every pair of independent shifts."""
    size = max(map(len, packet)) + 1
    assert size <= 240 and min(map(len, packet)) > max(SHIFTS) + anchor
    shifts = (0, *SHIFTS)
    codes = np.empty((len(packet), len(shifts), size), dtype=np.uint8)
    equalities = np.zeros(codes.shape, dtype=np.int32)
    for i, body in enumerate(packet):
        codes[i].fill(240 + i)
        for row, shift in enumerate(shifts):
            first, count = {}, {}
            end = len(body) - anchor - shift
            for p, glyph in enumerate(reversed(body[:end])):
                codes[i, row, p] = first.setdefault(glyph, p)
                seen = count.get(glyph, 0)
                equalities[i, row, p + 1] = equalities[i, row, p] + seen
                count[glyph] = seen + 1
    for i, j in PAIRS:
        lengths = (codes[i, :, None] != codes[j, None, :]).argmax(axis=-1)
        e = equalities[i, np.arange(len(shifts))[:, None], lengths]
        yield lengths, e


def joint_exceedances(lengths, equalities):
    """Count shifted pairs at least as long and at least as repeat-rich."""
    counts = np.zeros((int(lengths.max()) + 1, int(equalities.max()) + 1), dtype=np.int32)
    np.add.at(counts, (lengths[1:, 1:], equalities[1:, 1:]), 1)
    upper = counts[::-1, ::-1].cumsum(axis=0).cumsum(axis=1)[::-1, ::-1]
    return upper[lengths, equalities]


def weights(name, lengths, equalities, tail_counts):
    if name == "joint_rarity":
        total = len(SHIFTS) ** 2
        return np.rint(-100 * np.log((1 + tail_counts) / (1 + total))).astype(np.int64)
    if name == "length_sixth":
        return lengths.astype(np.int64) ** 6
    assert name == "length_fourth_equalities"
    return lengths.astype(np.int64) ** 4 * (1 + equalities)


def summarize(packet, offsets, candidates, *, audit=False, retain_pairs=False):
    """Return global max-anchor tails and optional pair-level evidence."""
    shifted = {name: np.zeros((len(ANCHORS), len(offsets)), dtype=np.int64)
               for name in candidates}
    pair_weights = {name: [[], []] for name in candidates}
    pair_exceedances = [[], []]
    details = nominal(packet)
    indexes = offsets - 1
    for a in ANCHORS:
        for pair_index, ((i, j), (lengths, equalities)) in enumerate(
                zip(PAIRS, pair_grids(packet, a), strict=True)):
            assert (lengths[0, 0], equalities[0, 0]) == details[a][pair_index][:2]
            tails = joint_exceedances(lengths, equalities)
            pair_exceedances[a].append(int(tails[0, 0]))
            if audit:
                for d, f in ((0, 0), (2, 9), (5, 30), (30, 2), (14, 14)):
                    left = packet[i][:len(packet[i]) - a - d]
                    right = packet[j][:len(packet[j]) - a - f]
                    r, s = (0 if v == 0 else v - 1 for v in (d, f))
                    x, y = suffix(left, right)[:2]
                    assert (x, y) == (lengths[r, s], equalities[r, s])
                    assert tails[r, s] == np.count_nonzero(
                        (lengths[1:, 1:] >= x) & (equalities[1:, 1:] >= y))
            for name, null in shifted.items():
                grid = weights(name, lengths, equalities, tails)
                pair_weights[name][a].append(int(grid[0, 0]))
                null[a] += grid[indexes[:, i], indexes[:, j]]

    out = {}
    for name, null in shifted.items():
        observed = list(map(sum, pair_weights[name]))
        scan = null.max(axis=0)
        score = max(observed)
        exceedances = int(np.count_nonzero(scan >= score))
        summary = dict(
            score=score, exceedances=exceedances, tail=(1 + exceedances) / (1 + DRAW_COUNT),
            shifted_q90=int(np.partition(scan, 8999)[8999]), anchor_scores=observed,
            anchor_exceedances=[int(np.count_nonzero(v >= o))
                                for v, o in zip(null, observed, strict=True)],
            anchor_max_adjusted_exceedances=[int(np.count_nonzero(scan >= o)) for o in observed],
        )
        if retain_pairs:
            summary["pair_weights"] = pair_weights[name]
            summary["pair_joint_exceedances"] = pair_exceedances
        out[name] = summary
    return out
