"""Test stationary frame settings and a topology-preserving null."""

import math
import random
import time
from collections import Counter, defaultdict

import replay
from passages import PASSAGES
from trial import (ALPHABET, ASSIGNMENTS, BULK, MENU, NAMES, NULL_COUNT, NULL_SEED, PREFIX,
                   RESULTS, apply, density, no_doubles, protocol_digest, read_eye, run_menu,
                   shifted, write_json)

SIZE = len(ALPHABET)
MENU_AT_REST = tuple(setting for setting in MENU if setting.phased)


def decode_static(body, driver, setting, chart_rank):
    sector, clock = setting.driver(driver)
    inverse = tuple(apply(rank, clock, sector, setting.order, inverse=True) for rank in range(SIZE))
    return "".join(ALPHABET[inverse[chart_rank[glyph]]] for glyph in body)


def forward_static(text, frame, setting, chart):
    quotient, sector = divmod(frame, 8)
    sector = (7 - sector) if setting.complement else sector
    permutation = replay.permutation(quotient, sector, setting.reverse)
    return tuple(chart[permutation[replay.LABELS.index(label)]] for label in text)


def controls():
    chart = tuple(g for g in range(125) if g % 3 != 1)[:SIZE]
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    checked = 0
    for setting in MENU_AT_REST:
        coverage = set()
        for ticket in range(16):
            for j in range(len(NAMES)):
                sector = (ticket + j) % 8
                phase = (3 * ticket + 7 * j) % 10
                frame = 8 * phase + sector
                lang = (ticket // 8 + j) % 2
                text = PASSAGES[lang][(ticket + j // 2) % 8]
                target = forward_static(text, frame, setting, chart)
                assert decode_static(target, frame, setting, chart_rank) == text
                coverage.add((lang, sector))
                checked += 1
        assert len(coverage) == 16
    return {"stationary_rules": len(MENU_AT_REST), "packets_per_rule": 16,
            "bodies_exact": checked}


def stationary_menu(packet, physical, chart, eye=False):
    frames = tuple(row[0] for row in packet)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    expected = [p.rows if eye else p.paint(row) for p, row in zip(physical, packet)]
    texts = {}
    for assignment, drivers in zip(ASSIGNMENTS, (frames, shifted(frames))):
        for setting in MENU_AT_REST:
            label = "/".join(("stationary", setting.rule[0], setting.rule[2], assignment))
            found = {}
            for name, row, driver, geometry, target in zip(NAMES, packet, drivers, physical, expected):
                text = decode_static(row[1:], driver, setting, chart_rank)
                encoded = forward_static(text, driver, setting, chart)
                assert encoded == row[1:]
                assert geometry.paint((row[0],) + encoded) == target
                found[name] = text
            texts[label] = found
    return texts


def equality_kernel(packet):
    first = {}
    return tuple(first.setdefault(glyph, t) for t, glyph in
                 enumerate(glyph for row in packet for glyph in row))


def make_groups(raw):
    fixed = {glyph for row in raw for glyph in row[:PREFIX + 1]}
    histogram = Counter(glyph for row in raw for glyph in row[1:])
    buckets = defaultdict(list)
    for glyph, count in sorted(histogram.items()):
        if glyph not in fixed:
            buckets[count].append(glyph)
    return histogram, fixed, dict(sorted(buckets.items()))


def relabel_packet(source, groups, rng):
    draws = []
    for _ in range(100):
        packet_seed = rng.getrandbits(64)
        draws.append(packet_seed)
        group_rng = random.Random(packet_seed)
        mapping = {}
        for group in groups.values():
            images = group[:]
            group_rng.shuffle(images)
            mapping.update(zip(group, images))
        if all(a == b for a, b in mapping.items()):
            continue
        packet = tuple(tuple(mapping.get(glyph, glyph) for glyph in row) for row in source)
        changes = sum(a != b for old, new in zip(source, packet) for a, b in zip(old, new))
        assert changes
        return packet, {"seeds": draws, "changed_cells": changes,
                        "moved_labels": sum(a != b for a, b in mapping.items())}
    raise RuntimeError("no nonidentity common relabeling within the fixed draw budget")


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 6 as fixed before running")
    positive = controls()
    source, physical, pins = read_eye()
    histogram, fixed, groups = make_groups(source)
    chart = tuple(sorted(histogram))
    mobility = math.prod(math.factorial(len(group)) for group in groups.values())
    eyes = stationary_menu(source, physical, chart, eye=True)
    identity = {}
    for name, row, geometry in zip(NAMES, source, physical):
        text = "".join(ALPHABET[chart.index(glyph)] for glyph in row[1:])
        encoded = tuple(chart[replay.LABELS.index(label)] for label in text)
        assert geometry.paint((row[0],) + encoded) == geometry.rows
        identity[name] = text

    reference_kernel = equality_kernel(source)
    rng = random.Random(NULL_SEED + 6)
    nulls, null_packets, draws = [], set(), []
    if mobility > 1:
        all_eyes = {**run_menu(source, physical, chart, eye=True), **eyes}
        for _ in range(NULL_COUNT):
            packet, draw = relabel_packet(source, groups, rng)
            assert equality_kernel(packet) == reference_kernel
            assert Counter(glyph for row in packet for glyph in row[1:]) == histogram
            for out, original in zip(packet, source):
                assert out[:PREFIX + 1] == original[:PREFIX + 1]
                assert no_doubles(out[1:])
                assert sorted(Counter(out[1:]).values()) == sorted(Counter(original[1:]).values())
            nulls.append({**run_menu(packet, physical, chart), **stationary_menu(packet, physical, chart)})
            null_packets.add(packet)
            draws.append(draw)
    else:
        all_eyes = eyes

    selected, selection = {}, {}
    for setting, text in all_eyes.items():
        if nulls:
            densities = [density(packet[setting]) for packet in nulls]
            choice = max(range(len(nulls)), key=densities.__getitem__)
            selected[setting] = nulls[choice][setting]
            selection[setting] = {"eye_palette": density(text), "null_palette": densities,
                                  "selected_draw": choice + 1}
    inspection = {"stationary_eye": eyes, "identity_eye": identity, "selected_null": selected}
    pins.append(write_json(BULK / "stationary_inspection.json", inspection))
    pins.append(write_json(BULK / "relabel_outputs.json", {"nulls": nulls}))
    write_json(RESULTS / "stationary.json", {
        "command": "python3 -B scripts/work/W287/stationary.py", "protocol_sha256": protocol,
        "pins": pins, "stationary_controls": positive,
        "stationary_eye_bodies": len(eyes) * len(source), "identity_eye_bodies": len(identity),
        "control_relabels_with_identity": mobility, "fixed_body_labels": len(set(histogram) & fixed),
        "eligible_groups": groups, "null_seed": NULL_SEED + 6, "null_draws": draws,
        "distinct_null_packets": len(null_packets),
        "null_replayed_bodies": len(nulls) * len(all_eyes) * len(source),
        "selection": selection, "seconds": time.perf_counter() - begin,
    })
    print("Stationary Eye recipes and comparisons:", len(eyes))
    print("Distinct relabeling control packets:", len(null_packets))


if __name__ == "__main__":
    main()
