"""Trimmed window geometry and exact schedule implication probes."""
from collections import defaultdict
from itertools import product
from math import log2
from time import process_time

from wl2011_model import Encoding, check_closure_proof, closure_conflict
from wl2011_replay import ladder, verify, visible_cells

MOVE = (16, 16)
PREMISES = {"E": 12, "F": 16}
SOLVE_CPU = 1200
WEAK_EYE_CPU = 600
PROBE_CPU = 1200
QUERY_CPU = 90
CONFIRM_CPU = 600


def project(packet, windows):
    packet = packet | {"windows": windows}
    visible = visible_cells(packet, windows)
    return packet | {"glyphs": [[g if t in keep else None for t, g in enumerate(row)]
                                for row, keep in zip(packet["glyphs"], visible, strict=True)]}


def aligned_pairs(packet, window):
    i, s, j, t, width = window
    glyphs = packet["glyphs"]
    return [(glyphs[i][s + d], glyphs[j][t + d]) for d in range(width)]


def first_conflict(pairs):
    forward, reverse = {}, {}
    for index, (a, b) in enumerate(pairs):
        assert a is not None and b is not None
        if a in forward and pairs[forward[a]][1] != b:
            return forward[a], index
        if b in reverse and pairs[reverse[b]][0] != a:
            return reverse[b], index
        forward.setdefault(a, index)
        reverse.setdefault(b, index)
    return None


def law_free(packet, windows):
    """Check linear extents and the union of all windows with a shared alignment."""
    individuals, groups = [], defaultdict(dict)
    for number, window in enumerate(windows, 1):
        i, s, j, t, width = window
        pairs = aligned_pairs(packet, window)
        longest = max(((a, b) for a in range(width) for b in range(a + 1, width + 1)
                       if first_conflict(pairs[a:b]) is None),
                      key=lambda span: span[1] - span[0])
        individuals.append({"window": number, "width": width, "longest_span": longest})
        for offset, pair in enumerate(pairs):
            groups[i, j, t - s][s + offset] = pair
    alignments = []
    for alignment, entries in sorted(groups.items()):
        clocks = sorted(entries)
        pairs = [entries[t] for t in clocks]
        clash = first_conflict(pairs)
        alignments.append({"alignment": alignment, "pairs": len(pairs),
                           "conflict_left_clocks": [clocks[t] for t in clash] if clash else []})
    return {"windows": individuals, "alignments": alignments,
            "injective": all(row["width"] == row["longest_span"][1] - row["longest_span"][0]
                             for row in individuals)
                         and all(not row["conflict_left_clocks"] for row in alignments)}


def coordinates(window):
    i, s, j, t, width = window
    return [(i, s + d, j, t + d) for d in range(width)]


def trim_window(window, start, stop):
    i, s, j, t, width = window
    assert 0 <= start < stop <= width
    return [i, s + start, j, t + start, stop - start]


def choose_trim(packet, windows):
    """Prefer the fewest lost unique pairs while keeping one interval per window."""
    items = list(enumerate(windows, 1))
    audit = law_free(packet, windows)
    before = set().union(*(set(coordinates(w)) for w in windows))
    candidates = []

    def register(changes):
        trial = [changes.get(number, w) for number, w in items]
        after = set().union(*(set(coordinates(w)) for w in trial))
        lost = sorted(before - after)
        occurrences = [{"window": number, "pairs": sorted(set(coordinates(w)) -
                                                        set(coordinates(changes[number])))}
                       for number, w in items if number in changes]
        count = sum(len(row["pairs"]) for row in occurrences)
        assert count
        candidates.append((len(lost), count, trial, lost, occurrences))

    clash = next((row for row in audit["alignments"] if row["conflict_left_clocks"]), None)
    if clash:
        i, j, delta = clash["alignment"]
        for clock in reversed(clash["conflict_left_clocks"]):
            choices = []
            for number, w in items:
                a, s, b, t, width = w
                offset = clock - s
                if (a, b, t - s) == (i, j, delta) and 0 <= offset < width:
                    choices.append([(number, trim_window(w, x, y))
                                    for x, y in ((0, offset), (offset + 1, width)) if x < y])
            for choices_by_window in product(*choices):
                register(dict(choices_by_window))
        proof = {"kind": "same-alignment injectivity", "conflict": clash}
    else:
        path = closure_conflict(packet, items)
        if not path:
            return windows, None
        assert check_closure_proof(packet, items, path)
        proof = {"kind": "composed chart injectivity", "proof": path}

        def offer(path):
            for _, _, (number, evidence, lifted) in path:
                w = windows[number - 1]
                width = w[-1]
                # Exclude the entire pre-read state at this lift clock.
                intervals = [(0, lifted - 1), (lifted + 1, width)]
                if isinstance(evidence, int):
                    pairs = aligned_pairs(packet, w)
                    repeats = [d for d, pair in enumerate(pairs) if pair == pairs[evidence]]
                    intervals += [(0, repeats[0]), (repeats[-1] + 1, width)]
                else:
                    offer(evidence[1])
                for x, y in intervals:
                    if x < y:
                        register({number: trim_window(w, x, y)})

        offer(path)
    if not candidates:
        raise ValueError(f"No further endpoint trim leaves every window nonempty: {proof}")
    _, _, trial, lost, occurrences = min(candidates, key=lambda row: row[:2])
    return trial, proof | {"lost_unique_pairs": lost, "removed_occurrences": occurrences}


