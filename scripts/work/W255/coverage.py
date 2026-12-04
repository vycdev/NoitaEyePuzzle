"""Certify out-of-subset cells even when every block may choose its route."""

import json
import random
import time
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path
from string import ascii_lowercase, digits

import post_route
import screen

ALPHABETS = {
    "upper41": frozenset(screen.ALPHABET.index(char) for char in screen.PROSE),
    "extended66": frozenset(index for index, char in enumerate(screen.ALPHABET)
                            if char in screen.PROSE or char in ascii_lowercase + digits),
}
LOCAL_MASKS = tuple(tuple(sign * pitch for pitch in notes)
                    for notes, sign in product(screen.MELODIES, (1, -1)))
POPCOUNT = tuple(bin(value).count("1") for value in range(32))


@lru_cache(maxsize=64)
def forward_domain(shift, allowed):
    return frozenset((rank + shift) % 83 for rank in allowed)


def independent_matching_size(cipher, shifts, allowed):
    """Track only occupied-slot sets reachable by partial matchings."""
    domains = [forward_domain(shift, allowed) for shift in shifts]
    reachable = {0}
    for symbol in cipher:
        masks = [1 << slot for slot, domain in enumerate(domains) if symbol in domain]
        reachable |= {used | bit for used in reachable for bit in masks if used & bit == 0}
    return max(POPCOUNT[mask] for mask in reachable)


@lru_cache(maxsize=65_536)
def hall_deficit(cipher, shifts, allowed):
    """Return a Hall deficit and its ciphertext- or pitch-slot masks."""
    neighbors = [sum(1 << slot for slot, shift in enumerate(shifts)
                     if (symbol - shift) % 83 in allowed) for symbol in cipher]
    unions = [0] * (1 << len(cipher))
    best = (0, 0, 0)
    for subset in range(1, len(unions)):
        last = subset & -subset
        neighborhood = unions[subset ^ last] | neighbors[last.bit_length() - 1]
        unions[subset] = neighborhood
        deficit = POPCOUNT[subset] - POPCOUNT[neighborhood]
        if deficit > best[0]:
            best = (deficit, subset, neighborhood)
    assert best[0] == len(cipher) - independent_matching_size(cipher, shifts, allowed)
    return best


def clean_run_upper(widths, deficits):
    best = 0
    for i, width in enumerate(widths):
        for offset in range(width):
            span = 0
            for step in range(i, len(widths)):
                remaining = widths[step] - (offset if step == i else 0)
                capacity = widths[step] - deficits[step]
                span += min(remaining, capacity)
                if remaining > capacity:
                    break
            best = max(best, span)
    return best


def replay_interval(widths, deficits, bound):
    spans = []
    start = 0
    for width, deficit in zip(widths, deficits):
        spans.append((start, start + width, width - deficit))
        start += width

    def exists(length):
        return any(all(max(0, min(stop, left + length) - max(begin, left)) <= capacity
                       for begin, stop, capacity in spans)
                   for left in range(start - length + 1))

    assert exists(bound) and not exists(bound + 1)


