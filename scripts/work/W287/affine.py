"""Screen rank support for every common affine clock on the four literal rings."""

import random
import time
from collections import Counter

from passages import PASSAGES
from support import ORDERS, RANKS, SIGN_COUNT, SIZE, forward_tables, inverse_tables, preimages
from trial import (ALPHABET, NAMES, NULL_SEED, PALETTE, RESULTS, protocol_digest,
                   read_eye, write_json)

STEPS = tuple(range(1, 42))
DEADLINE_SECONDS = 1800


def packed_columns(inverse):
    """Map glyph and clock offset to a vector of preimage bits over all origins."""
    size = len(inverse)
    offsets = tuple(k * size for k in range(size))
    word_bits = size * size
    columns = []
    for column in zip(*inverse):
        packed = sum(1 << (offset + rank) for offset, rank in zip(offsets, column))
        turns = []
        for offset in offsets:
            low_bits = packed & ((1 << offset) - 1)
            turns.append((packed >> offset) | (low_bits << (word_bits - offset)))
        columns.append(tuple(turns))
    return tuple(columns)


def packed_supports(columns, observations):
    size = len(columns)
    masks = 0
    for offset, glyph in observations:
        masks |= columns[glyph][offset]
    lane_mask = (1 << size) - 1
    return [bin((masks >> (origin * size)) & lane_mask).count("1") for origin in range(size)]


def direct_supports(double_rows, observations):
    size = len(double_rows) // 2
    return [len({double_rows[origin + offset][glyph] for offset, glyph in observations})
            for origin in range(size)]


def observations(body, step, size):
    return tuple(((position * step) % size, glyph) for position, glyph in enumerate(body))


def tiny_controls():
    cases = 0
    size = 5
    for multiplier in range(1, size):
        forward = [tuple((multiplier * rank + clock) % size for rank in range(size))
                   for clock in range(size)]
        inverse = [tuple(row.index(glyph) for glyph in range(size)) for row in forward]
        columns = packed_columns(inverse)
        for change in range(size):
            for step in range(size):
                for length in (1, 5, 6, 11):
                    body = tuple((t*t + change*t + change) % size for t in range(length))
                    masks = packed_supports(columns, observations(body, step, size))
                    # Here use the defining affine forward equation with no inverse tables.
                    direct = []
                    for origin in range(size):
                        found = {(cipher - origin - step*t) * pow(multiplier, -1, size) % size
                                 for t, cipher in enumerate(body)}
                        direct.append(len(found))
                    assert masks == direct
                    cases += size
    return cases


def plant(rank_stream, order, mask, step, phase):
    forward = forward_tables(order, mask)
    reflected = forward_tables(order, 15 ^ mask)
    cipher = tuple(forward[(phase + step * t) % SIZE][rank]
                   for t, rank in enumerate(rank_stream))
    assert cipher == tuple(reflected[(-phase - step * t) % SIZE][rank]
                           for t, rank in enumerate(rank_stream))
    inverse = inverse_tables(order, mask)
    separate = [preimages(row) for row in forward]
    obs = observations(cipher, step, SIZE)
    supports = packed_supports(packed_columns(inverse), obs)
    assert supports == direct_supports(separate * 2, obs)
    assert supports[phase] == len(set(rank_stream))
    return supports[phase]


def plant_controls():
    random_source = random.Random(NULL_SEED + 2)
    prose = []
    for language, passages in enumerate(PASSAGES):
        for mask in range(SIGN_COUNT):
            order = random_source.choice(ORDERS)
            phase = random_source.randrange(SIZE)
            step = random_source.randrange(1, SIZE)
            ranks = [ALPHABET.index(c) for c in passages[mask % len(passages)] if c in PALETTE]
            support = plant(ranks, order, mask, step, phase)
            assert support <= 30
            prose.append({"language": ("EN", "FI")[language], "mask": mask,
                          "support": support, "step": step})
    palette = {step: plant(RANKS * 2, (2, 0, 3, 1), 13, step, 81)
               for step in (0, 1, 41, 42, 82)}
    assert set(palette.values()) == {83}
    return {"tiny_origin_checks": tiny_controls(), "prose": prose, "full_palette": palette,
            "full_size_origin_checks": SIZE * (len(prose) + len(palette))}


def scan(source, physical):
    begin = time.perf_counter()
    chart = sorted({glyph for row in source for glyph in row[1:]})
    numeric = [tuple(chart.index(glyph) for glyph in row[1:]) for row in source]
    physical_body = [tuple(sum(label < glyph for label in chart) for glyph in panel.glyphs[1:])
                     for panel in physical]
    stationary = [len(set(row)) for row in numeric]
    for panel, support in zip(physical_body, stationary):
        assert support == sum(label in panel for label in RANKS)
    panels_by_step = {step: [
        (observations(body, step, SIZE), observations(independent, step, SIZE))
        for body, independent in zip(numeric, physical_body)
    ] for step in STEPS}
    profiles = {step: [Counter() for _ in NAMES] for step in STEPS}
    for menu_index, (order, mask) in enumerate(
        (order, mask) for order in ORDERS for mask in range(SIGN_COUNT)
    ):
        if time.perf_counter() - begin > DEADLINE_SECONDS:
            break
        columns = packed_columns(inverse_tables(order, mask))
        independent = [preimages(row) for row in forward_tables(order, mask)] * 2
        for step in STEPS:
            for (here, reference), profile in zip(panels_by_step[step], profiles[step]):
                supports = packed_supports(columns, here)
                assert supports == direct_supports(independent, reference), (order, mask, step)
                profile.update(supports)
    else:
        menu_index += 1
    expected = len(ORDERS) * SIGN_COUNT
    completed = menu_index == expected
    by_step = {
        step: {
            name: {"min_support": min(profile, default=None),
                   "through_30": sum(n for k, n in profile.items() if k <= 30),
                   "through_40": sum(n for k, n in profile.items() if k <= 40)}
            for name, profile in zip(NAMES, profiles[step])
        } for step in STEPS
    }
    checked = sum(sum(profile.values()) for step in STEPS for profile in profiles[step])
    assert checked == menu_index * len(NAMES) * len(STEPS) * SIZE
    return {"complete": completed, "orders_by_sign_masks_covered": menu_index,
            "positive_steps": STEPS, "menu_per_body": expected * len(STEPS) * SIZE,
            "independently_checked_case_count": checked,
            "stationary_support": dict(zip(NAMES, stationary)), "by_step": by_step,
            "scan_seconds": time.perf_counter() - begin}


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 2 as fixed before running")
    controls = plant_controls()
    source, physical, pins = read_eye()
    result = scan(source, physical)
    write_json(RESULTS / "affine.json", {
        "command": "python3 -B scripts/work/W287/affine.py",
        "protocol_sha256": protocol, "pins": pins, "controls": controls,
        **result, "seconds": time.perf_counter() - begin,
    })
    print("Completed", result["independently_checked_case_count"], "affine support replays.")
    if result["complete"]:
        for name in NAMES:
            print(name, min(result["by_step"][step][name]["min_support"] for step in STEPS),
                  sum(result["by_step"][step][name]["through_40"] for step in STEPS))


if __name__ == "__main__":
    main()
