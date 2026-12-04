"""Certify compatibility after ignoring at most three positions of a fixed crib."""

from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
import string
import time

import coverage
import plural
import replay
import screen


MAX_REMOVALS = 3


def branch_cover(edges, remaining):
    if not edges:
        return ()
    if remaining == 0:
        return None
    degree = Counter(point for edge in edges for point in edge)
    a, b = max(edges, key=lambda edge: sum(degree[point] for point in edge))
    for point in (a, b):
        after = [edge for edge in edges if point not in edge]
        solution = branch_cover(after, remaining - 1)
        if solution is not None:
            return (point,) + solution
    return None


def exhaustive_removal(tags, glyphs):
    width = len(tags)
    each_cell = [0] * width
    needed = 0
    for a, b in combinations(range(width), 2):
        if (tags[a] == tags[b]) != (glyphs[a] == glyphs[b]):
            flag = 1 << needed
            each_cell[a] |= flag
            each_cell[b] |= flag
            needed += 1
    target = (1 << needed) - 1
    forced_choices = [i for i in range(width) if each_cell[i]]
    for budget in range(MAX_REMOVALS + 1):
        for deleted in combinations(forced_choices, budget):
            assigned = 0
            for i in deleted:
                assigned |= each_cell[i]
            if assigned == target:
                return deleted
    return None


def agreement_after_erasures(tags, glyphs, erased):
    remaining = [i for i in range(len(tags)) if i not in erased]
    return coverage.blocks([tags[i] for i in remaining]) == coverage.blocks([glyphs[i] for i in remaining])


def minimum(text, glyphs, expected_pairs=None):
    tags = screen.tags_for(text, "occurrence")
    if expected_pairs is None:
        expected_pairs = coverage.repeat_pairs(tags)
    edges = sorted(expected_pairs ^ coverage.repeat_pairs(glyphs))
    picked = next((found for budget in range(MAX_REMOVALS + 1)
                   for found in [branch_cover(edges, budget)] if found is not None), None)
    oracle_tags = tuple((letter, text[:pos].count(letter) % 2) for pos, letter in enumerate(text))
    independent = exhaustive_removal(oracle_tags, glyphs)
    if picked is None:
        assert independent is None
    else:
        assert len(picked) == len(independent)
        assert agreement_after_erasures(tags, glyphs, picked)
        assert agreement_after_erasures(oracle_tags, glyphs, independent)
    return picked, edges


def qualification(forms):
    observed = Counter()
    for form, text in enumerate(forms):
        tags = screen.tags_for(text, "occurrence")
        groups = defaultdict(list)
        for index, tag in enumerate(tags):
            groups[tag].append(index)
        gathered = [(positions[-1], positions[0]) for _, positions in sorted(groups.items()) if len(positions) > 1]
        singletons = sorted(positions[0] for positions in groups.values() if len(positions) == 1)
        used = set()
        for a, b in combinations(singletons, 2):
            if a not in used and b not in used and b - a > 1:
                gathered.append((a, b))
                used.update((a, b))
        assert len(gathered) >= 4
        for case in range(4):
            rng = Random(259400 + 4 * form + case)
            chart = dict(zip(product(string.ascii_uppercase, (0, 1)), rng.sample(screen.LABELS, 52)))
            supplied = tuple(chart[tag] for tag in tags)
            spare = iter(sorted(set(screen.LABELS) - set(chart.values())))
            edited = list(supplied)
            for damage in range(5):
                if damage:
                    a, b = gathered[damage - 1]
                    edited[a] = next(spare) if tags[a] == tags[b] else supplied[b]
                assert screen.clean(edited)
                found, edges = minimum(text, edited)
                assert {tuple(sorted(witness)) for witness in gathered[:damage]} <= set(edges)
                assert len({point for witness in gathered[:damage] for point in witness}) == 2 * damage
                assert sum(a != b for a, b in zip(supplied, edited)) == damage
                assert (len(found) if found is not None else 4) == damage
                observed[damage] += 1
    return dict(observed)


def disjoint_edges(edges):
    occupied = set()
    chosen = []
    for a, b in edges:
        if not (a in occupied or b in occupied):
            occupied.update((a, b))
            chosen.append((a, b))
    return chosen


def eye_census(bodies, forms):
    findings = []
    admitted = []
    for text in forms:
        h = Counter()
        near = {}
        lower_cert = None
        signature = coverage.repeat_pairs(screen.tags_for(text, "occurrence"))
        for body, seq in bodies.items():
            for start in range(len(seq) - len(text) + 1):
                glyphs = seq[start:start + len(text)]
                picked, edges = minimum(text, glyphs, signature)
                if picked is None:
                    h[">3"] += 1
                    if lower_cert is None and len(disjoint_edges(edges)) >= 4:
                        evidence = disjoint_edges(edges)[:4]
                        lower_cert = {"body": body, "start": start, "disjoint_pairs": evidence}
                    continue
                h[len(picked)] += 1
                near[(body, start)] = picked
        assert lower_cert is not None
        findings.append({
            "form": text, "minimum_histogram": dict(h),
            "near": [{"body": body, "start": start, "ignored_offsets": picked}
                     for (body, start), picked in near.items()], "lower_certificate": lower_cert,
        })
        admitted.append(near)
    return findings, admitted


def atlas_census(admitted):
    results = []
    placements = list(replay.atlas_placements(independent=True))
    for n in (0, 2):
        pairs = []
        histogram = Counter()
        for layout, legs in placements:
            coords = tuple(map(tuple, legs))
            erasures = [admitted[n + role].get(coord) for role, coord in enumerate(coords)]
            if None in erasures:
                histogram[">3"] += 1
                continue
            total = sum(map(len, erasures))
            if total <= 3:
                pairs.append({"layout": layout, "coordinates": coords, "ignored_offsets": erasures})
                histogram[total] += 1
            else:
                histogram[">3"] += 1
        results.append({"minimum_histogram": dict(histogram), "pairs": pairs,
                        "distinct_pairs": len({row["coordinates"] for row in pairs})})
    return results


def main():
    started = time.monotonic()
    forms = screen.word_pair() + plural.words()
    controls = qualification(forms)
    findings, admitted = eye_census(replay.physical(), forms)
    atlas = atlas_census(admitted)
    screen.dump(screen.RESULTS / "radius.json", {
        "controls_by_known_damage": controls,
        "per_leg": findings,
        "atlas_singular_plural": atlas,
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
