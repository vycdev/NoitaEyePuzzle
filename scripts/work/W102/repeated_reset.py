"""Check whether both segments can reuse one reset without decoding candidates."""

import csv
from itertools import product
from pathlib import Path
import random
from time import perf_counter

import dial
from interior_resets import short_hand_travel
import mechanical
from run import EYE_PATHS, LENGTHS, NOTE, framing, load_eye, menu, null_packets, pin, publish, utc


def shifted(mask, n, modulus):
    n %= modulus
    return ((mask << n) | (mask >> (modulus - n))) & ((1 << modulus) - 1)


def segment_arcs(packet, arcs, cuts, modulus):
    groups = []
    for row, steps, cut in zip(packet, arcs, cuts):
        for start, end in ((0, cut), (cut, len(row))):
            if start == end:
                continue
            mask = 0
            for position in range(start, end):
                mask |= 1 << ((steps[position] - steps[start]) % modulus)
            groups.append((row[start], mask))
    return groups


def compressed_count(groups, ring, direction):
    width = len(ring)
    modulus = width + 1
    oriented = {glyph: direction * index % width for index, glyph in enumerate(ring)}
    prepared = [(oriented[first], shifted(mask, oriented[first], modulus)) for first, mask in groups]
    breaks = sorted({0, width, *(f for f, _ in prepared)})
    count = 0
    literal_legal = None
    short_reset = direction * (width - 1) % width
    for start, end in zip(breaks, breaks[1:]):
        bans = 0
        for first, base in prepared:
            bans |= shifted(base, -1, modulus) if first <= start else base
        count += (end - start) * (modulus - bin(bans).count("1"))
        if start <= short_reset < end:
            literal_legal = not (bans & (1 << short_reset))
    assert literal_legal is not None
    return count, literal_legal


def physical_count(groups, travel):
    width = len(travel)
    count = 0
    literal_legal = None
    for short, from_reset in enumerate(travel):
        bans = 0
        for first, mask in groups:
            bans |= shifted(mask, from_reset[first], width + 1)
        count += width + 1 - bin(bans).count("1")
        if short == width - 1:
            literal_legal = not (bans & 1)
    return count, literal_legal


def truth_count(packet, cuts, ring, direction):
    width = len(ring)
    segments = [part for row, cut in zip(packet, cuts) for part in (row[:cut], row[cut:]) if part]
    count = 0
    literal = False
    for outer, inner in product(range(width + 1), range(width)):
        legal = all(width not in mechanical.decode(row, ring, direction, outer, inner) for row in segments)
        count += legal
        if (outer, inner) == (width, width - 1):
            literal = legal
    return count, literal


def test_tiny():
    rng = random.Random(102094)
    checked = dry = wet = 0
    for width in (3, 4, 5):
        ring = list(range(width - 1, -1, -1))
        for _ in range(8):
            packet = [[rng.randrange(width) for _ in range(rng.randint(4, 8))] for _ in range(3)]
            for direction in (1, -1):
                steps = [dial.cumulative_steps(row, ring, direction) for row in packet]
                travel = short_hand_travel(ring, direction)
                for cuts in product(*(range(1, len(row) + 1) for row in packet)):
                    groups = segment_arcs(packet, steps, cuts, width + 1)
                    result = compressed_count(groups, ring, direction)
                    assert result == truth_count(packet, cuts, ring, direction)
                    assert result == physical_count(groups, travel)
                    checked += 1
                    dry += result[0] == 0
                    wet += result[0] > 0
    assert dry and wet
    return {"exhaustive_packet_direction_cut_cases": checked, "empty": dry, "nonempty": wet}


def row_pair_cuts(panels):
    physical = []
    for panel in panels:
        rows = framing.rendered_rows(panel)
        counts = [len(framing.extract_geometry(rows[i:i + 2])) for i in range(0, len(rows), 2)]
        bounds = [sum(counts[:i]) - 1 for i in range(1, len(counts))]
        physical.append(bounds)
    numeric = {name: [] for name in framing.NAMES}
    with EYE_PATHS[0].open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            table = numeric[row["message"]]
            pair = int(row["row_pair"])
            if pair >= len(table):
                assert pair == len(table)
                table.append(int(row["index"]))
    assert physical == [[index - 1 for index in values[1:]] for values in numeric.values()]
    ordinal_count = max(map(len, physical))
    return [tuple(bounds[i] if i < len(bounds) else length for bounds, length in zip(physical, LENGTHS))
            for i in range(ordinal_count)]


