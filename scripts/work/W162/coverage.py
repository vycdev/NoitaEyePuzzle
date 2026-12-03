"""Randomize glyph names while retaining the geometry and held-out equality patterns."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
import random
from time import perf_counter

import replay
from support import aligned_arrows, independent_pairs
import transport as w


N_DRAWS = 999
ARMS = {"C0": 1626000, "C1": 1626001}


def random_renaming(body, glyphs, fixed, stratified, rng):
    groups = defaultdict(list)
    masked_counts = Counter(body[i] for i in fixed)
    for glyph in glyphs:
        groups[masked_counts[glyph] if stratified else 0].append(glyph)
    seams = set()
    for i, (a, b) in enumerate(zip(body, body[1:])):
        a_fixed, b_fixed = i in fixed, i + 1 in fixed
        if a_fixed != b_fixed:
            seams.add((b, a) if a_fixed else (a, b))
    for attempt in range(1, w.ATTEMPTS+1):
        change = {}
        for group in groups.values():
            images = group.copy()
            rng.shuffle(images)
            change.update(zip(group, images))
        if all(change[free_glyph] != fixed_glyph for free_glyph, fixed_glyph in seams):
            return [change[glyph] for glyph in glyphs], attempt
    raise TimeoutError("renamed carrier hit the no-double cap")


def eligible_counts(bodies, segments, network):
    postings = w.occurrence_index(bodies, segments)
    found = defaultdict(set)
    regional = 0
    for (a, b), pairs in network.items():
        for region in (0, 1):
            source = postings.get((a, region), {})
            target = postings.get((b, region), {})
            for left, right in pairs:
                n1, n2 = len(source.get(left[0], ())), len(source.get(right[0], ()))
                m1, m2 = len(target.get(left[1], ())), len(target.get(right[1], ()))
                if min(n1, n2, m1, m2) >= 1 and min(n1+n2, m1+m2) >= 4:
                    found[a, b].add((left, right))
                    regional += 1
    return [sum(map(len, found.values())), w.disjoint_support(found), regional]


def histogram(values):
    return sorted(Counter(values).items())


def summarize(stats):
    total = len(stats)
    summary = {}
    for mode in ("primary", "A3"):
        observed_counts = [item[mode][0] for item in stats]
        disjoint = [item[mode][1] for item in stats]
        summary[mode] = {
            "eligible_distinct_hist": histogram(observed_counts),
            "max_disjoint_hist": histogram(disjoint),
            "eligible_regional_hist": histogram(item[mode][2] for item in stats),
            "zero_count": observed_counts.count(0),
            "zero_inclusive_tail_numerator": 1 + observed_counts.count(0) if total == N_DRAWS else None,
            "meet_disjoint_eight": sum(value >= 8 for value in disjoint),
        }
    return summary


def sample(rows, bodies, log):
    glyphs = sorted(set().union(*map(set, bodies.values())))
    assert len(glyphs) == 83
    split = w.free_segments(bodies, rows, 60)
    pooled = w.free_segments(bodies, rows, 1027)
    fixed = {name: set(range(len(body))) - {p for _, cells in split[name] for p in cells}
             for name, body in bodies.items()}
    network = aligned_arrows(rows, bodies, "row_repeat")[0]
    cross = aligned_arrows(rows, bodies, "dyad_repeat")[0]
    results = {}
    for arm, seed in ARMS.items():
        rng = random.Random(seed)
        collected = []
        largest_attempt = 0
        w.write_line(log, {"arm": arm, "seed": seed})
        for draw in range(N_DRAWS):
            try:
                renamed = {name: random_renaming(body, glyphs, fixed[name], arm == "C1", rng)
                           for name, body in bodies.items()}
            except TimeoutError:
                w.write_line(log, {"index": draw, "cap": True})
                break
            largest_attempt = max(largest_attempt, *(n for _, n in renamed.values()))
            carriers = {}
            for name, body in bodies.items():
                mapping = dict(zip(glyphs, renamed[name][0]))
                carriers[name] = [glyph if index in fixed[name] else mapping[glyph]
                                  for index, glyph in enumerate(body)]
            metrics = {"primary": eligible_counts(carriers, split, network),
                       "A3": eligible_counts(carriers, pooled, cross)}
            collected.append(metrics)
            w.write_line(log, {"index": draw, "renamed": renamed, **metrics})
        results[arm] = {"completed": len(collected), "max_attempt": largest_attempt, **summarize(collected)}
    return results


def independent_counts(bodies, free, pairs):
    scored = replay.local_candidates(bodies, free, pairs)
    by_dyad = defaultdict(set)
    for (a, b, _), choices in scored.items():
        by_dyad[a, b].update(c[0] for c in choices)
    best_union = max((len(by_dyad[x]) + len(by_dyad[y]) for x in by_dyad for y in by_dyad
                      if len(set(x + y)) == 4), default=0)
    return [sum(len(edges) for edges in by_dyad.values()), best_union, sum(map(len, scored.values()))]


def audit(log, results):
    bodies, _ = replay.physical_bodies()
    geometry = replay.atlas_markdown()
    free = replay.masks(bodies, geometry, 60)
    full = replay.masks(bodies, geometry, 1027)
    primary = replay.arrow_witnesses(bodies, geometry, geometry)[0]
    cross = independent_pairs(bodies, geometry, "dyad_repeat")[0]
    glyphs = sorted({glyph for body in bodies.values() for glyph in body})
    fixed = {name: set(range(len(body))) - set(free[name, 0]) - set(free[name, 1])
             for name, body in bodies.items()}
    fixed_counts = {name: Counter(body[i] for i in fixed[name]) for name, body in bodies.items()}
    full_counts = {name: sorted(Counter(body)[g] for g in glyphs) for name, body in bodies.items()}
    validated = {}
    for arm, seed in ARMS.items():
        assert next(log) == {"arm": arm, "seed": seed}
        gathered = []
        n = results[arm]["completed"]
        for i in range(n):
            row = next(log)
            assert row["index"] == i and set(row["renamed"]) == set(bodies)
            carriers = {}
            for name, (images, trials) in row["renamed"].items():
                assert sorted(images) == glyphs
                assert 1 <= trials <= w.ATTEMPTS
                mapping = dict(zip(glyphs, images))
                rebuilt = list(bodies[name])
                for position in free[name, 0] + free[name, 1]:
                    rebuilt[position] = mapping[rebuilt[position]]
                assert all(a != b for a, b in zip(rebuilt, rebuilt[1:]))
                if arm == "C1":
                    histogram_fixed = fixed_counts[name]
                    assert all(histogram_fixed[g] == histogram_fixed[h] for g, h in mapping.items())
                    frequency = Counter(rebuilt)
                    assert sorted(frequency[g] for g in glyphs) == full_counts[name]
                carriers[name] = rebuilt
            assert independent_counts(carriers, free, primary) == row["primary"]
            assert independent_counts(carriers, full, cross) == row["A3"]
            gathered.append(row)
        if n < N_DRAWS:
            assert next(log)["cap"]
        assert all(results[arm][key] == value for key, value in summarize(gathered).items())
        validated[arm] = n
    assert next(log, None) is None
    return validated


def main():
    tick, start = perf_counter(), w.utc()
    rows = w.atlas_rows(w.ATLAS.read_bytes())
    with gzip.open(w.BULK / "eyes_null_draws.jsonl.gz", "rt") as log:
        bodies = json.loads(next(log))["bodies"]
    path = w.BULK / "coverage_draws.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=3) as log:
        results = sample(rows, bodies, log)
    with gzip.open(path, "rt") as log:
        checked = audit(map(json.loads, log), results)
    w.write_json(w.OUT / "coverage.json", {
        "arms": results, "independent_replayed": checked,
        "bulk_bytes": path.stat().st_size, "bulk_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "start_utc": start, "end_utc": w.utc(), "seconds": round(perf_counter()-tick, 6),
    })


if __name__ == "__main__":
    main()
