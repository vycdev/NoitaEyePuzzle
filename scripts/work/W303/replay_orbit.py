#!/usr/bin/env python3
"""Independent all-bin zero certificate and native half-turn audit."""

import json
from itertools import product
from time import perf_counter

import replay as literal
from replay_followups import write
from replay_reverse import FRAMES, reference_geometry


def triangle_turns(coordinates, orientations):
    """Check that the numbered native positions have central-inverted geometry."""
    measured = {facing: set() for facing in (0, 1)}
    for panel, glyphs in coordinates.items():
        for points, facing in zip(glyphs, orientations[panel]):
            x = [2 * column + row % 2 for row, column in points]
            y = [row for row, _ in points]
            centered = tuple((3 * a - sum(x), 3 * b - sum(y)) for a, b in zip(x, y))
            measured[facing].add(centered)
    up, down = map(lambda pool: next(iter(pool)), (measured[0], measured[1]))
    assert len(measured[0]) == len(measured[1]) == 1
    assert tuple((-a, -b) for a, b in up) == down
    declared = json.loads(literal.INPUT.read_text())["orientation_labels"]
    assert declared == ["center", "up", "right", "down", "left"]
    vectors = [(0, 0), (0, -1), (1, 0), (0, 1), (-1, 0)]
    invert = [vectors.index((-x, -y)) for x, y in vectors]
    assert invert == [0, 3, 4, 1, 2]
    return {"body_triangles": sum(map(len, coordinates.values())), "up": up, "down": down, "direction_turn": invert}


def possible_events(events, groups, orientations, turn):
    all_options = {}
    for key, entry in events.items():
        (panel, position), predicted, observed = entry[3], entry[5], entry[6]
        glyph = literal.triple(observed)
        protected = next((options for options in groups.get(panel, []) if glyph in options), [glyph])
        choices = {}
        for candidate in protected:
            rule = literal.difference(literal.triple(predicted), candidate)
            if rule is not None and turn and orientations[panel][position] == 1:
                coordinate, old, new = rule
                rule = coordinate, turn[old], turn[new]
            if rule is not None:
                choices[rule] = panel, glyph, candidate
        all_options[key] = choices
    return all_options


def three_assignments_possible(arrows):
    for (p, x, u), (q, y, v) in ((arrows[i], arrows[j]) for i, j in ((0, 1), (0, 2), (1, 2))):
        if p == q and ((x == y) != (u == v)):
            return False
    return True


def run():
    start, tick = literal.stamp(), perf_counter()
    expected = json.loads((literal.RESULTS / "orbit_bound.json").read_text())
    body, facing, coordinates, _ = literal.read_native()
    rotation = triangle_turns(coordinates, facing)
    atlas = literal.atlas_rows(None)
    events, menu, _ = reference_geometry(body, atlas)
    assert len(menu) == expected["distinct_active_signatures_per_frame"]
    groups = literal.permutation_blocks(body, facing, atlas)
    report = {}
    for frame, turn in zip(FRAMES, (None, rotation["direction_turn"])):
        options = possible_events(events, groups, facing, turn)
        total_events = sum(map(len, options.values()))
        assert total_events == expected["potential_events"][frame]
        triples = compatible = 0
        for training, _, pairs, _ in menu:
            train_rules = set().union(*(options[x] for x in training))
            for left, right in pairs:
                rules = train_rules & set().union(*(options[x] for x in left))
                rules.intersection_update(set().union(*(options[x] for x in right)))
                for rule in rules:
                    choices = [tuple(options[e][rule] for e in names if rule in options[e])
                               for names in (training, left, right)]
                    for assignments in product(*choices):
                        triples += 1
                        compatible += three_assignments_possible(assignments)
        assert triples == expected["conditions"][frame].get("triples", 0)
        assert compatible == expected["conditions"][frame].get("feasible_triples", 0)
        assert compatible == 0
        report[frame] = {"allowed_site_events": total_events, "triples": triples, "compatible": compatible}
    assert expected["assignment_replay"]["exact_maximum_if_completed"] == 0
    write("replay_orbit.json", {"scores": report, "native_half_turn": rotation, "menu_exact_maximum": 0},
          start, tick)


if __name__ == "__main__":
    run()