def supplied(ring, direction, cuts, seed):
    rng = random.Random(seed)
    width = len(ring)
    outer_reset = rng.randrange(width + 1)
    inner_reset = rng.randrange(width)
    packet = []
    for cut, length in zip(cuts, LENGTHS):
        row = []
        for count in (cut, length - cut):
            outer, inner = outer_reset, inner_reset
            source = []
            emitted = []
            for _ in range(count):
                next_outer = rng.choice([stop for stop in range(width) if stop != outer])
                source.append(next_outer)
                while outer != next_outer:
                    outer = mechanical.one_tooth(outer, width + 1, direction)
                    inner = mechanical.one_tooth(inner, width, direction)
                emitted.append(ring[inner])
            assert source == mechanical.decode(emitted, ring, direction, outer_reset, inner_reset)
            row.extend(emitted)
        packet.append(row)
    steps = [dial.cumulative_steps(row, ring, direction) for row in packet]
    groups = segment_arcs(packet, steps, cuts, width + 1)
    outcome = compressed_count(groups, ring, direction)
    assert outcome == physical_count(groups, short_hand_travel(ring, direction))
    assert outcome[0] >= 1
    return outcome[0]


def audit(packet, physical, chart, menus):
    report = {}
    for name, ring, direction in menu():
        steps = [dial.cumulative_steps(row, ring, direction) for row in packet]
        glyph_ring = [chart[rank] for rank in ring]
        arcs = [mechanical.cumulative_steps(row, glyph_ring, direction) for row in physical]
        travel = short_hand_travel(glyph_ring, direction)
        report[name] = {}
        for label, cuts_by_case in menus.items():
            counts = []
            literal_legal = 0
            for cuts in cuts_by_case:
                a = segment_arcs(packet, steps, cuts, 84)
                b = segment_arcs(physical, arcs, cuts, 84)
                total, literal = compressed_count(a, ring, direction)
                assert (total, literal) == physical_count(b, travel)
                counts.append(total)
                literal_legal += literal
            report[name][label] = {"cuts_checked": len(counts), "literal_legal_cuts": literal_legal,
                                   "some_reset_legal_cuts": sum(n > 0 for n in counts),
                                   "max_legal_resets_per_cut": max(counts), "cut_reset_pairs": sum(counts)}
    return report


def main():
    start, begun = perf_counter(), utc()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 5", 1)[1].split("### Follow-up 6", 1)[0]
    tiny = test_tiny()
    controls = {}
    for i, (name, ring, direction) in enumerate(menu()):
        controls[name] = {"common_cut": supplied(ring, direction, [48] * 9, 102093 + i),
                          "different_cuts": supplied(ring, direction, list(range(30, 39)), 102099 + i)}
    packet, chart, _, panels, pins = load_eye()
    menus = {"body_clock": [tuple(min(t, n) for n in LENGTHS) for t in range(1, max(LENGTHS))],
             "row_pair": row_pair_cuts(panels)}
    assert len(set(menus["row_pair"])) == len(menus["row_pair"])
    physical = [framing.extract_geometry(framing.rendered_rows(panel))[1:] for panel in panels]
    eye = audit(packet, physical, chart, menus)
    nulls = {name: audit(rows, [[chart[rank] for rank in body] for body in rows], chart, menus)
             for name, rows in null_packets(packet).items()}
    result = {"protocol": pin(protocol.encode("utf-8")), "code": pin(Path(__file__).read_bytes()),
              "input_pins": pins, "tiny_controls": tiny, "supplied_controls": controls,
              "eye": eye, "nulls": nulls}
    result.update(begun_utc=begun, finished_utc=utc(), elapsed_seconds=perf_counter() - start)
    publish("repeated-reset", result)


if __name__ == "__main__":
    main()
