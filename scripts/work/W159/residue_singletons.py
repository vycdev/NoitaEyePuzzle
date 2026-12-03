"""Certify forced singletons for a supplied route and position-tag pools."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from math import gcd
from random import Random
import signal
from time import perf_counter

import replay
from phase_relaxation import EXTRA_TITLES
from trial import KEYWORDS, NAMES, NOTE, PACKET_LENGTHS, ROOT, SEED, key_order, read_eye, route_maps
from rank_transfer import pin


PROTOCOL_HEADER = "### Follow-up 4 as fixed before running\n"


def all_routes():
    for title in KEYWORDS + EXTRA_TITLES:
        order = key_order(title)
        choices = (("forward", order), ("reverse", order[::-1]))
        for (first, left), (second, right) in product(choices, repeat=2):
            yield f"{title}/{first}/{second}", (left, right)


def packet_gcds(packet, orders, chart):
    combined, independently_combined = dict.fromkeys(chart, 0), dict.fromkeys(chart, 0)
    records = defaultdict(list)
    singleton_counts = []
    for name, tape in zip(NAMES, packet):
        _, inverse = route_maps(len(tape), orders)
        by_glyph = defaultdict(list)
        for index, cipher_at in enumerate(inverse):
            by_glyph[tape[cipher_at]].append(index)
        physical = replay.grid_inverse(tape, orders)
        physical_positions = {glyph: [i for i, value in enumerate(physical) if value == glyph]
                              for glyph in chart}
        local = Counter()
        for glyph in chart:
            positions = by_glyph[glyph]
            assert positions == physical_positions[glyph]
            for a, b in zip(positions, positions[1:]):
                gap = b - a
                local[glyph] = gcd(local[glyph], gap)
                new_gcd = gcd(combined[glyph], gap)
                if new_gcd != combined[glyph]:
                    records[glyph].append([name, a, b, inverse[a], inverse[b]])
                    combined[glyph] = new_gcd
            independent = physical_positions[glyph]
            from_origin = gcd(*(index - independent[0] for index in independent[1:]))
            assert from_origin == local[glyph]
            independently_combined[glyph] = gcd(independently_combined[glyph], from_origin)
        singleton_counts.append(sum(value == 1 for value in local.values()))
    assert independently_combined == combined

    stored = []
    for glyph in (glyph for glyph in chart if combined[glyph] == 1):
        gaps = []
        for name, a, b, i, j in records[glyph]:
            body = packet[NAMES.index(name)]
            forward, _ = route_maps(len(body), orders)
            assert body[i] == body[j] == glyph and forward[i] == a and forward[j] == b
            gaps.append(b - a)
        assert gcd(*gaps) == 1
        if len(stored) < 30:
            stored.append([glyph, records[glyph]])
    return combined, singleton_counts, stored


def controls(routes):
    rng = Random(SEED + 300_000)
    chart = tuple(range(83))
    counts = Counter()
    for _, orders in routes:
        shuffled = list(chart)
        rng.shuffle(shuffled)
        sizes = (5,) * 13 + (3,) * 4 + (2,) * 3
        pools, start = [], 0
        for size in sizes:
            pools.append(shuffled[start:start + size])
            start += size
        width_for_glyph = {glyph: len(pool) for pool in pools for glyph in pool}
        positive, negative, forced = [], [], []
        for length in PACKET_LENGTHS:
            shuffled_tags = [rng.sample(pool, len(pool)) for pool in pools]
            classes = rng.choices(range(len(pools)), k=length)
            for index in (0, 5, 10, 15):
                classes[index] = 0
            classes[6] = 1
            source = [shuffled_tags[block][i % len(pools[block])] for i, block in enumerate(classes)]
            clean = replay.grid_encode(source, orders)
            forced.append(source[0])
            source[5], source[6] = source[6], source[5]
            corrupt = replay.grid_encode(source, orders)
            assert Counter(clean) == Counter(corrupt)
            positive.append(clean)
            negative.append(corrupt)

        observed, _, _ = packet_gcds(positive, orders, chart)
        assert all(gap % width_for_glyph[glyph] == 0 for glyph, gap in observed.items())
        damaged, _, _ = packet_gcds(negative, orders, chart)
        assert all(damaged[glyph] == 1 for glyph in forced)
        for glyph, corrupt in zip(forced, negative):
            source = replay.grid_inverse(corrupt, orders)
            positions = [i for i, value in enumerate(source) if value == glyph]
            assert positions[0] == 0 and gcd(*positions[1:]) == 1
        counts["arbitrarily_named_legal_packets"] += 1
        counts["same_histogram_rejections"] += len(forced)

    for length in range(7):
        for tape in product(range(3), repeat=length):
            for width in range(2, 6):
                for glyph in range(3):
                    positions = [i for i, value in enumerate(tape) if value == glyph]
                    gap = gcd(*(b - a for a, b in zip(positions, positions[1:])))
                    assert (gap % width == 0) == (len({i % width for i in positions}) <= 1)
                    counts["tiny_glyph_width_checks"] += 1
    return dict(counts)


def grade(frame, bodies, chart, routes, receipt):
    cases = {}
    for name, orders in routes:
        values, by_body, witnesses = packet_gcds(bodies, orders, chart)
        cases[name] = {"orders": orders, "singleton_labels": sum(value == 1 for value in values.values()),
                       "single_body_singletons": dict(zip(NAMES, by_body)), "witnesses": witnesses}
    target = ROOT / f"results/work/W159/residue_singletons_{frame}.json"
    data = {**receipt, "frame": frame, "cases": cases}
    target.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    return min(case["singleton_labels"] for case in cases.values()), max(case["singleton_labels"]
                                                                         for case in cases.values())


def main():
    signal.alarm(120)
    started = perf_counter()
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split(PROTOCOL_HEADER, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    routes = list(all_routes())
    assert len(routes) == len(dict(routes)) == 60
    checked = controls(routes)
    _, eyes, chart = read_eye()
    assert len(set(glyph for body in eyes for glyph in body)) == len(chart) == 83
    receipt = {"protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
               "implementation": pin(ROOT / "scripts/work/W159/residue_singletons.py"),
               "controls": checked}
    kept = grade("keep_66", eyes, chart, routes, receipt)
    cut = [body[1:] for body in eyes]
    assert set(glyph for body in cut for glyph in body) == set(chart)
    dropped = grade("drop_66", cut, chart, routes, receipt)
    print({"controls": checked, "keep_66": kept, "drop_66": dropped,
           "seconds": round(perf_counter() - started, 6)})
    signal.alarm(0)


if __name__ == "__main__":
    main()
