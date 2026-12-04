"""Extend literal row-registration bounds to shorter widths and arbitrary origins."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

from screen import (
    DRAWS, OPENING, ORDER, atlas_lags, atlas_rows, eye_bodies, histogram_shuffle,
    no_doubles, qualification_case, synthetic_row, upper_tail, write_receipt,
)

TRACKS = len(ORDER)
SUPPORT = (1, 3, 8, 9)


def prefix_edges(bodies, common_only):
    """Group origins by first rank before testing literal extensions."""
    end = min(map(len, bodies))
    buckets = defaultdict(list)
    for track, body in enumerate(bodies):
        bound = end if common_only else len(body)
        for start in range(OPENING, bound):
            buckets[body[start]].append((start, track))
    for cohort in buckets.values():
        for (s, i), (t, j) in combinations(sorted(cohort), 2):
            if common_only and s == t:
                continue
            first, second = bodies[i], bodies[j]
            cap = end - t if common_only else min(len(first) - s, len(second) - t)
            width = 1
            while width < cap and first[s + width] == second[t + width]:
                width += 1
            yield s, t, i, j, width


def capacity(edges):
    neighbors = [[] for _ in ORDER]
    for i, j in edges:
        neighbors[i].append(j)
    owner = [-1] * TRACKS

    def augment(source, visited):
        for dest in neighbors[source]:
            if dest in visited:
                continue
            visited.add(dest)
            if owner[dest] < 0 or augment(owner[dest], visited):
                owner[dest] = source
                return True
        return False

    return sum(augment(source, set()) for source in range(TRACKS))


def groups(bodies):
    by_pair = defaultdict(list)
    for s, t, i, j, width in prefix_edges(bodies, common_only=True):
        by_pair[s, t].append((i, j, width))
    return by_pair


def envelope(bodies, lags):
    names = ("all", "atlas", "absent")
    counts = {arm: defaultdict(Counter) for arm in names}
    for (s, t), weighted in groups(bodies).items():
        arm = "atlas" if t - s in lags else "absent"
        for width in range(1, max(n for _, _, n in weighted) + 1):
            edges = [(i, j) for i, j, n in weighted if n >= width]
            any_rows = capacity(edges)
            moved = capacity([(i, j) for i, j in edges if i != j])
            for mode in ("all", arm):
                for k in SUPPORT:
                    if any_rows >= k:
                        counts[mode][f"rows_{k}"][width] += 1
                    if moved >= k:
                        counts[mode][f"moved_{k}"][width] += 1
                if any_rows == 9 and moved >= 3 and len({b[s:s + width] for b in bodies}) >= 7:
                    counts[mode]["strict_exact"][width] += 1
    fields = [f"{kind}_{k}" for kind in ("rows", "moved") for k in SUPPORT] + ["strict_exact"]
    return {arm: {field: dict(sorted(counts[arm][field].items())) for field in fields} for arm in names}


def score_three_moved(bodies):
    best = 0
    for weighted in groups(bodies).values():
        eligible = [(i, j, n) for i, j, n in weighted if i != j and n > best]
        if len(eligible) < 3:
            continue
        for width in sorted({n for _, _, n in eligible}, reverse=True):
            edges = [(i, j) for i, j, n in eligible if n >= width]
            if len(edges) >= 3 and capacity(edges) >= 3:
                best = width
                break
    return best


def rotation_shuffle(bodies, case):
    rng = Random(f"W230|rotation|{case}")
    packet, shifts = [], []
    for body in bodies:
        prefix, suffix = body[:OPENING], body[OPENING:]
        # A nonzero rotation makes the original end and start adjacent.
        eligible = [r for r, glyph in enumerate(suffix)
                    if glyph != prefix[-1] and (r == 0 or suffix[-1] != suffix[0])]
        shift = rng.choice(eligible)
        rearranged = prefix + suffix[shift:] + suffix[:shift]
        assert no_doubles(rearranged) and Counter(rearranged) == Counter(body)
        packet.append(rearranged)
        shifts.append(shift)
    return tuple(packet), shifts


def jitter_bound(bodies):
    by_scope = {scope: (0, []) for scope in ("within_track", "cross_track_shifted", "cross_track_same_start")}
    for s, t, i, j, width in prefix_edges(bodies, common_only=False):
        if i == j:
            scope = "within_track"
        elif s != t:
            scope = "cross_track_shifted"
        else:
            scope = "cross_track_same_start"
        best, hits = by_scope[scope]
        if width < best:
            continue
        witness = [s, t, i, j]
        if width > best:
            by_scope[scope] = (width, [witness])
        else:
            hits.append(witness)
    return {
        scope: {"width": width, "witnesses": [
            {"starts": [s, t], "tracks": [ORDER[i], ORDER[j]], "ranks": bodies[i][s:s + width]}
            for s, t, i, j in sorted(hits)
        ]}
        for scope, (width, hits) in by_scope.items()
    }


def drift_control():
    # The two tracks carry a literal 25-rank word beyond the common width-25 fit.
    word = tuple(range(25))
    rng = Random("W230|literal-drift|0")
    background = [synthetic_row(rng, 98 + 5 * track) for track in range(TRACKS)]
    origins = ((4, 80), (5, 76))
    for (track, start), guard in zip(origins, (81, 82)):
        body = background[track]
        background[track] = body[:start - 1] + (guard,) + word + (guard,) + body[start + len(word) + 1:]
    assert all(map(no_doubles, background))
    jitter = jitter_bound(background)
    assert jitter["cross_track_shifted"]["width"] >= 25
    assert any(row["starts"] == [76, 80] and row["tracks"] == [ORDER[5], ORDER[4]]
               for row in jitter["cross_track_shifted"]["witnesses"])
    return background


def main():
    start = perf_counter()
    lags = set(atlas_lags(atlas_rows()))
    for case in range(24):
        _, (planted, *_) = qualification_case(case)
        found = envelope(planted, lags)
        assert found["atlas"]["strict_exact"][25] >= 1
        assert score_three_moved(planted) >= 25
    drift_control()

    bodies = eye_bodies()
    fixed = envelope(bodies, lags)
    observed = max(fixed["all"]["moved_3"], default=0)
    assert observed == score_three_moved(bodies)
    jitter = jitter_bound(bodies)
    draws = {"histogram": [], "rotation": []}
    for label, generator in (("histogram", histogram_shuffle), ("rotation", rotation_shuffle)):
        for case in range(DRAWS):
            packet, receipt = generator(bodies, case)
            draws[label].append([score_three_moved(packet), receipt])
    tails = {label: upper_tail(observed, [row[0] for row in rows]) for label, rows in draws.items()}
    starts = min(map(len, bodies)) - OPENING
    write_receipt("literal.json", {
        "common_start_pairs": starts * (starts - 1) // 2, "profiles": fixed, "observed_moved_3": observed,
        "original_planted_cases": 24, "arbitrary_origin_planted_cases": 1,
        "jitter": jitter, "draws": draws, "tails": tails,
        "exploratory_bar_met": observed >= 8 and all(tail["p"] <= .05 for tail in tails.values()),
        "elapsed_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
