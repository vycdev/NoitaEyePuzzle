"""Bound the number of literal-chart common reset segments by sentinel coverage."""

from itertools import product
from pathlib import Path
import random
from time import perf_counter

import dial
import mechanical
from run import LENGTHS, NOTE, framing, load_eye, menu, null_packets, pin, publish, utc


def longest_segments(packet, ring, direction):
    width = len(ring)
    outer_width = width + 1
    full = (1 << outer_width) - 1
    glyph_positions = {glyph: direction * index % width for index, glyph in enumerate(ring)}
    steps = [dial.cumulative_steps(body, ring, direction) for body in packet]
    maximum = max(map(len, packet))
    limits = []
    for start in range(maximum):
        active = [(glyph_positions[body[start]], arc) for body, arc in zip(packet, steps) if start < len(body)]
        short_phase_classes = sorted({0, *(first for first, _ in active)})
        class_index = {phase: index for index, phase in enumerate(short_phase_classes)}
        forbidden = [0] * len(short_phase_classes)
        for clock in range(start, maximum):
            for first, arc in active:
                if clock >= len(arc):
                    continue
                residue = (first + arc[clock] - arc[start]) % outer_width
                before_cut = 1 << residue
                after_cut = 1 << ((residue - 1) % outer_width)
                cut = class_index[first]
                for i in range(cut):
                    forbidden[i] |= before_cut
                for i in range(cut, len(forbidden)):
                    forbidden[i] |= after_cut
            if all(mask == full for mask in forbidden):
                # Clock itself is forbidden, so the endpoint is exclusive.
                limits.append(clock)
                break
        else:
            limits.append(maximum)
    return limits


def short_hand_travel(ring, direction):
    travel = []
    for reset in range(len(ring)):
        location = reset
        observed = {}
        for t in range(1, len(ring) + 1):
            location = mechanical.one_tooth(location, len(ring), direction)
            observed[ring[location]] = t
        travel.append(observed)
    return travel


def physical_count(packet, arcs, travel, start, end):
    width = len(travel)
    modulus = width + 1
    full = (1 << modulus) - 1
    first_masks = []
    for body, arc in zip(packet, arcs):
        if start >= len(body):
            continue
        mask = 0
        for steps in arc[start:end]:
            mask |= 1 << ((steps - arc[start]) % modulus)
        first_masks.append((body[start], mask))
    legal = 0
    for from_reset in travel:
        forbidden = 0
        for first, mask in first_masks:
            distance = from_reset[first]
            rotated = (mask << distance) | (mask >> (modulus - distance))
            forbidden |= rotated & full
        legal += modulus - bin(forbidden).count("1")
    return legal


def verify_limits(packet, ring, direction, limits):
    arcs = [mechanical.cumulative_steps(body, ring, direction) for body in packet]
    travel = short_hand_travel(ring, direction)
    maximum = max(map(len, packet))
    checked = 0
    for start, end in enumerate(limits):
        assert end > start
        assert physical_count(packet, arcs, travel, start, end) > 0
        checked += 1
        if end < maximum:
            assert physical_count(packet, arcs, travel, start, end + 1) == 0
            checked += 1
    return checked


def frontiers(limits, segment_budget=3):
    reached = {0}
    maximum = [0]
    for _ in range(segment_budget):
        extended = set(reached)
        for start in reached:
            if start < len(limits):
                extended.update(range(start + 1, limits[start] + 1))
        reached = extended
        maximum.append(max(reached))
    return maximum[1:]


def planted_packet(ring, direction, lengths, seed):
    rng = random.Random(seed)
    packet = [[] for _ in lengths]
    width = len(ring)
    bounds = (0, 32, 64, max(lengths))
    for start, end in zip(bounds, bounds[1:]):
        long_reset = rng.randrange(width + 1)
        short_reset = rng.randrange(width)
        for body, length in zip(packet, lengths):
            outer, inner = long_reset, short_reset
            for _ in range(start, min(end, length)):
                # Exclude the full turn and the one-backward outer stop.
                forbidden = {outer, mechanical.one_tooth(outer, width + 1, -direction)}
                next_outer = rng.choice([stop for stop in range(width) if stop not in forbidden])
                while outer != next_outer:
                    outer = mechanical.one_tooth(outer, width + 1, direction)
                    inner = mechanical.one_tooth(inner, width, direction)
                body.append(ring[inner])
        direction = -direction
    return packet


