"""Certify a radius-two reset neighborhood without constructing Eye plaintext."""

from collections import Counter
from itertools import combinations, product
from math import comb
import signal
from time import perf_counter, process_time

import replay
from one_swap import START_GLYPH, switched
from trial import (
    ALPHABET, CSV_PATH, FIXED_START, J, JSON_PATH, KEYWORDS, NOTE, ORDINARY, PLANT_PHRASES,
    RESULTS, WIDTH, reset, utc, write_json,
)


CPU_LIMIT = 300


def prefix_layers(bodies):
    """Keep distinct paths at each clock, in natural body order."""
    earlier = {(): 0}
    layers = []
    for stop in range(1, max(map(len, bodies)) + 1):
        paths = {body[:stop]: None for body in bodies if len(body) >= stop}
        layer = [(earlier[path[:-1]], path[-1], path) for path in paths]
        earlier = {path: index for index, path in enumerate(paths)}
        layers.append(layer)
    return layers


def location_conflict(deck, layers, width, moves):
    positions = [0] * len(deck)
    for position, glyph in enumerate(deck):
        positions[glyph] = position
    states = [positions]
    for layer in layers:
        next_states = []
        for parent, glyph, path in layer:
            loc = states[parent]
            site = loc[glyph]
            if width <= site < 2 * width:
                return path, site
            action = moves[site]
            next_states.append([action[old] for old in loc])
        states = next_states
    return None


def physical_conflict(deck, paths_by_length, width, actions):
    states = {(): deck}
    for paths in paths_by_length:
        next_states = {}
        for path in paths:
            prior = states[path[:-1]]
            index = prior.index(path[-1])
            if width <= index < 2 * width:
                return path, index
            following = [0] * len(deck)
            for old, new in enumerate(actions[index]):
                following[new] = prior[old]
            next_states[path] = following
        states = next_states
    return None


def physical_paths(physical):
    return [
        tuple(dict.fromkeys(stream[:stop] for stream in physical if len(stream) >= stop))
        for stop in range(1, max(map(len, physical)) + 1)
    ]


def action_tables(width, h):
    j = 2 * width
    loc, physical = {}, {}
    for site in (*range(width), j):
        deck = list(range(j + 1))
        if site == j:
            sources = [(index, index) for index in range(j + 1) if index not in (h, width + h, j)]
            sources += [(h, j), (j, width + h), (width + h, h)]
        else:
            sources = [(i, width + (i + site + 1) % width) for i in range(width)]
            sources += [(i + width, i) for i in range(width)] + [(j, j)]
        for old, new in sources:
            deck[old] = new
        loc[site] = deck
        physical[site] = replay.direct_permutation(site, h, width)
        assert loc[site] == physical[site]
    return loc, physical


def support_pairs(deck, fixed, failure, layers):
    free = set(range(len(deck))) - {fixed}
    if failure is None:
        return list(combinations(sorted(free), 2))
    glyphs = set(failure[0])
    # Keep every earlier path unchanged too, so the count goes at the first
    # failure clock even if another body would otherwise fail sooner.
    for layer in layers[:len(failure[0]) - 1]:
        glyphs.update(glyph for _, glyph, _ in layer)
    affected = {site for site in free if deck[site] in glyphs}
    outside = free - affected
    pairs = list(combinations(sorted(affected), 2))
    pairs.extend((left, right) for left in sorted(affected) for right in sorted(outside))
    return pairs


def full_neighborhood(deck):
    pairs = tuple(combinations(range(len(deck)), 2))
    near = {tuple(switched(deck, a, b)) for a, b in pairs} | {tuple(deck)}
    return near | {tuple(switched(row, a, b)) for row in near for a, b in pairs}


def nominal_radius_two(n):
    return 1 + comb(n, 2) + 2 * comb(n, 3) + 3 * comb(n, 4)


def tiny_controls():
    width = 2
    j = 2 * width
    opener = width
    deck = tuple(range(j + 1))
    tail_menu = list(product(range(j + 1), repeat=3))
    full = full_neighborhood(deck)
    assert len(full) == nominal_radius_two(j + 1)
    verified = 0
    for h in range(width):
        loc, direct = action_tables(width, h)
        for tail in tail_menu:
            for bodies in [((opener, *tail),), ((opener, *tail), (opener, *reversed(tail)))]:
                layers = prefix_layers(bodies)
                independent = physical_paths(bodies)
                wanted = {row for row in full
                          if physical_conflict(row, independent, width, direct) is None}
                found = set()
                for d in (*range(width), j):
                    first = switched(deck, opener, d)
                    failure = location_conflict(first, layers, width, loc)
                    if failure is None:
                        found.add(tuple(first))
                    pairs = support_pairs(first, d, failure, layers)
                    checked = {frozenset(pair) for pair in pairs}
                    for pair in combinations([site for site in range(j + 1) if site != d], 2):
                        if frozenset(pair) not in checked:
                            pruned = switched(first, *pair)
                            other = physical_conflict(pruned, independent, width, direct)
                            assert other is not None and len(other[0]) == len(failure[0])
                    for pair in pairs:
                        second = switched(first, *pair)
                        if location_conflict(second, layers, width, loc) is None:
                            found.add(tuple(second))
                assert found == wanted, (h, bodies)
                verified += 1
    return {"packets": verified, "unpruned_resets_per_packet": len(full)}


