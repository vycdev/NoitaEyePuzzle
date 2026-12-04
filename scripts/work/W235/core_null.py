"""Rearrange core columns without changing their paired isomorphism."""

from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter

import crib
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit

SEED = 2350834
CAP = 512


def intervals(sources, row, bodies):
    shapes = []
    for panel, start in row.legs:
        end = start + row.width
        bounds = [(start + offset + source.start, start + offset + source.stop)
                  for source in sources.values() for offset in crib.prior.OFFSETS
                  if 0 <= start + offset + source.start <= start + offset + source.stop <= len(bodies[panel])]
        first = min((start, *(a for a, _ in bounds)))
        stop = max((end, *(b for _, b in bounds)))
        shapes.append((panel, first, start, end, stop))
    return shapes


def rearranged(bodies, shapes, rng):
    width = shapes[0][3] - shapes[0][2]
    for attempt in range(1, CAP + 1):
        order = list(range(width))
        rng.shuffle(order)
        changed = {}
        for panel, first, start, end, stop in shapes:
            original = bodies[panel]
            left, right = list(original[first:start]), list(original[end:stop])
            rng.shuffle(left)
            rng.shuffle(right)
            core = tuple(original[start + col] for col in order)
            changed[panel] = original[:first] + tuple(left) + core + tuple(right) + original[stop:]
        if all(crib.no_doubles(body) for body in changed.values()):
            return changed, attempt, order
    return None, CAP, None


def audit(bodies, changed, shapes, order):
    cores = []
    for panel, first, start, end, stop in shapes:
        original, candidate = bodies[panel], changed[panel]
        assert len(original) == len(candidate)
        assert original[:first] == candidate[:first] and original[stop:] == candidate[stop:]
        assert all(candidate[start + col] == original[start + position] for col, position in enumerate(order))
        assert all(a != b for a, b in zip(candidate, candidate[1:]))
        for a, b in ((first, start), (start, end), (end, stop)):
            assert sorted(original[a:b]) == sorted(candidate[a:b])
        core, flank = Counter(candidate[start:end]), Counter(candidate[first:start] + candidate[end:stop])
        before_core, before_flank = Counter(original[start:end]), Counter(original[first:start] + original[end:stop])
        assert {k: v * flank[k] for k, v in core.items()} == {k: v * before_flank[k] for k, v in before_core.items()}
        cores.append(candidate[start:end])
    a, b = cores
    assert all((a[i] == a[j]) == (b[i] == b[j]) for i, j in combinations(range(len(a)), 2))


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    tagged = crib.types(sources)
    rows = crib.framing.passages(hashes)
    bodies = crib.framing.eye_bodies(hashes)
    crib.framing.atlas_windows(bodies, rows)
    shapes = {row.identifier: intervals(sources, row, bodies) for row in rows}
    primary = replay.load("primary.json")
    words = physical_audit.source_words(primary)
    rng = Random(SEED)
    attempts = Counter()
    results, caps = [], []
    for index in range(399):
        total = Counter()
        edges = set()
        for row in rows:
            shape = shapes[row.identifier]
            changed, attempt, order = rearranged(bodies, shape, rng)
            if changed is None:
                caps.append((index, row.identifier))
                continue
            attempts[attempt] += 1
            audit(bodies, changed, shape, order)
            for site in crib.prior.sites((row,)):
                outcome = crib.grade(sources, tagged, site, changed)
                _, different, independent = replay.evaluate(words, site.legs, changed)
                assert independent == outcome["assignments"]
                assert different == [sorted(cells) for cells in outcome["different"]]
                for leg in outcome["legs"]:
                    for version, check in leg.items():
                        total[f"{version}_clause_legs"] += check["clause"]
                for variant, stats in independent.items():
                    total[f"{variant}_clause"] += stats["clause"]
                    total[f"{variant}_exact"] += stats["exact"]
                    if stats["qualified"]:
                        edges.add(tuple(sorted(row.body_pair)))
        total["score"] = replay.max_disjoint(tuple(sorted(edges)))
        assert total["score"] == crib.prior.maximum_disjoint_bodies(edges)
        results.append(total)
    scored = [c for index, c in enumerate(results) if all(index != case for case, _ in caps)]
    score = primary["observed"]["score"]
    tail = [1 + sum(c["score"] >= score for c in scored), 1 + len(scored)]
    aggregate = Counter()
    for total in scored:
        aggregate.update(total)
    report = dict(input_sha256=hashes, results=results, caps=caps, attempts=attempts, seed=SEED,
                  inclusive_tail=tail, aggregate=aggregate,
                  wall_seconds=perf_counter() - started)
    crib.save("core_null.json", report)
    print("attempts", attempts, "caps", caps, "totals", aggregate, "tail", tail, "seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
