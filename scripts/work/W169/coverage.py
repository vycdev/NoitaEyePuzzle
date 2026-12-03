"""Measure geometry and off-neighborhood arrow support without pupil classes."""
import json
from collections import Counter
from itertools import combinations
from time import perf_counter

import replay
import seam_transfer as main


def primary_support(bodies, setting, width, support, shift=0):
    left, right = main.legs(bodies, setting.passage)
    x, y = setting.x + shift, setting.y + shift
    chart = main.evidence(left, right, x, y, width, support)
    domains = set(chart), set(chart.values())
    return tuple(
        sum(label in domain for label in labels[a:b])
        for labels, domain, cut in zip((left, right), domains, (x, y))
        for a, b in ((cut - width, cut), (cut, cut + width))
    )


def direct_certificate(tapes, site, width, support, shift=0):
    outside, flanks, left, right = replay.window_context(tapes, site, width, shift)
    # Within an atlas core the equality kernel agrees at every pair of aligned
    # positions, so single-leg occurrences certify the complete arrow count.
    for i, j in combinations(range(len(left)), 2):
        assert (left[i] == left[j]) == (right[i] == right[j])
    outside_legs = [tuple(x) for x in zip(*outside)] if outside else [(), ()]
    profile, bound = [], []
    for i, flank in enumerate(flanks):
        rest = outside_legs[i // 2]
        whole = (left, right)[i // 2]
        profile.append(Counter(rest.count(glyph) for glyph in flank))
        bound.append(sum(whole.count(glyph) >= support + 1 for glyph in flank))
    counts = tuple(sum(count for k, count in part.items() if k >= support) for part in profile)
    assert all(value <= cap for value, cap in zip(counts, bound))
    return counts, [dict(sorted(p.items())) for p in profile], bound


def census(bodies, passages, tapes, physical, independent, width, tolerance, support):
    first = main.geometry(bodies, passages, width, tolerance)
    second = replay.sites_at(physical, independent, width, tolerance)
    assert set(s.key for s in first) == set(s.key for s in second)
    certificates = {}
    for site in second:
        certificates[site.key] = direct_certificate(tapes, site, width, support)
    active = [s for s in first if s.passage.split != "crossed"]
    counter = {"train": Counter(), "held": Counter()}
    info = {}
    for s in first:
        a = primary_support(bodies, s, width, support)
        certificate, _, bound = certificates[s.key]
        assert a == certificate
        if s.passage.split != "crossed":
            counter[s.passage.split]["geometry"] += 1
            if all(bound):
                counter[s.passage.split]["multiplicity_bound"] += 1
            if all(a):
                counter[s.passage.split]["scorable"] += 1
                info[s.key] = list(a)
    distinct_held_rows = set()
    eligible_training_rows = set()
    scorable_held_components = []
    for block, _ in main.components(active):
        held = {s.passage.name for s in block if s.key in info and s.passage.split == "held"}
        if held:
            scorable_held_components.append(held)
        distinct_held_rows.update(held)
        eligible_training_rows.update(s.passage.name for s in block if s.key in info
                                      and s.passage.split == "train")
    blocks = replay.seam_components([s for s in second if s.split != "crossed"])
    check_sites = [s for s in second if s.split != "crossed"]
    check_components = [{check_sites[i].row for i in members
                         if check_sites[i].split == "held" and check_sites[i].key in info}
                        for members, _ in blocks]
    assert sorted(sorted(x) for x in check_components if x) == sorted(
        sorted(x) for x in scorable_held_components)
    viable = bool(eligible_training_rows and any(
        x != y for a, b in combinations(scorable_held_components, 2) for x in a for y in b))
    return {
        "width": width, "tolerance": tolerance, "minimum_anchors": support,
        "training": {k: counter["train"][k] for k in ("geometry", "multiplicity_bound", "scorable")},
        "held": {k: counter["held"][k] for k in ("geometry", "multiplicity_bound", "scorable")},
        "training_rows": sorted(eligible_training_rows),
        "held_rows": sorted(distinct_held_rows),
        "held_components": sorted(sorted(x) for x in scorable_held_components),
        "scorable_settings": [dict(key=key, mapped=counts) for key, counts in sorted(info.items())],
        "crossed_geometry": len(first) - len(active),
        "viable": viable,
    }


def original_settings(bodies, passages, tapes, physical, independent):
    first = [s for s in main.geometry(bodies, passages) if s.passage.split != "crossed"]
    second = {s.key: s for s in replay.sites_at(physical, independent) if s.split != "crossed"}
    exact, moved = [], []
    for block, shifts in main.components(first):
        for s in block:
            key = s.key
            row = second[key]
            cert, profile, bound = direct_certificate(tapes, row, 6, 2)
            exact.append({
                "setting": key, "support_counts": cert, "complement_hist_per_flank": profile,
                "full_count_cap_per_flank": bound,
            })
            individual = {}
            for d in row.shifts:
                cert, profile, _ = direct_certificate(tapes, row, 6, 2, d)
                assert cert == primary_support(bodies, s, 6, 2, d)
                individual[d] = {"mapped": cert, "complement_hist_per_flank": profile,
                                 "shared_shift": d in shifts}
            moved.append({"setting": key, "individual_options": individual})
    return exact, moved


def main_run():
    tick = perf_counter()
    bodies = main.load_eye()
    passages = main.read_atlas()
    tapes, physical, independent = replay.independent_inputs()
    assert {k: v.labels for k, v in bodies.items()} == tapes
    cases = [census(bodies, passages, tapes, physical, independent, width, tol, min_anchors)
             for width in range(1, 13) for tol in range(4) for min_anchors in (1, 2)]
    primary, displaced = original_settings(bodies, passages, tapes, physical, independent)
    profiles = {p.name: sorted(Counter(Counter(main.legs(bodies, p)[0]).values()).items())
                for p in passages}
    viable = [case for case in cases if case["viable"]]
    report = {
        "utc": main.utc(), "seconds": perf_counter() - tick, "cases": cases,
        "atlas_multiplicity_profiles": profiles,
        "primary_certificate": primary, "original_displacements": displaced,
        "counts": {"menu": len(cases), "viable": len(viable),
                   "viable_one_anchor": sum(c["minimum_anchors"] == 1 for c in viable),
                   "viable_two_anchors": sum(c["minimum_anchors"] == 2 for c in viable),
                   "declared_settings": sum(c["training"]["geometry"] + c["held"]["geometry"]
                                            + c["crossed_geometry"] for c in cases)},
    }
    main.write("coverage.json", report)
    print(report["counts"], f"{report['seconds']:.3f}s")


if __name__ == "__main__":
    main_run()