def full_controls():
    count = 0
    for keyword, h, route, kind in product(KEYWORDS, (0, ALPHABET.index("K")),
                                           (0, J), ("disjoint", "three_cycle")):
        deck = reset(keyword, tuple(range(J + 1)))
        first = switched(deck, START_GLYPH, route)
        second_pair = (7, WIDTH + 3) if kind == "disjoint" else (START_GLYPH, 7)
        second = switched(first, *second_pair)
        opener = ORDINARY[route] if route < WIDTH else " "
        glyphs = [
            tuple(replay.encode((opener + phrase)[:FIXED_START], second, ORDINARY, h)[0])
            for phrase in PLANT_PHRASES
        ]
        assert all(body[0] == START_GLYPH for body in glyphs)
        layers = prefix_layers(glyphs)
        paths = physical_paths(glyphs)
        moves, direct = action_tables(WIDTH, h)
        assert location_conflict(second, layers, WIDTH, moves) is None
        assert physical_conflict(second, paths, WIDTH, direct) is None
        failure = location_conflict(first, layers, WIDTH, moves)
        assert failure == physical_conflict(first, paths, WIDTH, direct)
        allowed = {frozenset(pair) for pair in support_pairs(first, route, failure, layers)}
        assert frozenset(second_pair) in allowed
        count += 1
    return count


def eye_counts(bodies, reconstructed, rank_of):
    layers = prefix_layers(bodies)
    paths = physical_paths(reconstructed)
    clusters = {"original_h": Counter(), "other_h": Counter()}
    directly_failed = {"original_h": Counter(), "other_h": Counter()}
    closure_failed = {"original_h": Counter(), "other_h": Counter()}
    readability_sites = (*range(WIDTH), J)
    total = nominal_radius_two(J + 1)
    pairs_per_d = comb(J, 2)
    rank_66 = rank_of[START_GLYPH]
    for keyword, h in product(KEYWORDS, range(WIDTH)):
        category = "original_h" if h in (0, ALPHABET.index("K")) else "other_h"
        baseline = reset(keyword, tuple(range(J + 1)))
        origin = baseline.index(rank_66)
        assert WIDTH <= origin < J
        moves, direct = action_tables(WIDTH, h)
        first_pruned = total - len(readability_sites) * (1 + pairs_per_d)
        clusters[category]["first_read_pruned"] += first_pruned
        for d in readability_sites:
            first = switched(baseline, origin, d)
            failure = location_conflict(first, layers, WIDTH, moves)
            assert failure == physical_conflict(first, paths, WIDTH, direct)
            pairs = support_pairs(first, d, failure, layers)
            pruned = pairs_per_d - len(pairs)
            clusters[category]["support_pruned"] += pruned
            if failure is not None:
                clock = len(failure[0]) - 1
                closure_failed[category][clock] += pruned
                directly_failed[category][clock] += 1
            else:
                assert pruned == 0
                clusters[category]["compatible"] += 1
            for pair in pairs:
                second = switched(first, *pair)
                failure = location_conflict(second, layers, WIDTH, moves)
                assert failure == physical_conflict(second, paths, WIDTH, direct)
                if failure is None:
                    clusters[category]["compatible"] += 1
                else:
                    directly_failed[category][len(failure[0]) - 1] += 1
    for category, counts in clusters.items():
        counts["directly_rejected"] = sum(directly_failed[category].values())
        counts.setdefault("compatible", 0)
        h_values = 2 if category == "original_h" else WIDTH - 2
        assert sum(counts.values()) == len(KEYWORDS) * h_values * total
    return clusters, directly_failed, closure_failed


def cap(signum, frame):
    raise TimeoutError("W140 two-swap validation reached 300 CPU seconds")


def main():
    assert "## Follow-up — Extend the canonical certificate" in NOTE.read_text(encoding="utf-8")
    started = utc()
    wall, cpu = perf_counter(), process_time()
    signal.signal(signal.SIGPROF, cap)
    signal.setitimer(signal.ITIMER_PROF, CPU_LIMIT)
    tiny = tiny_controls()
    full = full_controls()
    csv_raw, physical_raw = replay.read_physical(CSV_PATH, JSON_PATH)
    chart = tuple(sorted(set().union(*(row[1:] for row in csv_raw))))
    rank_of = {card: index for index, card in enumerate(chart)}
    primary = [tuple(rank_of[card] for card in raw[1:FIXED_START + 1]) for raw in csv_raw]
    independent = [tuple(chart.index(card) for card in raw[1:FIXED_START + 1])
                   for raw in physical_raw]
    counts, direct_by_clock, support_by_clock = eye_counts(primary, independent, rank_of)
    signal.setitimer(signal.ITIMER_PROF, 0)
    write_json(RESULTS / "two_swaps.json", {
        "utc_start": started, "utc_end": utc(), "wall_seconds": perf_counter() - wall,
        "cpu_seconds": process_time() - cpu, "cpu_cap": CPU_LIMIT,
        "tiny_controls": tiny, "full_size_packets": full, "opening_width": FIXED_START,
        "total_radius_two_per_reset_and_h": nominal_radius_two(J + 1),
        "counts": counts, "direct_by_clock": direct_by_clock, "support_by_clock": support_by_clock,
    })
    print(counts)
    print(direct_by_clock)


if __name__ == "__main__":
    main()
