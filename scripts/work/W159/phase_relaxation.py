"""Check per-symbol position phases without recovering phases or plaintext."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from random import Random
import signal
from time import perf_counter

import replay
from trial import (ALPHABET, KEYWORDS, NAMES, NOTE, NULL_COUNT, PACKET_LENGTHS, ROOT, SEED,
                   key_order, null_packet, read_eye, route_maps, split_rank)
from rank_transfer import pin, write


EXTRA_TITLES = ("THESALT", "OURMATTER", "HERMESBIRD", "WHITEEAGLE", "THEGREENLION", "REDLION",
                "CELESTIALRUBY", "MAGNESIA", "THEVESSELOFTHEPHILOSOPHERS", "OURBLESSEDSTONE",
                "PHILOSOPHERSSTONE")
PROTOCOL_HEADER = "### Follow-up 2 as fixed before running\n"
RESULT = ROOT / "results/work/W159/phase_relaxation.json"


def routes():
    for keyword in KEYWORDS + EXTRA_TITLES:
        order = key_order(keyword)
        yield keyword + "/reused", (order, order)
        yield keyword + "/reversed", (order, order[::-1])


def check_phases(tape, orders, ranking, block_for_glyph):
    _, inverse = route_maps(len(tape), orders)
    forced = defaultdict(list)
    for source, cipher_at in enumerate(inverse):
        glyph = tape[cipher_at]
        block, tag, width = split_rank(ranking[glyph])
        forced[block].append((source, cipher_at, glyph, (tag - source) % width))

    physical = replay.grid_inverse(tape, orders)
    by_block = defaultdict(list)
    for index, glyph in enumerate(physical):
        block, values = block_for_glyph[glyph]
        by_block[block].append((index, glyph, values))
    minima, incompatible = {}, []
    for block, choices in forced.items():
        occurrences = by_block[block]
        width = len(occurrences[0][2])
        scores = [sum(values[(index + phase) % width] == glyph
                      for index, glyph, values in occurrences) for phase in range(width)]
        phase_counts = Counter(choice[3] for choice in choices)
        assert scores == [phase_counts[phase] for phase in range(width)]
        assert [(entry[0], entry[2]) for entry in choices] == [(i, glyph) for i, glyph, _ in occurrences]
        minima[block] = len(choices) - max(scores)
        if minima[block]:
            pair = next((a, b) for a, b in combinations(choices, 2) if a[3] != b[3])
            incompatible.append({"block": block, "sites": pair})
    return {"incompatible_blocks": len(incompatible), "minimum_tag_changes": sum(minima.values()),
            "first_conflict": incompatible[0] if incompatible else None}


def lookup(chart):
    pools = list(replay.letter_codes(chart, ALPHABET).values())
    ranking = {glyph: rank for rank, glyph in enumerate(chart)}
    blocks = {glyph: (block, values) for block, values in enumerate(pools) for glyph in values}
    return pools, ranking, blocks


def planted_controls(menu):
    rng = Random(SEED + 200_000)
    pools, ranking, blocks = lookup(tuple(range(83)))
    checks = Counter()
    for _, orders in menu:
        for length in PACKET_LENGTHS:
            phases = [rng.randrange(len(pool)) for pool in pools]
            indices = rng.choices(range(len(pools)), k=length)
            source = [pools[block][(i + phases[block]) % len(pools[block])]
                      for i, block in enumerate(indices)]
            legal = replay.grid_encode(source, orders)
            assert check_phases(legal, orders, ranking, blocks)["minimum_tag_changes"] == 0
            pairs = []
            for block in range(len(pools)):
                sites = [i for i, b in enumerate(indices) if b == block]
                if len(sites) >= 3:
                    pairs = [(a, b) for a, b in combinations(sites, 2) if source[a] != source[b]]
                    if pairs:
                        break
            a, b = pairs[0]
            modified = source.copy()
            modified[a], modified[b] = modified[b], modified[a]
            corrupt = replay.grid_encode(modified, orders)
            assert Counter(corrupt) == Counter(legal)
            checks["positive_bodies"] += 1
            assert check_phases(corrupt, orders, ranking, blocks)["minimum_tag_changes"] > 0
            checks["same_histogram_rejections"] += 1
    return dict(checks)


def packet_checks(packet, menu, ranking, blocks):
    return {name: {message: check_phases(body, orders, ranking, blocks)
                   for message, body in zip(NAMES, packet)} for name, orders in menu}


def main():
    signal.alarm(120)
    started = perf_counter()
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split(PROTOCOL_HEADER, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    menu = list(routes())
    assert len(menu) == len(dict(menu)) == 30
    controls = planted_controls(menu)
    _, eyes, chart = read_eye()
    _, ranking, blocks = lookup(chart)
    rng = Random(SEED + 200_001)
    seeds = [rng.getrandbits(64) for _ in range(NULL_COUNT)]
    results = {}
    for frame, bodies in (("keep_66", eyes), ("drop_66", [body[1:] for body in eyes])):
        eye = packet_checks(bodies, menu, ranking, blocks)
        nulls = []
        for seed in seeds:
            packet, attempts = null_packet(bodies, seed)
            checks = packet_checks(packet, menu, ranking, blocks)
            nulls.append({"seed": seed, "attempts": attempts,
                          "minimum_tag_changes": {name: [row["minimum_tag_changes"]
                                                       for row in rows.values()]
                                                  for name, rows in checks.items()}})
        results[frame] = {"eye": eye, "nulls": nulls}
    write(RESULT, {"protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
                   "implementation": pin(ROOT / "scripts/work/W159/phase_relaxation.py"),
                   "routes": dict(menu), "controls": controls, "frames": results})
    print({"controls": controls, "seconds": round(perf_counter() - started, 6),
           "compatible_eye_bodies": {frame: sum(not row["minimum_tag_changes"]
                                               for rows in info["eye"].values() for row in rows.values())
                                      for frame, info in results.items()}})
    signal.alarm(0)


if __name__ == "__main__":
    main()