def tiny_checks():
    rng = random.Random(102088)
    checked_intervals = checked_states = checked_frontiers = 0
    for width in (3, 4, 5):
        ring = list(range(width - 1, -1, -1))
        for _ in range(8):
            packet = [[rng.randrange(width) for _ in range(rng.randint(4, 8))] for _ in range(3)]
            maximum = max(map(len, packet))
            direct = set()
            for direction in (1, -1):
                limits = longest_segments(packet, ring, direction)
                arcs = [mechanical.cumulative_steps(row, ring, direction) for row in packet]
                travel = short_hand_travel(ring, direction)
                for start in range(maximum):
                    for end in range(start + 1, maximum + 1):
                        count = 0
                        for outer, inner in product(range(width + 1), range(width)):
                            count += all(width not in mechanical.decode(row[start:end], ring, direction, outer, inner)
                                         for row in packet if start < len(row))
                            checked_states += 1
                        assert count == physical_count(packet, arcs, travel, start, end)
                        assert bool(count) == (end <= limits[start])
                        if count:
                            direct.add((start, end))
                        checked_intervals += 1
            limits = [max(end for left, end in direct if start == left) for start in range(maximum)]
            found = frontiers(limits)
            reached = {0}
            for value in found:
                reached |= {end for start, end in direct if start in reached}
                assert value == max(reached)
                checked_frontiers += 1
    return {"exhaustive_intervals": checked_intervals, "physical_states": checked_states,
            "frontiers": checked_frontiers}


def audit(packet, physical, chart):
    settings = {}
    for name, ring, direction in menu():
        limits = longest_segments(packet, ring, direction)
        glyph_ring = [chart[rank] for rank in ring]
        tests = verify_limits(physical, glyph_ring, direction, limits)
        settings[name] = {"limit_by_start": limits, "checked_intervals": tests,
                          "reachable": frontiers(limits)}
    all_limits = [state["limit_by_start"] for state in settings.values()]
    by_order = {name.split("/")[0]: frontiers(list(map(max, zip(all_limits[i], all_limits[i + 1]))))
                for i, name in enumerate(settings) if i % 2 == 0}
    mixed = list(map(max, zip(*all_limits)))
    return {"settings": settings, "by_inner_order": by_order, "any_setting": frontiers(mixed)}


def main():
    start, begun = perf_counter(), utc()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 4", 1)[1].split("## What was run", 1)[0]
    tiny = tiny_checks()
    lengths = LENGTHS
    controls = {}
    for i, (name, ring, direction) in enumerate(menu()):
        packet = planted_packet(ring, direction, lengths, 102087 + i)
        cw = longest_segments(packet, ring, direction)
        ccw = longest_segments(packet, ring, -direction)
        assert cw[0] >= 32 and ccw[32] >= 64 and cw[64] == max(lengths)
        assert all(len(body) == length for body, length in zip(packet, lengths))
        limits = list(map(max, zip(cw, ccw)))
        frontier = frontiers(limits)
        assert frontier[-1] == max(lengths)
        controls[name] = {"reach": frontier, "seed": 102087 + i,
                          "checked_intervals": verify_limits(packet, ring, direction, cw) +
                                               verify_limits(packet, ring, -direction, ccw)}
    packet, chart, _, panels, pins = load_eye()
    physical = [framing.extract_geometry(framing.rendered_rows(panel))[1:] for panel in panels]
    eyes = audit(packet, physical, chart)
    nulls = {name: audit(rows, [[chart[rank] for rank in body] for body in rows], chart)
             for name, rows in null_packets(packet).items()}
    result = {"protocol": pin(protocol.encode("utf-8")), "code": pin(Path(__file__).read_bytes()),
              "input_pins": pins, "tiny_controls": tiny, "schedule_controls": controls,
              "eye": eyes, "nulls": nulls}
    result.update(begun_utc=begun, finished_utc=utc(), elapsed_seconds=perf_counter() - start)
    publish("interior-resets", result)


if __name__ == "__main__":
    main()
