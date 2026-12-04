"""Exhaust the next two W099 exception radii after applying necessary source cuts."""

from itertools import combinations, product
from math import comb
from time import perf_counter

import crib
import full_history
import one_history
import residue_power as power
from scripts.work.W235 import replay


def unqualified_context_sets(compiled, table, sources):
    evaluated = {}
    for version, types in compiled.items():
        scored = {r: (letter, older + previous) for r, (letter, older, previous) in types.items()
                  if r >= sources[version].start + 2}
        evaluated[version] = scored
    active = set()
    tag = lambda history: one_history.choose_tag(history, table, {})
    for scored in evaluated.values():
        for r, (letter, h) in scored.items():
            if r + 1 in scored:
                letter_after, j = scored[r + 1]
                if letter == letter_after and tag(h) == tag(j):
                    active.add(frozenset((h, j)))
    a, b = evaluated["A"], evaluated["B"]
    for i, j in combinations(range(15), 2):
        assert (a[i][0], a[j][0]) == (b[i][0], b[j][0])
        if a[i][0] != a[j][0]:
            continue
        h, k, m, n = a[i][1], a[j][1], b[i][1], b[j][1]
        if (tag(h) == tag(k)) != (tag(m) == tag(n)):
            active.add(frozenset((h, k, m, n)))
    return tuple(sorted(active, key=lambda group: (len(group), sorted(group))))


def count_by_inclusion_exclusion(n, size, groups):
    surviving = 0
    for i in range(len(groups) + 1):
        for forbidden in combinations(groups, i):
            union = set().union(*forbidden)
            surviving += (-1) ** i * comb(n - len(union), size)
    return surviving


def prefiltered(fixed, masks):
    for mask in masks:
        for tags in product(*(one_history.alternatives(history, fixed) for history in mask)):
            yield fixed, dict(zip(mask, tags))


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    widths = {panel: len(body) for panel, body in crib.framing.eye_bodies(hashes).items()}
    registered = full_history.candidate_sites(sources, rows, widths)
    contexts = full_history.contexts(sources)
    tables, fixed_number, *_ = power.make_bank()
    fixed = tables[fixed_number]
    original = replay.load("one_history.json")
    histories = original["histories"]
    assert len(histories) == 40
    known = one_history.known_cells(sources, contexts, fixed, {})
    positions = one_history.build_shape_positions(registered, known)
    cuts = unqualified_context_sets(contexts, fixed, sources)
    assert all(group <= set(histories) for group in cuts)
    cache = {}
    results = {}
    for radius in range(5):
        masks = [mask for mask in combinations(histories, radius)
                 if all(group.intersection(mask) for group in cuts)]
        assert len(masks) == count_by_inclusion_exclusion(len(histories), radius, cuts)
        total_nominal = comb(len(histories), radius) * 2 ** radius
        report = one_history.summarize_candidates(
            f"radius_{radius}", prefiltered(fixed, masks), sources, contexts, registered, positions, 16, cache
        )
        assert report["counts"]["cases"] == len(masks) * 2 ** radius
        if radius <= 2:
            baseline = original["results"][f"fixed_{radius}"]
            assert report["counts"]["powered"] == baseline["counts"].get("powered", 0)
            assert report["exact_maximum"] == baseline["exact_maximum"]
            assert report["upper_capacity"] == {int(k): val for k, val in baseline["upper_capacity"].items()}
        results[radius] = dict(raw_candidates=total_nominal, retained_masks=len(masks), **report)
        if report["exact_maximum"] == len(full_history.capacity_matching(registered)):
            break
    elapsed = perf_counter() - started
    min_radius = next((r for r, outcome in results.items() if outcome["exact_maximum"] >= 2), None)
    report = dict(cuts=[sorted(group) for group in cuts], results=results, minimum_for_two=min_radius,
                  wall_seconds=elapsed, input_sha256=hashes)
    crib.save("exception_radius.json", report)
    print("cuts", report["cuts"], "minimum radius for two", min_radius, "seconds", elapsed)


if __name__ == "__main__":
    main()
