"""Certify alphabet capacity without selecting a chart or a block permutation."""

import json
import random
from collections import Counter
from itertools import combinations, cycle, permutations, product
from time import perf_counter

import replay
import trial


PROFILES = (
    trial.HEAD,
    trial.HEAD + "\"'(),-.:;!?",
    trial.HEAD + "\"'(),-.:;!?0123456789",
    trial.HEAD + "\"'(),-.:;!?0123456789abcdefghijklmno",
)
PALETTES = tuple(frozenset(trial.RANK[char] for char in profile) for profile in PROFILES)
SEED = 20261203284
CLOCKS = tuple(product((1, -1), range(12), (False, True)))
MODULUS = trial.MODULUS
POPCOUNT = tuple(bin(value).count("1") for value in range(1 << 16))


def block_shifts(start, size, sign, phase, restart):
    origin = phase if restart else phase + start
    return tuple((sign * trial.KEY_RANKS[(origin + u) % 12]) % MODULUS for u in range(size))


def stepped_shifts(length, sign, phase, restart):
    clock = cycle(replay.KEY_RANKS)
    for cell in range(length):
        if cell == 0 or (restart and cell % 16 == 0):
            clock = cycle(replay.KEY_RANKS)
            for _ in range(phase):
                next(clock)
        yield (sign * next(clock)) % MODULUS


def hall_shortage(mask_stamps, ranks, allowed):
    """Integer cut certificate on the side of mask classes."""
    assert len(mask_stamps) == len(ranks) <= 16
    multiplicity = Counter(mask_stamps)
    stamps = tuple(sorted(multiplicity))
    reachable = tuple(
        sum(1 << i for i, rank in enumerate(ranks) if (rank - stamp) % MODULUS in allowed)
        for stamp in stamps
    )
    demands = [0] * (1 << len(stamps))
    seen = demands.copy()
    best, witness = 0, 0
    for cut in range(1, len(demands)):
        bit = cut & -cut
        index, partial = bit.bit_length() - 1, cut ^ bit
        demands[cut] = demands[partial] + multiplicity[stamps[index]]
        seen[cut] = seen[partial] | reachable[index]
        shortage = demands[cut] - POPCOUNT[seen[cut]]
        if shortage > best:
            best, witness = shortage, cut
    return best, {
        "stamps": [stamp for i, stamp in enumerate(stamps) if witness & (1 << i)],
        "demand": demands[witness], "compatible_occurrences": POPCOUNT[seen[witness]],
    }


def complementary_cut(mask_stamps, ranks, allowed):
    """Independent integer cut calculation from the side of glyph occurrences."""
    classes = tuple(dict.fromkeys(mask_stamps))
    slots = [mask_stamps.count(stamp) for stamp in classes]
    fits = [{(symbol + stamp) % MODULUS for symbol in allowed} for stamp in classes]
    confined = [0] * (1 << len(classes))
    demand = confined.copy()
    for rank in ranks:
        possibilities = sum(1 << index for index, translated in enumerate(fits) if rank in translated)
        confined[possibilities] += 1
    # Zeta sum counts glyph occurrences with every eligible stamp inside each cut.
    for i, size in enumerate(slots):
        span = 1 << i
        for cut in range(span, len(confined)):
            if cut & span:
                confined[cut] += confined[cut ^ span]
                demand[cut] += size
    return max(needed - available for needed, available in zip(confined, demand))


def verify_witness(witness, shifts, ranks, palette, expected):
    chosen = set(witness["stamps"])
    demand = sum(shift in chosen for shift in shifts)
    translated = {(plain + shift) % MODULUS for plain, shift in product(palette, chosen)}
    neighbours = sum(rank in translated for rank in ranks)
    assert witness["demand"] == demand and witness["compatible_occurrences"] == neighbours
    assert demand - neighbours == expected


def calibration():
    rng = random.Random(SEED)
    tiny_caps = 0
    for i in range(128):
        size = 1 + i % 7
        allowed = frozenset(rng.sample(range(MODULUS), 3 + i % 6))
        stamps = tuple(rng.choices(range(MODULUS), k=size))
        if i % 2:
            encoded = [(rng.choice(sorted(allowed)) + stamp) % MODULUS for stamp in stamps]
            rng.shuffle(encoded)
        else:
            encoded = rng.choices(range(MODULUS), k=size)
        truth = min(
            sum((rank - shift) % MODULUS not in allowed for rank, shift in zip(order, stamps))
            for order in permutations(encoded)
        )
        deficit, witness = hall_shortage(stamps, encoded, allowed)
        assert truth == deficit == complementary_cut(stamps, encoded, allowed)
        verify_witness(witness, stamps, encoded, allowed, deficit)
        assert i % 2 == 0 or deficit == 0
        tiny_caps += deficit > 0
    toy = hall_shortage((0, 0, 1), (0, 1, 1), {0})
    assert toy == (1, {"stamps": [0], "demand": 2, "compatible_occurrences": 1})
    assert toy[0] == complementary_cut((0, 0, 1), (0, 1, 1), {0})

    supplied_blocks, supplied_bodies = 0, 0
    for palette, sign, restart, size in product(PALETTES, (1, -1), (False, True), (16, 17, 22, 31)):
        phase = rng.randrange(12)
        setting = trial.Setting(*rng.choice(trial.ROUTES), sign)
        clock = tuple(stepped_shifts(size, sign, phase, restart))
        plain = rng.choices(sorted(palette), k=size)
        masked = tuple((rank + stamp) % MODULUS for rank, stamp in zip(plain, clock))
        out = tuple(masked[cell] for cell in replay.positions(size, setting.reflected, setting.reverse_ew))
        for start in range(0, size, 16):
            block = out[start:start + 16]
            stamps = block_shifts(start, len(block), sign, phase, restart)
            assert stamps == clock[start:start + 16]
            assert hall_shortage(stamps, block, palette)[0] == complementary_cut(stamps, block, palette) == 0
            supplied_blocks += 1
        supplied_bodies += 1
    return {"exhaustive_tiny_cases": 128, "tiny_positive_deficiencies": tiny_caps,
            "subset_shortage_toy": toy, "supplied_route_bodies": supplied_bodies,
            "supplied_route_blocks": supplied_blocks}