def trimmed_geometry(packet):
    windows = [[i, s + 4, j, t + 4, width - 8] for i, s, j, t, width in packet["windows"]]
    steps = []
    while True:
        windows, step = choose_trim(packet, windows)
        if step is None:
            return windows, steps, law_free(packet, windows)
        steps.append(step)


def stretch_list(packet):
    """Cut each fork-to-window word at every used fork and window start in its body."""
    forks = {(i, j): f for i, j, f in packet["opening_pairs"]}
    legs = defaultdict(set)
    for i, s, j, t, _ in packet["windows"]:
        f = forks[i, j]
        legs[i].add((f, s))
        legs[j].add((f, t))
    result = []
    for body, spans in sorted(legs.items()):
        boundaries = sorted({t for span in spans for t in span})
        result += [[body, a, b] for a, b in zip(boundaries, boundaries[1:])
                   if any(f <= a < b <= t for f, t in spans)]
    return result


def prior_counts(length, limit):
    """Count local 0/1 schedules by spaces, allowing a word to cross either boundary."""
    states = {(0, 0): 1}
    for _ in range(length):
        advanced = defaultdict(int)
        for (age, spaces), ways in states.items():
            if age < limit:
                advanced[age + 1, spaces] += ways
            if age or not spaces:
                advanced[0, spaces + 1] += ways
        states = advanced
    counts = defaultdict(int)
    for (_, spaces), ways in states.items():
        counts[spaces] += ways
    return dict(sorted(counts.items()))


def count_spaces(witness, stretch):
    body, start, stop = stretch
    return sum(witness["schedule"][body][start:stop])


def probe(packet, stretches, limit, witness, truth, deadline, checkpoint):
    """Bisect exact extrema; keep the prior endpoint for an unfinished side."""
    started = process_time()
    order = ladder(packet)
    enc = Encoding(packet, MOVE, limit)
    rows, queries = [], []
    try:
        enc.extend(order)
        if witness is not None:
            assert verify(packet, packet["windows"], witness, *MOVE, limit)
        priors = [prior_counts(b - a, limit) for _, a, b in stretches]
        remaining = 2 * sum(len(prior) > 1 for prior in priors)
        witnesses = [witness] if witness else []
        for stretch, prior in zip(stretches, priors, strict=True):
            lo, hi = min(prior), max(prior)
            bounds, exact = [lo, hi], [lo == hi, lo == hi]
            body, start, stop = stretch
            lits = [enc.flags[body, t] for t in range(start, stop)]
            for side in range(2) if lo < hi else ():
                at = process_time()
                side_deadline = min(deadline, at + max(0, deadline - at) / remaining)
                remaining -= 1
                counts = [count_spaces(found, stretch) for found in witnesses]
                low, high = lo, hi
                if counts:
                    if side == 0:
                        high = min(counts)
                    else:
                        low = max(counts)
                while low < high and process_time() < side_deadline:
                    cut = (low + high) // 2
                    query = [low, cut] if side == 0 else [cut + 1, high]
                    before = process_time()
                    guard = enc.guard_count(lits, *query)
                    if process_time() >= side_deadline:
                        break
                    status, found, refinements = enc.solve(min(side_deadline, before + QUERY_CPU), [guard])
                    queries.append({"stretch": stretch, "side": ["lower", "upper"][side],
                                    "query": query, "status": status, "refinements": refinements,
                                    "cpu_seconds": process_time() - before})
                    if status == "CAPPED":
                        break
                    if status == "SAT":
                        actual = count_spaces(found, stretch)
                        assert query[0] <= actual <= query[1]
                        witnesses.append(found)
                    if status == "UNSAT" and truth is not None:
                        assert not query[0] <= count_spaces(truth, stretch) <= query[1]
                    if side == 0:
                        low, high = (cut + 1, high) if status == "UNSAT" else (low, actual)
                    else:
                        low, high = (low, cut) if status == "UNSAT" else (actual, high)
                    checkpoint(rows, queries)
                have_extremum = any(count_spaces(found, stretch) == low for found in witnesses)
                if low == high and have_extremum:
                    bounds[side] = low
                    exact[side] = True
            actual = count_spaces(truth, stretch) if truth else None
            assert actual is None or bounds[0] <= actual <= bounds[1]
            retained = sum(ways for k, ways in prior.items() if bounds[0] <= k <= bounds[1])
            rows.append({"stretch": stretch, "prior": [lo, hi], "bounds": bounds, "exact": exact,
                         "prior_schedules": sum(prior.values()), "remaining_schedules": retained,
                         "plant_truth": actual, "bits": log2(sum(prior.values()) / retained)})
            checkpoint(rows, queries)
        return {"status": "COMPLETE", "cpu_seconds": process_time() - started,
                "feasibility": "SAT" if witnesses else "UNKNOWN",
                "marginal_bits_sum": sum(row["bits"] for row in rows), "ranges": rows, "queries": queries}
    finally:
        enc.close()
