#!/usr/bin/env python3
"""Certify score attainability under the full, core-protected occurrence orbit."""

import json
import math
from collections import Counter
from itertools import permutations, product
from time import perf_counter

from reverse import FRAMES, HALF_TURN, scope_menu, score_both
from screen import OUT, blocks, edit_rule, read_csv, read_rows, save, stamp

PROJECTED_CAP = 2_000_000


def set_indices(bits):
    while bits:
        low = bits & -bits
        yield low.bit_length() - 1
        bits ^= low


def potential(sites, panels, orbits):
    variants = {frame: {} for frame in FRAMES}
    events = {frame: {} for frame in FRAMES}
    for i, (_, _, _, _, (panel, j), expected, facing) in enumerate(sites):
        source_code = panels[panel][j]
        for proposed in orbits.get((panel, source_code), (source_code,)):
            rule = edit_rule(expected, proposed)
            if rule is None:
                continue
            c, old, new = rule
            normalized = (c, HALF_TURN[old], HALF_TURN[new]) if facing == 1 else rule
            for frame, own_rule in zip(FRAMES, (rule, normalized)):
                variants[frame][own_rule] = variants[frame].get(own_rule, 0) | (1 << i)
                prev = events[frame].setdefault((i, own_rule), (panel, source_code, proposed))
                assert prev == (panel, source_code, proposed)
    return variants, events


def consistent(items):
    each_panel = {}
    for panel, source, dest in items:
        arrows = each_panel.setdefault(panel, {})
        if arrows.setdefault(source, dest) != dest:
            return False
    return all(len(set(arrows.values())) == len(arrows) for arrows in each_panel.values())


def inspect(scopes, rules, events):
    stats = Counter()
    candidates = {}
    for scope, configured in scopes.items():
        training, _, pairs = scope
        found = False
        for rule, mask in rules.items():
            train = tuple(set_indices(training & mask))
            if not train:
                continue
            for left, right in pairs:
                hit_left, hit_right = left & mask, right & mask
                for locs in product(train, set_indices(hit_left), set_indices(hit_right)):
                    stats["triples"] += 1
                    constraints = tuple(events[i, rule] for i in locs)
                    if consistent(constraints):
                        stats["feasible_triples"] += 1
                        if scope not in candidates:
                            candidates[scope] = (rule, locs, constraints)
                        found = True
        stats["candidate_signatures"] += found
        stats["candidate_settings"] += len(configured) if found else 0
    return stats, candidates


def translate(panels, strata, arrows):
    changes = {}
    for panel, a, b in arrows:
        changes.setdefault(panel, {})[a] = b
    for panel, mapping in changes.items():
        for group in strata[panel]:
            fixed = {name: mapping[name] for name in group if name in mapping}
            if fixed:
                available_from = sorted(set(group) - fixed.keys())
                available_to = sorted(set(group) - set(fixed.values()))
                assert len(available_from) == len(available_to)
                mapping.update(zip(available_from, available_to))
    return {panel: tuple(changes[panel].get(glyph, glyph) for glyph in sequence)
            if panel in changes else sequence for panel, sequence in panels.items()}


def evaluate(scopes, sites, panels, strata, all_candidates, all_events):
    """Enumerate projected orbit choices that can alter selected rules or hits."""
    cap_left, best, witness = PROJECTED_CAP, 0, None
    unfinished = []
    for frame, candidates in all_candidates.items():
        for scope in candidates:
            training, holdout, _ = scope
            variables = sorted({
                (panel, a) for (ref, _), (panel, a, _) in all_events[frame].items()
                if (training | holdout) & (1 << ref)
            })
            relevant = []
            for panel, blocks in strata.items():
                for clause in blocks:
                    src = tuple(a for name, a in variables if name == panel and a in clause)
                    if src:
                        relevant.append((panel, src, clause))
            ideal = math.prod(math.perm(len(whole), len(subset)) for _, subset, whole in relevant)
            if ideal > cap_left:
                unfinished.append({"frame": frame, "setting": scopes[scope][0], "size": ideal})
                continue
            cap_left -= ideal
            for sequence in product(*(permutations(whole, len(subset)) for _, subset, whole in relevant)):
                arrows = [
                    (panel, a, b) for moving, (panel, subset, _) in zip(sequence, relevant)
                    for a, b in zip(subset, moving)
                ]
                moved = translate(panels, strata, arrows)
                achieved, _ = score_both(sites, {scope: scopes[scope]}, panels, moved, False)[frame]
                if achieved > best:
                    best, witness = achieved, {"frame": frame, "setting": scopes[scope][0], "moves": arrows}
    return {"projected_cap": PROJECTED_CAP, "assignments": PROJECTED_CAP - cap_left,
            "best_witnessed": best, "witness": witness, "unfinished": unfinished,
            "exact_maximum_if_completed": best if not unfinished else None}


def run():
    start, tick = stamp(), perf_counter()
    panels, orientation = read_csv()
    atlas = read_rows(None)
    strata = blocks(panels, orientation, atlas)
    orbits = {(panel, a): group for panel, groups in strata.items() for group in groups for a in group}
    sites, scopes, _ = scope_menu(atlas, panels, orientation)
    rules, events = potential(sites, panels, orbits)
    reports, candidates = {}, {}
    for frame in FRAMES:
        reports[frame], candidates[frame] = inspect(scopes, rules[frame], events[frame])
    assessment = evaluate(scopes, sites, panels, strata, candidates, events)
    result = {
        "started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "distinct_active_signatures_per_frame": len(scopes), "eligible_flank_references": len(sites),
        "potential_events": {frame: len(source) for frame, source in events.items()},
        "conditions": reports, "assignment_replay": assessment,
    }
    save(OUT / "orbit_bound.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    run()
