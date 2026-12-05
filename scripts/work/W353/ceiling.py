"""Exact masked exposure bounds across all widths and arbitrary two-cell holdouts."""

import time
from collections import Counter, defaultdict
from itertools import combinations, product

from audit import allowed, read_physical
from screen import RESULTS, free_runs, write_json


def enumerate_by_width(tapes, starts_by_width):
    broad, sealed = set(), set()
    opportunities = {}
    for w, menus in starts_by_width.items():
        by_panel = []
        shape_windows, forced_windows = [], []
        for tape, menu in zip(tapes, menus):
            keyed = defaultdict(list)
            for i in menu:
                word = tape[i:i + w]
                if w - len(set(word)) < 4:
                    continue
                seen = {}
                partition = tuple(seen.setdefault(x, len(seen)) for x in word)
                forced = word[-2] in word[:-2] and word[-1] in word[:-2]
                keyed[partition].append((i, forced))
            by_panel.append(keyed)
            shape_windows.append(sum(map(len, keyed.values())))
            forced_windows.append(sum(forced for group in keyed.values() for _, forced in group))
        opportunities[w] = {"start_pairs": sum(len(a) * len(b) for a, b in combinations(menus, 2)),
                            "repeat4_windows": shape_windows, "sealed_windows": forced_windows}
        for a, b in combinations(range(len(tapes)), 2):
            left, right = by_panel[a], by_panel[b]
            for key in left.keys() & right.keys():
                for (i, force_i), (j, force_j) in product(left[key], right[key]):
                    assert force_i == force_j
                    broad.add((a, i, b, j, w))
                    if force_i:
                        sealed.add((a, i, b, j, w))
    return broad, sealed, opportunities


def extend_offsets(tapes, runs):
    """Walk offsets until the first bad arrow, promoting the fourth repeat."""
    relaxed, sealed = set(), set()
    checked = 0
    for a, b in combinations(range(len(tapes)), 2):
        for (lo, hi), (start, stop) in product(runs[a], runs[b]):
            for x in range(lo, hi - 7):
                for y in range(start, stop - 7):
                    forward, backward = {}, {}
                    seen_at = {}
                    repeats = 0
                    available = min(hi - x, stop - y)
                    for k in range(available):
                        checked += 1
                        left, right = tapes[a][x + k], tapes[b][y + k]
                        if left in forward:
                            if forward[left] != right:
                                break
                            repeats += 1
                        elif right in backward:
                            break
                        else:
                            forward[left] = right
                            backward[right] = left
                            seen_at[left] = k
                        if k >= 7 and repeats >= 4:
                            row = (a, x, b, y, k + 1)
                            relaxed.add(row)
                            if seen_at[left] < k - 1 and seen_at[tapes[a][x + k - 1]] < k - 1:
                                sealed.add(row)
    return relaxed, sealed, checked


def holdout_oracle():
    words = 0
    for length in range(2, 9):
        for word in product(range(3), repeat=length):
            able = False
            for i, j in combinations(range(length), 2):
                prefix = [x for k, x in enumerate(word) if k not in (i, j)]
                if word[i] in prefix and word[j] in prefix and len(prefix) - len(set(prefix)) >= 2:
                    able = True
                    break
            assert able == (length - len(set(word)) >= 4)
            words += 1
    return words


def pack(intervals):
    chosen = []
    end = -1
    for a, b in sorted(intervals, key=lambda span: (span[1], span[0])):
        if a >= end:
            chosen.append((a, b))
            end = b
    return chosen


def pack_dp(intervals, lo, hi):
    endings = defaultdict(list)
    for a, b in intervals:
        endings[b].append(a)
    best = {lo: 0}
    for i in range(lo + 1, hi + 1):
        best[i] = max([best[i - 1]] + [best[a] + 1 for a in endings[i]])
    return best[hi]


def credible_donors(flank):
    # This gate is reached only if the interval packing already allows three.
    legs = [(a, b, p) for (a, b), donors in sorted(flank.items()) for p in sorted(donors)]
    for left, middle, right in combinations(legs, 3):
        if left[1] <= middle[0] and middle[1] <= right[0] and len({left[2], middle[2], right[2]}) >= 2:
            return [left, middle, right]
    return None


def ceilings(rows, tapes, cuts):
    incident = [defaultdict(set) for _ in tapes]
    for a, x, b, y, w in rows:
        incident[a][x, x + w].add(b)
        incident[b][y, y + w].add(a)
    out = []
    for panel, (tape, boundaries, legs) in enumerate(zip(tapes, cuts, incident)):
        for cut in boundaries:
            flanks = [{span: ds for span, ds in legs.items() if span[1] <= cut},
                      {span: ds for span, ds in legs.items() if span[0] >= cut}]
            optima = [pack(flank) for flank in flanks]
            assert list(map(len, optima)) == [pack_dp(flanks[0], 0, cut),
                                               pack_dp(flanks[1], cut, len(tape))]
            floor = min(map(len, optima)) >= 3
            witness = [credible_donors(f) for f in flanks] if floor else None
            out.append({"panel": panel, "cut": cut, "optimal_packs": optima,
                        "distinct_donors": [sorted(set().union(*f.values())) for f in flanks],
                        "donor_floor_witness": witness})
    return out


def brief(rows, tapes, cuts):
    upper = ceilings(rows, tapes, cuts)
    return {"registrations": len(rows), "by_width": sorted(Counter(row[-1] for row in rows).items()),
            "max_smaller_flank": max(min(map(len, r["optimal_packs"])) for r in upper),
            "three_per_flank": sum(min(map(len, r["optimal_packs"])) >= 3 for r in upper),
            "cut_upper_bounds": upper, "rows": sorted(rows)}


def main():
    begin = time.perf_counter()
    tapes, cuts, masks, _ = read_physical()
    lengths = list(map(len, tapes))
    runs = [free_runs(n, mask) for n, mask in zip(lengths, masks)]
    maximum = sorted((max(hi - lo for lo, hi in pool) for pool in runs), reverse=True)[1]
    starts = {w: allowed(masks, lengths, w) for w in range(8, maximum + 1)}
    relaxed, sealed, counts = enumerate_by_width(tapes, starts)
    other_relaxed, other_sealed, comparisons = extend_offsets(tapes, runs)
    assert relaxed == other_relaxed and sealed == other_sealed
    result = {"widths": [min(starts), max(starts)], "opportunities": counts,
              "all_start_pairs": sum(row["start_pairs"] for row in counts.values()),
              "offset_cell_checks": comparisons, "finite_holdout_cases": holdout_oracle(),
              "relaxed": brief(relaxed, tapes, cuts), "sealed": brief(sealed, tapes, cuts),
              "seconds": time.perf_counter() - begin}
    write_json(RESULTS / "ceiling.json", result)
    print({k: {m: v for m, v in result[k].items() if m not in ("rows", "cut_upper_bounds")}
           for k in ("relaxed", "sealed")})


if __name__ == "__main__":
    main()