def alphabet_support(profile, sign):
    allowed = frozenset(trial.RANK[char] for char in profile)
    transmitted = {((rank + sign * mask) % MODULUS) for rank, mask in product(allowed, trial.KEY_RANKS)}
    independent = {
        rank for rank in range(MODULUS)
        if any((rank - sign * mask) % MODULUS in allowed for mask in replay.KEY_RANKS)
    }
    assert transmitted == independent
    full_cross = "".join(char * 12 for char in profile)
    test = replay.encode(full_cross, trial.Setting(False, False, sign), trial.ALPHABET, tuple(range(83)), 124)
    assert set(test[1:]) == transmitted
    return sorted(transmitted)


def capacity_bound(rows, capacity):
    count = Counter(glyph for row in rows for glyph in row)
    excess = max(0, len(count) - capacity)
    return {"distinct_glyphs": len(count), "unavoidable_cells": sum(sorted(count.values())[:excess])}


def global_capacity(bodies):
    summaries = []
    for profile, sign in product(PROFILES, (1, -1)):
        support = alphabet_support(profile, sign)
        by_body = [capacity_bound((body,), len(support)) for body in bodies]
        by_pair = [
            {"bodies": [trial.NAMES[i], trial.NAMES[j]], **capacity_bound((bodies[i], bodies[j]), len(support))}
            for i, j in combinations(range(len(bodies)), 2)
        ]
        summaries.append({"profile_size": len(profile), "sign": sign, "support_ranks": support,
                          "capacity": len(support), "body_bounds": by_body, "pair_bounds": by_pair,
                          "full_packet_bound": capacity_bound(bodies, len(support))})
    return summaries


def inspect_clock(clock, palette, bodies, independent_bodies):
    sign, phase, restart = clock
    by_body = []
    best_witness = {"deficit": 0}
    block_count = 0
    for name, body, independent in zip(trial.NAMES, bodies, independent_bodies):
        stepped = tuple(stepped_shifts(len(independent), sign, phase, restart))
        total, by_block = 0, []
        for start in range(0, len(body), 16):
            block = body[start:start + 16]
            other = independent[start:start + 16]
            stamps = block_shifts(start, len(block), sign, phase, restart)
            stepped_block = stepped[start:start + 16]
            assert stamps == stepped_block
            deficit, witness = hall_shortage(stamps, block, palette)
            assert complementary_cut(stepped_block, other, palette) == deficit
            verify_witness(witness, stepped_block, other, palette, deficit)
            if deficit > best_witness["deficit"]:
                best_witness = {"body": name, "start": start, "block_size": len(block),
                                "deficit": deficit, **witness}
            total += deficit
            by_block.append(deficit)
            block_count += 1
        by_body.append({"sum": total, "blocks": by_block})
    totals = [record["sum"] for record in by_body]
    least_pair = sorted(range(len(by_body)), key=totals.__getitem__)[:2]
    return {"sign": sign, "phase": phase, "restart_per_block": restart, "blocks": block_count,
            "best_body_pair": [trial.NAMES[index] for index in least_pair],
            "two_body_deficit": sum(totals[index] for index in least_pair),
            "by_body": by_body, "strongest_witness": best_witness}


def main():
    start_utc, start = trial.now(), perf_counter()
    plants = calibration()
    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    chart = tuple(sorted({glyph for body in glyphs for glyph in body}))
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    bodies = tuple(tuple(chart_rank[glyph] for glyph in body) for body in glyphs)
    physical = tuple(
        tuple(chart.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    assert bodies == physical
    capacity = global_capacity(glyphs)
    profiles = []
    for profile, palette in zip(PROFILES, PALETTES):
        cases = [inspect_clock(clock, palette, bodies, physical) for clock in CLOCKS]
        winner = min(range(len(cases)), key=lambda index: cases[index]["two_body_deficit"])
        profiles.append({"characters": profile, "size": len(palette), "cases": cases,
                         "winning_clock_index": winner, "min_two_body_deficit": cases[winner]["two_body_deficit"]})
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 2 — Bound the alphabet even when the block route is unrestricted\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in ("alphabet_bound.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV)],
               "seed": SEED, "controls": plants, "route_free_capacity": capacity,
               "clock_choice_count": len(CLOCKS), "profiles": profiles}
    trial.dump(trial.RESULT / "alphabet_bound.json", receipt)
    print(json.dumps({"seconds": receipt["seconds"], "controls": plants,
                      "two_body_deficits": [row["min_two_body_deficit"] for row in profiles],
                      "support_capacities": [row["capacity"] for row in capacity]}))


if __name__ == "__main__":
    main()
