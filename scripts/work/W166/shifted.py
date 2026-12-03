"""Check intact crib blocks at arbitrary offsets and certify duplicate limits."""

import json
import random
import time
from collections import defaultdict
from itertools import combinations

from screen import (
    BODY_NAMES, LAWS, LINES, RESULT_DIR, bodies_from_csv, bodies_from_physical_rows,
    crib, evaluate, incidence_crib, letters, plant, replay,
)

SHIFTED_LAWS = (*LAWS, "initial_sentinel")
LOCAL_SPANS = ("training", "places", "attached")


def windows(packet, width):
    for panel, body in enumerate(packet):
        for offset in range(len(body) - width + 1):
            yield (panel, offset), body[offset:offset + width]


def repeated_length(left, right):
    """Return the largest matching contiguous span and one pair of starts."""
    previous = [0] * (len(right) + 1)
    best = (0, 0, 0)
    for i, x in enumerate(left, 1):
        row = [0] + [previous[j - 1] + 1 if x == y else 0 for j, y in enumerate(right, 1)]
        for j, value in enumerate(row):
            if value > best[0]:
                best = (value, i - value, j - value)
        previous = row
    return best


def repeated_length_by_sets(left, right):
    low, high = 0, min(len(left), len(right))
    while low < high:
        width = (low + high + 1) // 2
        left_windows = {left[i:i + width] for i in range(len(left) - width + 1)}
        if any(right[j:j + width] in left_windows for j in range(len(right) - width + 1)):
            low = width
        else:
            high = width - 1
    return low


def pair_bounds(packet):
    bounds = []
    for a, b in combinations(range(len(packet)), 2):
        left, right = packet[a], packet[b]
        aligned = next((i for i, (x, y) in enumerate(zip(left, right)) if x != y),
                       min(len(left), len(right)))
        length, start_a, start_b = repeated_length(left, right)
        assert length == repeated_length_by_sets(left, right)
        assert left[start_a:start_a + length] == right[start_b:start_b + length]
        bounds.append({
            "bodies": [BODY_NAMES[a], BODY_NAMES[b]], "equal_prefix": aligned,
            "equal_run": length, "run_starts": [start_a, start_b],
        })
    return bounds


def local_windows(packet, replay_packet, pairs):
    # Precompute the source equalities for a check that never infers a chart.
    edges = [(pairs.index(pair), i) for i, pair in enumerate(pairs) if pairs.index(pair) != i]
    distinct_count = len(set(pairs))
    accepted = {}
    injective = 0
    searched = 0
    for site, glyphs in windows(packet, len(pairs)):
        panel, start = site
        alternate = replay_packet[panel][start:start + len(pairs)]
        occupation = set(zip(pairs, glyphs))
        functional = len(occupation) == distinct_count
        assert functional == all(alternate[a] == alternate[b] for a, b in edges)
        inverse = functional and len({glyph for _, glyph in occupation}) == distinct_count
        assert inverse == (functional and len(set(alternate)) == distinct_count)
        searched += 1
        if functional:
            accepted[site] = (glyphs, inverse)
            injective += inverse
    return accepted, {"windows": searched, "functional": len(accepted), "injective": injective}


def site_counts(packet, width):
    return [max(0, len(body) - width + 1) for body in packet]


def all_layout_count(a_counts, b_counts, c_counts):
    return sum(a_counts[a] * b_counts[b] * c_counts[c]
               for a in range(9) for b in range(9) for c in range(9) if len({a, b, c}) == 3)


def suffix_views(packet, sites):
    return tuple(packet[panel][start:] for panel, start in sites)


def report_site(sites):
    return [[BODY_NAMES[panel], start] for panel, start in sites]


def scan(lines, packet, replay_packet, law):
    plan = crib(lines, law)
    alternate = incidence_crib(lines, law)
    assert plan == alternate
    attached = plan.training + plan.fourth + plan.music_attached
    places = plan.training + plan.fourth
    local = [local_windows(packet, replay_packet, span) for span in (plan.training, places, attached)]
    accepted, _ = local[0]
    a_counts, b_counts, c_counts = [site_counts(packet, n) for n in
                                    (len(attached), len(places), len(plan.music_separate))]
    menu_size = all_layout_count(a_counts, b_counts, c_counts)
    streams = defaultdict(list)
    for site, (glyphs, _) in accepted.items():
        streams[glyphs].append(site)
    pairs = {(a, b) for sites in streams.values() for a in sites for b in sites
             if a[0] != b[0] and a[1] < a_counts[a[0]] and b[1] < b_counts[b[0]]}
    # Independent ordered join directly compares all locally legal starts.
    expected = {(a, b) for a, (left, _) in accepted.items() for b, (right, _) in accepted.items()
                if a[0] != b[0] and a[1] < a_counts[a[0]] and b[1] < b_counts[b[0]]
                and left == right}
    assert pairs == expected

    training = [0, 0]
    full = [0, 0]
    floors = [0, 0]
    compatible = []
    for a, b in sorted(pairs):
        for c, c_count in enumerate(c_counts):
            if c in (a[0], b[0]):
                continue
            for offset in range(c_count):
                sites = (a, b, (c, offset))
                primary = evaluate(plan, suffix_views(packet, sites), (0, 1, 2))
                check = replay(alternate, suffix_views(replay_packet, sites), (0, 1, 2))
                assert primary == check and primary.train[0]
                for scope in range(2):
                    training[scope] += primary.train[scope]
                    full[scope] += primary.full[scope]
                    floors[scope] += primary.full[scope] and primary.floors
                if primary.full[0]:
                    compatible.append({"sites": report_site(sites), "injective": primary.full[1],
                                       "predicted_counts": list(map(len, primary.hits))})
    return {
        "widths": dict(zip(LOCAL_SPANS, (len(plan.training), len(places), len(attached)))),
        "single_body": dict(zip(LOCAL_SPANS, (counts for _, counts in local))),
        "layout_menu": menu_size, "training_copy_pairs": len(pairs),
        "training_legal": training, "full_legal": full, "full_with_floors": floors,
        "compatible": compatible,
    }