def tiny_controls():
    rng = random.Random((screen.SEED << 16) + 1)
    fixtures = []
    for i in range(240):
        width = 1 + i % 5
        cipher = tuple(rng.randrange(83) for _ in range(width))
        shifts = LOCAL_MASKS[(i // 5) % 4][:width]
        bank = tuple(ALPHABETS.values())[i % 2]
        count, _, _ = hall_deficit(cipher, shifts, bank)
        exact = min(sum((glyph - pitch) % 83 not in bank for glyph, pitch in zip(cipher, route))
                    for route in permutations(shifts))
        assert count == exact
        fixtures.append(count)
    # Both glyphs can use the second pitch slot, and neither can use the first.
    bottleneck = hall_deficit((3, 3), (0, 3), frozenset({0}))
    assert bottleneck == (1, 0b11, 0b10)
    return {"tiny_cases": len(fixtures), "positive_tiny_deficits": sum(x > 0 for x in fixtures),
            "bottleneck": bottleneck}


def supplied_cases():
    rng = random.Random((screen.SEED << 16) + 2)
    plants = []
    for j in range(12):
        setting = screen.PRIMARY[j % 8]
        free = j >= 8
        entries = []
        for i, name in enumerate(screen.NAMES):
            length = 100 + 10 * (i % 5) + (3 * i + j) % 10
            language = (i + j // 2) % 2
            source = (screen.EN, screen.FI)[language][j % 6][:length]
            assert len(source) == length
            mixed = (i + j) % 2 == 1
            if mixed:
                token = f"{i:02} a-b."
                source = source[:12] + token + source[12 + len(token):]
            text = [screen.ALPHABET.index(char) for char in source]
            assert all(value in ALPHABETS["extended66"] for value in text)
            assert mixed == any(value not in ALPHABETS["upper41"] for value in text)
            first_phase = int(setting.west_b and name.startswith("west"))
            deficits = {key: 0 for key in ALPHABETS}
            versions = []
            for block_id, start in enumerate(range(0, length, 5)):
                plain = text[start:start + 5]
                width = len(plain)
                if free:
                    shifts = rng.choice(LOCAL_MASKS)[:width]
                    options = [mask[:width] for mask in LOCAL_MASKS]
                else:
                    notes = screen.MELODIES[(first_phase + block_id) % 2]
                    shifts = tuple(setting.sign * pitch for pitch in notes[:width])
                    options = [shifts]
                route = rng.sample(range(width), width)
                versions.append(int((i + j + block_id) % 2 == 1))
                if versions[-1]:
                    cipher = tuple((plain[slot] + shifts[k]) % 83 for k, slot in enumerate(route))
                    assert [(cipher[route.index(slot)] - shifts[route.index(slot)]) % 83
                            for slot in range(width)] == plain
                else:
                    cipher = tuple((plain[slot] + shifts[slot]) % 83 for slot in route)
                    assert [(cipher[route.index(slot)] - shifts[slot]) % 83
                            for slot in range(width)] == plain
                for label, bank in ALPHABETS.items():
                    deficits[label] += min(hall_deficit(cipher, option, bank)[0] for option in options)
            assert set(versions) == {0, 1}
            assert deficits["extended66"] == 0
            actual_upper = sum(value not in ALPHABETS["upper41"] for value in text)
            assert deficits["upper41"] <= actual_upper
            entries.append({"name": name, "length": length, "language": ("EN", "FI")[language],
                            "actual_outside_41": actual_upper, "deficit": deficits})
        plants.append({"cell": setting.label, "free_per_block": free, "panels": entries})
    return plants


def panel_bound(body, setting, indicator, name, bank, keep_details):
    phase = int(setting is not None and setting.west_b and name.startswith("west"))
    first = 1 + indicator
    widths, deficits, witnesses = [], [], []
    for block_id, begin in enumerate(range(first, len(body), 5)):
        block = body[begin:begin + 5]
        width = len(block)
        if setting is None:
            shifts = [mask[:width] for mask in LOCAL_MASKS]
        else:
            notes = screen.MELODIES[(phase + block_id) % 2]
            shifts = [tuple(setting.sign * pitch for pitch in notes[:width])]
        certificates = [hall_deficit(block, option, bank) for option in shifts]
        deficit = min(entry[0] for entry in certificates)
        widths.append(width)
        deficits.append(deficit)
        if keep_details and deficit:
            # [canonical offset, cipher ranks, [deficit, glyph slots, pitch slots] per mask]
            witnesses.append([begin - 1, block, certificates])
    summary = {"outside_min": sum(deficits), "payload": sum(widths)}
    if keep_details:
        longest = clean_run_upper(widths, deficits)
        replay_interval(widths, deficits, longest)
        summary.update({"longest_inside_upper": longest, "witnesses": witnesses})
    return summary


def scopes():
    for setting in screen.PRIMARY:
        yield setting.label, setting, setting.indicator
    for indicator in (False, True):
        label = "indicator" if indicator else "cell0"
        yield f"free/{label}", None, indicator


def measure(raw, chart, keep_details):
    rank = {label: i for i, label in enumerate(chart)}
    bodies = {name: (None,) + tuple(rank[value] for value in raw[name][1:]) for name in screen.NAMES}
    results = {}
    for cell, setting, ind in scopes():
        scope = {}
        for label, bank in ALPHABETS.items():
            panels = {name: panel_bound(bodies[name], setting, ind, name, bank, keep_details)
                      for name in screen.NAMES}
            scope[label] = {
                "packet_min": sum(panel["outside_min"] for panel in panels.values()),
                "whole_bodies_possible": sum(panel["outside_min"] == 0 for panel in panels.values()),
            }
            if keep_details:
                scope[label]["panels"] = panels
        results[cell] = scope
    return results


def controls_range(controls, eye):
    bounds = {}
    for cell in eye:
        bounds[cell] = {}
        for label in ALPHABETS:
            values = [packet[cell][label]["packet_min"] for packet in controls]
            counts = [packet[cell][label]["whole_bodies_possible"] for packet in controls]
            bounds[cell][label] = {"packet_min_range": [min(values), max(values)],
                                   "whole_bodies_possible_range": [min(counts), max(counts)]}
    return bounds


def main():
    start = time.perf_counter()
    protocol = post_route.protocol_hash("### Follow-up 2 — Bound prose coverage with arbitrary block routes",
                                        "## Results")
    assert [len(bank) for bank in ALPHABETS.values()] == [41, 66]
    tiny = tiny_controls()
    plants = supplied_cases()
    eyes, physical, chart = screen.load_eyes()
    prior_path = screen.RESULTS / "literal.json"
    prior = json.loads(prior_path.read_text(encoding="utf-8"))
    assert chart == prior["chart"]
    result = measure(eyes, chart, True)
    assert result == measure(physical, chart, True)
    cache_after_eye = hall_deficit.cache_info()
    nulls = {}
    for arm, packets in post_route.cohorts(eyes, prior):
        controls = [measure(packet, chart, False) for packet in packets]
        nulls[arm] = controls_range(controls, result)
    receipt = {
        "command": "python3 -B scripts/work/W255/coverage.py",
        "protocol_sha256": protocol, "script": screen.digest(Path(__file__).resolve()),
        "main_receipt": screen.digest(prior_path),
        "subsets": {label: "".join(screen.ALPHABET[i] for i in sorted(bank))
                    for label, bank in ALPHABETS.items()},
        "mask_order": LOCAL_MASKS, "tiny": tiny, "plants": plants,
        "eye": result, "nulls": nulls, "interval_replays_per_input_view": 10 * 2 * len(screen.NAMES),
        "graph_replays_through_eyes": cache_after_eye.misses,
        "graph_replays_total": hall_deficit.cache_info().misses,
        "seconds": time.perf_counter() - start,
    }
    screen.write_json(screen.RESULTS / "coverage.json", receipt)
    print("Matching certificates runtime", receipt["seconds"])
    for cell, scope in result.items():
        print(cell, [(label, value["packet_min"], value["whole_bodies_possible"])
                     for label, value in scope.items()])


if __name__ == "__main__":
    main()
