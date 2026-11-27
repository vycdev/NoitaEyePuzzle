"""All-pair, all-small-offset equality detector for the Noita Eye Messages."""

from collections import Counter
from itertools import groupby

from cz1759_model import signature_hits
from fm1577_common import encrypt

OFFSETS = tuple(range(-6, 7))
FEATURES = ("R_aligned", "R_shifted", "O_exact", "O_relabelled", "L",
            "same_0_19", "same_20_39", "same_40_59", "same_60_end")
TRIM = 4
WINDOW = 24
N = 83


def clock_bin(t):
    return min(3, t // 20)


def signature(row):
    first = {}
    return tuple(first.setdefault(g, t) for t, g in enumerate(row))


def alignment(start, delta, left_len, right_len):
    return max(start, start - delta), min(left_len, right_len - delta)


def relabelled_runs(left, right, sig_left, sig_right, fork, delta):
    """1929 window identity tests, applied on one eligible diagonal and its fork."""
    low, high = alignment(fork, delta, len(left), len(right))
    for start in range(low, high - WINDOW + 1):
        right_start = start + delta
        if sig_left[start] != sig_right[right_start]:
            continue

        stop = start + WINDOW
        forward = dict(zip(left[start:stop], right[right_start:stop + delta]))
        reverse = {b: a for a, b in forward.items()}
        while stop < high:
            a, b = left[stop], right[stop + delta]
            if forward.get(a, b) != b or reverse.get(b, a) != a:
                break
            forward[a], reverse[b] = b, a
            stop += 1
        if stop - start - len(forward) < 3:
            continue
        if 4 * sum(left[t] == right[t + delta] for t in range(start, stop)) > stop - start:
            continue
        # A bijection already holds inside the window, so one preceding cell
        # keeps the same equality signature iff it agrees in both directions.
        if start > low:
            a, b = left[start - 1], right[right_start - 1]
            if forward.get(a, b) == b and reverse.get(b, a) == a:
                continue
        yield start + TRIM, stop - TRIM


def features(bodies, pairs, focus=()):
    """Return pair tallies, eligible opportunities, and full event coordinates."""
    signature_grid = [[signature(row[t:t + WINDOW]) for t in range(len(row) - WINDOW + 1)]
                      for row in bodies]
    all_counts, focused_counts, all_opportunities, all_events = [], [], [], []
    for i, j, fork in pairs:
        left, right = bodies[i], bodies[j]
        counts = [0] * len(FEATURES)
        removed = [0] * len(FEATURES)
        opportunities = [0] * 4
        events = []
        exact, labels = {}, {}
        # Focus scopes only annotate counters for a post-score removal diagnostic.
        spans = [(start, stop, delta) for a, b, start, stop, delta in focus if (a, b) == (i, j)]

        def overlap(run, delta):
            start, stop = run
            return any(delta == d and start < b and a < stop for a, b, d in spans)

        for delta in OFFSETS:
            low, high = alignment(fork, delta, len(left), len(right))
            matches = [a == b for a, b in zip(left[low:high], right[low + delta:high + delta])]
            if delta == 0:
                for t, equal in enumerate(matches, low):
                    bucket = clock_bin(t)
                    opportunities[bucket] += 1
                    if equal:
                        counts[5 + bucket] += 1
                        if spans and overlap((t, t + 1), 0):
                            removed[5 + bucket] += 1
            runs = []
            start = low
            for equal, group in groupby(matches):
                stop = start + sum(1 for _ in group)
                if equal and stop - start >= 3:
                    runs.append((start, stop))
                start = stop
            exact[delta] = runs
            labels[delta] = tuple(relabelled_runs(left, right, signature_grid[i],
                                                 signature_grid[j], fork, delta))
            for before, after in zip(runs, runs[1:]):
                gap = after[0] - before[1]
                if 1 <= gap <= 8 and not any(matches[before[1] - low:after[0] - low]):
                    feature = int(delta != 0)
                    counts[feature] += 1
                    if spans and overlap((before[0], after[1]), delta):
                        removed[feature] += 1
                    events.append(dict(type="R", offset=delta, before=before, after=after,
                                       gap=(before[1], after[0])))

        for old_delta, sources in exact.items():
            for before in sources:
                start, end = before
                exact_destinations = set()
                for new_delta, targets in exact.items():
                    if new_delta == old_delta:
                        continue
                    for after in targets:
                        t, stop = after
                        if (stop - t >= 4 and 0 <= t - end <= 8
                                and 0 <= t + new_delta - (end + old_delta) <= 8):
                            exact_destinations.add((new_delta, t))
                            counts[2] += 1
                            if spans and (overlap(before, old_delta) or overlap(after, new_delta)):
                                removed[2] += 1
                            events.append(dict(type="O", restart="exact", offset=old_delta,
                                               new_offset=new_delta, before=before, after=after))
                for new_delta, targets in labels.items():
                    if new_delta == old_delta:
                        continue
                    for after in targets:
                        t, stop = after
                        raw_start = t - TRIM
                        if (0 <= raw_start - end <= 8
                                and 0 <= raw_start + new_delta - (end + old_delta) <= 8
                                and (new_delta, raw_start) not in exact_destinations):
                            counts[3] += 1
                            if spans and (overlap(before, old_delta) or overlap(after, new_delta)):
                                removed[3] += 1
                            events.append(dict(type="O", restart="relabelling", offset=old_delta,
                                               new_offset=new_delta, before=before, after=after,
                                               detector_raw=(raw_start, stop + TRIM)))
                if (end - start >= 4 and end + 20 <= len(left)
                        and end + old_delta + 20 <= len(right)):
                    for delta, runs in exact.items():
                        low = max(end, end + old_delta - delta)
                        high = min(end + 20, end + old_delta + 20 - delta)
                        if any(min(b, high) - max(a, low) >= 3 for a, b in runs):
                            break
                    else:
                        counts[4] += 1
                        if spans and overlap(before, old_delta):
                            removed[4] += 1
                        events.append(dict(type="L", offset=old_delta, before=before,
                                           search_left=(end, end + 20),
                                           search_right=(end + old_delta, end + old_delta + 20)))
        all_opportunities.append(opportunities)
        all_counts.append(counts)
        focused_counts.append(removed)
        all_events.append(events)
    return all_counts, focused_counts, all_opportunities, all_events


def iid_false_rates(pairs, lengths):
    starts, windows = 0, Counter()
    for i, j, fork in pairs:
        for delta in OFFSETS:
            low, high = alignment(fork, delta, lengths[i], lengths[j])
            starts += high - low
            windows.update({width: high - low - width + 1
                            for width in range(WINDOW, high - low + 1)})

    # For two uniform independent bodies, track agreement of their whole
    # equality patterns by the size of the evolving one-to-one map.
    pattern = {0: 1.0}
    chance = {}
    for width in range(1, max(windows) + 1):
        nxt = Counter()
        for distinct, p in pattern.items():
            nxt[distinct] += p * distinct / N**2
            nxt[distinct + 1] += p * ((N - distinct) / N)**2
        pattern = {d: p for d, p in nxt.items() if p}
        if width >= WINDOW:
            chance[width] = sum(p for d, p in pattern.items() if width - d >= 3)

    # Ignore maximality and literal-fraction rejection, and sum all raw widths.
    # An O origin's last three aligned cells precede the raw window in both
    # bodies, so its literal agreement is independent under the iid null.
    remaps = sum(opportunities * chance[width] for width, opportunities in windows.items())
    chances = dict(aligned_comparison_opportunities=starts,
                   R_at_most=8 * starts / N**6,
                   O_exact_at_most=9 * 12 * starts / N**7,
                   O_relabelled_at_most=remaps * 12 * 9 / N**3,
                   L_at_most=starts / N**4)
    return chances


def r_state_support(text, key, pairs, events):
    """Test each R's trailing-flank entry state on supplied-key practice only."""
    targets = [((i, run["after"][0]), (j, run["after"][0] + run["offset"]))
               for (i, j, _), group in zip(pairs, events, strict=True)
               for run in group if run["type"] == "R"]
    saved = {}
    requested = {}
    for a, b in targets:
        for i, t in (a, b):
            requested.setdefault(i, set()).add(t)
    reset, rows, _ = key
    updates = [[(old + 1) % N for old in row] for row in rows]
    for i, positions in requested.items():
        deck = reset
        for t, token in enumerate(text[i][:max(positions) + 1]):
            if t in positions:
                saved[i, t] = deck
            deck = [deck[old] for old in updates[token]]
    return len(targets), sum(saved[a] == saved[b] for a, b in targets)


def tests():
    left = list(range(48))
    right = list(range(48, 96))
    right[4:7] = left[4:7]
    right[10:14] = left[10:14]
    result = features([left, right], [(0, 1, 4)])[3][0]
    assert any(row == dict(type="R", offset=0, before=(4, 7), after=(10, 14),
                           gap=(7, 10)) for row in result)
    assert any(row["type"] == "L" and row["before"] == (10, 14) for row in result)
    assert all(row["before"][0] >= 4 for row in result)
    right[8] = left[8]  # A one-cell run joins neither flank and splits the gap.
    assert not any(e["type"] == "R" and e["offset"] == 0
                   for e in features([left, right], [(0, 1, 4)])[3][0])

    right = list(range(48, 96))
    right[4:8] = left[4:8]
    right[12:16] = left[10:14]
    result = features([left, right], [(0, 1, 4)])[3][0]
    assert dict(type="O", restart="exact", offset=0, new_offset=2, before=(4, 8),
                after=(10, 14)) in result
    assert not any(e["type"] == "L" and e["before"] == (4, 8) for e in result)
    right[44:48] = left[44:48]
    assert not any(e["type"] == "L" and e["before"][0] >= 40
                   for e in features([left, right], [(0, 1, 4)])[3][0])

    # Frozen 1929 rule independently recovers the raw map; the new detector
    # attaches its four-glyph trim to a nearby literal origin at another offset.
    left = list(range(60))
    left[8:35] = [8 + t % 9 for t in range(27)]
    left[7] = left[35] = 8
    right = list(range(60, 120))
    right[1:5] = left[1:5]
    right[10:37] = [x + 100 for x in left[8:35]]
    sigs = [[signature(row[t:t + WINDOW]) for t in range(len(row) - WINDOW + 1)]
            for row in (left, right)]
    assert (0, 8, 1, 10, 27) in signature_hits([left, right])
    assert (12, 31) in set(relabelled_runs(left, right, *sigs, 0, 2))
    right[5:7] = left[5:7]
    result = features([left, right], [(0, 1, 0)])[3][0]
    assert dict(type="O", restart="relabelling", offset=0, new_offset=2, before=(1, 7),
                after=(12, 31), detector_raw=(8, 35)) in result

    reset = list(range(83))
    space = reset.copy()
    for a in range(60, 76, 2):
        space[a], space[a + 1] = a + 1, a
    key = (reset, [reset] * 26 + [space], list(range(0, 54, 2)))
    text = [[0, 0, 0, 26, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0]]
    cipher = encrypt(text, *key)
    pair = [(0, 1, 0)]
    result = features(cipher, pair)[3]
    assert sum(row["type"] == "R" for row in result[0]) == 1
    assert r_state_support(text, key, pair, result) == (1, 0)
    return dict(status="PASS", controls=["R gap and fork", "stray agreement splits gap",
                "L and right censoring", "O exact suppresses L", "O relabelled and 1929 replay",
                "legal Separator16 R with unequal states"])