def moved_plant(lines, law, injective, rng):
    plan = crib(lines, law)
    packet, roles, _ = plant(lines, law, injective, rng)
    widths = (len(plan.training + plan.fourth + plan.music_attached),
              len(plan.training + plan.fourth), len(plan.music_separate))
    result = list(packet)
    sites = []
    for panel, width in zip(roles, widths):
        original = packet[panel]
        offset = rng.randrange(1, len(original) - width + 1)
        body = list(original[width:width + offset] + original[:width] + original[width + offset:])
        for gap in (offset, offset + width):
            if gap < len(body) and body[gap - 1] == body[gap]:
                i = offset - 1 if gap == offset else gap
                neighbors = {body[j] for j in (i - 1, i + 1) if 0 <= j < len(body)}
                body[i] = rng.choice([glyph for glyph in range(83) if glyph not in neighbors])
        assert all(g != h for g, h in zip(body, body[1:]))
        result[panel] = tuple(body)
        sites.append((panel, offset))
    return tuple(result), tuple(sites)


def replace_glyph(packet, sites):
    """Replace the same label at one or more positions, preserving no doubles."""
    blocked = {packet[p][j] for p, i in sites for j in (i - 1, i, i + 1)
               if 0 <= j < len(packet[p])}
    substitute = next(glyph for glyph in range(83) if glyph not in blocked)
    result = list(packet)
    for p, i in sites:
        body = list(result[p])
        body[i] = substitute
        result[p] = tuple(body)
    return tuple(result)


def rejection_controls(lines, law, packet, sites):
    plan = crib(lines, law)
    alternate = incidence_crib(lines, law)
    (a, start_a), (b, start_b), (c, start_c) = sites
    forced_music = set(plan.training) & set(plan.music_attached) & set(plan.music_separate)
    music_site = next(i for i, pair in enumerate(plan.music_separate) if pair in forced_music)
    repeated = next(i for i, pair in enumerate(plan.training) if plan.training.count(pair) > 1)
    changed_packets = (
        replace_glyph(packet, ((c, start_c + music_site),)),
        replace_glyph(packet, ((a, start_a + repeated), (b, start_b + repeated))),
    )
    train_width = len(plan.training)
    assert changed_packets[1][a][start_a:start_a + train_width] == changed_packets[1][b][start_b:start_b + train_width]
    for changed, expected_training in zip(changed_packets, (True, False)):
        inputs = suffix_views(changed, sites)
        observed = evaluate(plan, inputs, (0, 1, 2))
        assert observed == replay(alternate, inputs, (0, 1, 2))
        assert observed.train[0] == expected_training and not observed.full[0]
    return {"music_site": music_site, "paired_training_site": repeated}


def run():
    started = time.perf_counter()
    lines = tuple(map(letters, LINES))
    rng = random.Random(166011)
    plants = []
    for law in SHIFTED_LAWS:
        for injection in (True, False):
            for _ in range(2):
                packet, sites = moved_plant(lines, law, injection, rng)
                site_names = report_site(sites)
                result = scan(lines, packet, packet, law)
                chosen = next(row for row in result["compatible"] if row["sites"] == site_names)
                assert chosen["predicted_counts"][0] >= 4 and chosen["predicted_counts"][1] >= 2
                assert chosen["injective"] == injection
                plants.append({"law": law, "injective": injection, "sites": site_names,
                               "counts": chosen["predicted_counts"],
                               "negative_checks": rejection_controls(lines, law, packet, sites)})
    eyes = bodies_from_csv()
    other = bodies_from_physical_rows()
    assert eyes == other
    bounds = pair_bounds(eyes)
    result = {
        "eyes": {law: scan(lines, eyes, other, law) for law in SHIFTED_LAWS},
        "pair_bounds": bounds, "plants": plants, "plant_seed": 166011,
        "wall_seconds": time.perf_counter() - started,
    }
    (RESULT_DIR / "shifted.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("eyes", "wall_seconds")}, indent=2))


if __name__ == "__main__":
    run()
